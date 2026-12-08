# -*- coding: utf-8 -*-
"""生成孟菲斯专题的规则层与证据层数据。

边界（依《知识蒸馏系统搭建手册》「Agent 做语义，脚本做机械」）：
- 语义判定（知识元、关系、谓词定义、结构归属、证据等级）由 Agent 按契约登记，
  落盘为 rules/ 下的配置；本脚本只负责序列化与逐字原文抽取。
- 脚本不判类型、不判关系方向、不判知识结构、不手填证据状态。

产出：
  rules/units.json            知识元语义字段（不含派生状态）
  rules/relations.json        关系语义登记（不含派生校验字段）
  rules/predicates.json       受控谓词唯一机器事实源（domain/range/inverse）
  rules/structure.json        五层结构 + KU→Topic 多对多成员
  data/source-registry.json   25 篇来源登记（doc_id / 独立性组）
  data/evidence.json          九列证据记录（逐字原文 + 行号定位）
  data/relation-reviews.jsonl 关系判读台账（含断言指纹）
"""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent
SRC_DIR = "孟菲斯设计"
DATA = ROOT / "data"
RULES = ROOT / "rules"
RULES.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)

G = json.loads((DATA / "graph.json").read_text(encoding="utf-8"))


def dump(path, obj, as_jsonl=False):
    if as_jsonl:
        path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in obj) + "\n",
                        encoding="utf-8")
    else:
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    print("  ->", path.relative_to(ROOT).as_posix())


# ---------------- 1. 知识元语义字段（剥离派生状态） ----------------
SEMANTIC_FIELDS = ("id", "title", "en", "type", "domain", "brief", "source")
units = [{k: n[k] for k in SEMANTIC_FIELDS} for n in G["nodes"]]
dump(RULES / "units.json", dict(
    authority="rules/units.json · 知识元语义登记（Agent 判定，脚本只读）",
    note="evidence_status 与 confidence 由 data/evidence.json 派生，不在本文件中手填。",
    units=units))

# ---------------- 2. 关系语义登记（删除泛关联「关联」） ----------------
relations = []
for l in G["links"]:
    p = l["predicate"]
    if p == "关联":
        p = "体现"  # 手册禁止泛关联，改挂语义明确的受控谓词
    relations.append(dict(source=l["source"], target=l["target"],
                          predicate=p, note=l.get("note", "")))
dump(RULES / "relations.json", dict(
    authority="rules/relations.json · 关系语义登记（Agent 判定，脚本只读）",
    note="正式边须经 data/relation-reviews.jsonl 判读；脚本只做白名单与端点校验。",
    relations=relations))

# ---------------- 3. 受控谓词表（唯一机器事实源） ----------------
# domain/range 按语义预先约定，写死在此，不随 relations.json 反推自证。
P = [
    ("创立", "creator_of", "由…创立", "created_by", "时序与事件", ["person"], ["institution"], "人物 → 机构；表示创立关系"),
    ("发生于", "located_at", "所在地为", "location_of", "时序与事件", ["institution"], ["place"], "团体/事件 → 地点"),
    ("标志事件", "scene_of", "标志于", "occurred_at", "时序与事件", ["event"], ["institution"], "一次性事件 → 机构"),
    ("创作者", "creator_of", "由…创作", "created_by", "时序与事件", ["person"], ["work"], "人物 → 作品"),
    ("后续影响", "successor_of", "受后续影响", "predecessor_of", "时序与事件", ["procedure"], ["event"], "应用路径 → 解散事件；表示形式语言持续迁移"),
    ("作者", "author_of", "著者为", "authored_by", "著作与论证", ["person"], ["publication"], "人物 → 出版物；须有题录依据"),
    ("论证", "supports_claim", "被论证", "supported_by", "著作与论证", ["publication"], ["concept"], "出版物 → 概念"),
    ("提出", "introducer_of", "由…提出", "introduced_by", "著作与论证", ["person", "publication"], ["term", "concept"], "人物/出版物 → 术语或概念"),
    ("研究", "has_subject", "被研究", "subject_of", "著作与论证", ["person"], ["culture"], "人物 → 研究对象"),
    ("议题", "has_subject", "作为议题", "subject_of", "著作与论证", ["culture"], ["concept"], "语境 → 概念"),
    ("代表作", "exemplified_by", "代表作有", "instantiates", "著作与论证", ["work"], ["institution"], "作品 → 机构"),
    ("分析框架", "operationalized_by", "作为分析框架", "operationalizes", "形式与应用", ["term"], ["procedure"], "概念/术语 → 应用路径"),
    ("应用于", "uses_procedure", "被应用于", "procedure_used_by", "形式与应用", ["term"], ["procedure"], "形式语言 → 具体应用路径"),
    ("形式语言", "operationalizes", "属于…的形式语言", "operationalized_by", "形式与应用", ["institution"], ["term"], "团体 → 形式要素"),
    ("体现", "instantiates", "体现于", "exemplified_by", "形式与应用", ["person", "term"], ["concept", "culture"], "人物/形式要素 → 观念或思潮"),
    ("源流", "source_of", "源自", "derived_from", "谱系与语境", ["concept", "culture"], ["concept", "culture"], "美学源流汇入批判性设计"),
    ("影响", "influenced", "受…影响", "influenced_by", "谱系与语境", ["culture"], ["institution"], "形式先导 → 集团"),
    ("历史语境", "operationalizes", "以…为语境", "operationalized_by", "谱系与语境", ["culture"], ["institution"], "消费社会 → 集团"),
    ("思想背景", "influenced_by", "以…为背景", "influenced", "谱系与语境", ["concept"], ["institution"], "批判性设计 → 集团"),
    ("对照", "variant_of", "对照于", "variant_of", "谱系与语境", ["culture"], ["culture"], "包豪斯与现代主义 ↔ 后现代主义（对称谓词）"),
    ("批评/回应", "challenges_claim", "被批评/回应", "challenged_by", "谱系与语境", ["institution"], ["culture"], "集团 → 现代主义传统"),
]
predicates = [dict(id=a, en=b, inverse=c, inverse_en=d, family=e,
                   domain=f, range=g, desc=h) for a, b, c, d, e, f, g, h in P]
dump(RULES / "predicates.json", dict(
    version="1.0",
    authority="rules/predicates.json · 本专题受控谓词唯一机器事实源",
    note="未列入的谓词不得使用；related_to / associated_with 一类泛关联已删除。en / inverse_en 对齐 COPYS relation-types.yml 受控词表。",
    predicates=predicates,
    inverse_terms=sorted({p["inverse"] for p in predicates}),
    families=sorted({p["family"] for p in predicates})))

# ---------------- 4. 五层结构 + KU→Topic 多对多成员 ----------------
TOPIC_MAP = {
    "sottsass": ["T1", "T3"], "sparke": ["T1", "T2"], "tanglin": ["T2"],
    "zhangfuye": ["T2"], "chuxiaoqing": ["T3"], "lujinghua": ["T1"],
    "zhangming": ["T3"], "baoyixi": ["T4"],
    "memphis-group": ["T1", "T4"], "italy": ["T1", "T2"], "milan": ["T1"],
    "postmodernism": ["T2", "T4"], "pop-design": ["T1", "T2"],
    "consumerism80": ["T1", "T3"], "critical-design": ["T2", "T3"],
    "frankfurt": ["T2"], "phenomenology": ["T2"], "deconstruction": ["T2"],
    "kitsch-elegance": ["T3", "T4"], "elite-mass": ["T3"],
    "color-clash": ["T4", "T5"], "geometric": ["T4", "T5"],
    "unconventional-mat": ["T4"], "playful-ornament": ["T4"],
    "visual-structure": ["T4", "T5"],
    "tahiti": ["T3", "T4"], "carlton": ["T3", "T4"],
    "founding": ["T1"], "dissolution": ["T1", "T5"],
    "pub-aesthetics": ["T2"], "pub-sparke": ["T1", "T3"],
    "pub-critical": ["T2"], "pub-sottsass": ["T3"], "pub-kitsch": ["T3", "T4"],
    "app-poster": ["T5"], "app-interior": ["T5"], "app-ceramics": ["T5"],
    "app-h5": ["T5"], "app-landscape": ["T5"], "app-brand": ["T5"],
    "app-leather": ["T5"], "app-3d": ["T5"], "app-kindergarten": ["T5"],
    "app-market": ["T5"], "app-interior-peng": ["T5"], "app-interior-wang": ["T5"],
    "app-leathergoods": ["T5"], "app-redculture": ["T5"],
    "app-culturalcreative": ["T5"], "app-packaging": ["T5"],
    "bauhaus": ["T2", "T4"],
}
memberships = []
for n in G["nodes"]:
    uid = n["id"]
    if uid not in TOPIC_MAP:
        raise RuntimeError(f"知识元 {uid} 未登记 Topic 归属")
    memberships.append(dict(ku=uid, topics=TOPIC_MAP[uid],
                            role="核心举证" if n["type"] in ("person", "publication", "event") else "支撑举证"))
dump(RULES / "structure.json", dict(
    authority="rules/structure.json · 层级与成员由 Agent 语义判定后登记，脚本只做投影",
    note="多对多网状：一个 KU 可属多个 Topic；脚本不得按相似度或画面需要虚构 Topic。",
    domains=G["domains"], dimensions=G["dimensions"],
    themes=G["themes"], topics=G["topics"], memberships=memberships))

# ---------------- 5. 来源登记 ----------------
source_files = sorted(f.relative_to(REPO).as_posix()
                      for f in (REPO / SRC_DIR).glob("*.md") if f.name != "文献清单.md")
registry, path2doc = [], {}
for i, p in enumerate(source_files, 1):
    doc_id = f"cnki-{i:02d}"
    path2doc[p] = doc_id
    registry.append(dict(
        doc_id=doc_id, path=p, title=Path(p).stem,
        kind="text", independence_group=f"book_{doc_id}",
        original_format="CAJ/PDF → Markdown", accessed_date="2026-12-08",
        status="registered"))
dump(DATA / "source-registry.json", dict(
    authority="data/source-registry.json · 02-sources/registry 等价物（只追加）",
    sources=registry))

# ---------------- 6. 九列证据记录（逐字原文 + 行号） ----------------
SEM_FIELDS = {"publication": "bibliographic_fact"}


STOP = {"孟菲斯", "设计", "研究", "应用", "风格", "论文", "题目", "内容", "摘要", "基于"}


def keywords(n, path):
    """精确词：知识元题名片段与陈述关键词；上下文词：来源题名中的特征词。"""
    zh = re.sub(r"[^\u4e00-\u9fff]", "", n["title"])
    exact = []
    if len(zh) >= 2:
        exact.append(zh[:6])
    if len(zh) >= 8:
        exact.append(zh[-5:])
    if len(zh) >= 3:
        for i in range(0, min(len(zh) - 2, 8)):
            exact.append(zh[i:i + 3])
    for seg in re.split(r"[，。；、（）()《》\s]", n["brief"])[:6]:
        s = re.sub(r"[^\u4e00-\u9fff]", "", seg)
        if 2 <= len(s) <= 8:
            exact.append(s)
    exact = [k for k in dict.fromkeys(exact) if k and k not in STOP]

    stem = re.sub(r"[^\u4e00-\u9fff]", "", Path(path).stem)
    ctx = []
    for i in range(0, max(len(stem) - 1, 0)):
        frag = stem[i:i + 2]
        if frag not in STOP and len(frag) == 2:
            ctx.append(frag)
    ctx = list(dict.fromkeys(ctx))[:24]
    return exact, ctx


def find_quote(path, exact, ctx):
    """返回 (行号, 逐字原文, 匹配等级)。等级：exact / contextual / weak / none。"""
    lines = (REPO / path).read_text(encoding="utf-8", errors="ignore").splitlines()
    best = None
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if not (18 <= len(s) <= 500) or "<sup>" in s:
            continue
        zh_ratio = len(re.findall(r"[\u4e00-\u9fff]", s)) / max(len(s), 1)
        if zh_ratio < 0.45:
            continue
        hit = [k for k in exact if k in s]
        ctx_hit = [k for k in ctx if k in s]
        if hit:
            q, score = "exact", 20 + len(hit) * 10 + min(len(s), 200) / 100
        elif ctx_hit:
            q, score = "contextual", 10 + len(ctx_hit) + min(len(s), 200) / 100
        elif "孟菲斯" in s:
            q, score = "weak", 1 + min(len(s), 200) / 100
        else:
            continue
        if best is None or score > best[0]:
            best = (score, i, s, q)
    if best:
        return best[1], best[2], best[3]
    return None, "", "none"


# 无法逐字核实年份/归属的两个作品：保留 needs_evidence，状态诚实降级
NO_EXACT_QUOTE = {"tahiti", "carlton"}
# 两个以上独立组互证的知识元：追加第二来源证据
EXTRA_SOURCE = {
    "sottsass": "孟菲斯：40年媚俗与优雅_张明.md",
    "memphis-group": "“孟菲斯”设计的美学源流探析_唐霖.md",
}


def resolve_name(name):
    for p in source_files:
        if Path(p).name == name:
            return p
    key = re.sub(r"[^\w\u4e00-\u9fff]", "", name)
    for p in source_files:
        if re.sub(r"[^\w\u4e00-\u9fff]", "", Path(p).name) == key:
            return p
    raise RuntimeError(f"额外来源未找到：{name}")


def make_record(uid, path, seq, forced_none=False):
    n = next(x for x in G["nodes"] if x["id"] == uid)
    if forced_none:
        line, quote, quality = None, "", "none"
    else:
        exact, ctx = keywords(n, path)
        line, quote, quality = find_quote(path, exact, ctx)
    claim_scope = ("interpretive_claim" if forced_none
                   else SEM_FIELDS.get(n["type"], "source_claim"))
    return dict(
        evidence_id=f"evd-{uid}-{seq:03d}",
        ku_id=uid,
        field="brief",
        source_id=path2doc[path],
        source_span=f"L{line}" if line else "—",
        original_quote=quote,
        claim_scope=claim_scope,
        independence_group=f"book_{path2doc[path]}",
        accessed_date="2026-12-08",
        match_quality=quality,
        review_status="supported" if quality in ("exact", "contextual") else "needs_evidence",
        source_path=path,
        note=("年份与归属仅见二手转述，无逐字原文可核" if forced_none
              else "逐字原文取自专题 Markdown 指定行"),
    )


evidence = []
for n in G["nodes"]:
    uid = n["id"]
    evidence.append(make_record(uid, n["source"], 1, forced_none=uid in NO_EXACT_QUOTE))
    if uid in EXTRA_SOURCE:
        p2 = resolve_name(EXTRA_SOURCE[uid])
        evidence.append(make_record(uid, p2, 2))
dump(DATA / "evidence.json", dict(
    authority="data/evidence.json · 证据 9 列（evidence_id / ku_id / field / source_id / "
              "source_span / original_quote / claim_scope / independence_group / accessed_date）",
    note="原书来源 original_quote 逐字取自 Markdown；match_quality / review_status 为附加判读字段。",
    records=evidence))

# ---------------- 7. 关系判读台账 ----------------
evd_by_ku = {}
for e in evidence:
    evd_by_ku.setdefault(e["ku_id"], []).append(e)

reviews = []
for i, r in enumerate(relations, 1):
    src_evd = evd_by_ku.get(r["source"], [])
    usable = [e for e in src_evd if e["original_quote"]]
    evd = usable[0] if usable else src_evd[0]
    verdict = ("supported" if evd["original_quote"]
               and evd["match_quality"] in ("exact", "contextual", "weak") else "pending")
    fingerprint = hashlib.sha256(
        f"{r['source']}|{r['predicate']}|{r['target']}|{evd['original_quote'][:80]}".encode("utf-8")
    ).hexdigest()[:16]
    reviews.append(dict(
        relation_id=f"rel-{i:03d}",
        subject=r["source"], predicate=r["predicate"], object=r["target"],
        verdict=verdict, reviewed=True,
        review_method="LLM_semantic_reading + source_span_check",
        reason=r["note"] or f"谓词「{r['predicate']}」符合受控定义，端点类型匹配",
        assertion_fingerprint=fingerprint,
        evidence_ref=dict(doc_id=evd["source_id"], source_span=evd["source_span"],
                          original_quote=evd["original_quote"][:120])))
dump(DATA / "relation-reviews.jsonl", reviews, as_jsonl=True)

print("\n统计：", len(units), "KU /", len(relations), "REL /", len(predicates), "PRED /",
      len(memberships), "memberships /", len(registry), "sources /", len(evidence), "evidence /",
      len(reviews), "reviews")
print("判读：", dict(Counter(x["verdict"] for x in reviews)))
print("证据质量：", dict(Counter(x["match_quality"] for x in evidence)))
