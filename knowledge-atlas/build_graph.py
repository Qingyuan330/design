# -*- coding: utf-8 -*-
"""知识元图谱生成器（孟菲斯设计专题）。

严格遵循《知识蒸馏系统搭建手册》「Agent 做语义，脚本做机械」：
- 语义内容（知识元、关系、谓词、层级、证据等级判定）全部登记在 rules/ 与 data/ 下，
  由 Agent／人工判定；本脚本不判类型、不判关系方向、不判知识结构、不手填状态。
- 脚本只做：读取登记 → 由证据链派生状态 → 机械校验 → 投影为 graph.json / validation.json。

运行顺序：build_rules.py → build_graph.py → build_system.py
"""
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent
SRC_DIR = "孟菲斯设计"
RULES = ROOT / "rules"
DATA = ROOT / "data"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


units = load(RULES / "units.json")["units"]
relations = load(RULES / "relations.json")["relations"]
pred_rules = load(RULES / "predicates.json")
structure = load(RULES / "structure.json")
evidence = load(DATA / "evidence.json")["records"]
registry = load(DATA / "source-registry.json")["sources"]
reviews = [json.loads(x) for x in (DATA / "relation-reviews.jsonl")
           .read_text(encoding="utf-8").splitlines() if x.strip()]

PRED = {p["id"]: p for p in pred_rules["predicates"]}
INVERSE_TERMS = set(pred_rules["inverse_terms"])
UNIT = {u["id"]: u for u in units}
PATH2DOC = {s["path"]: s["doc_id"] for s in registry}
SRC_FILES = sorted(f.relative_to(REPO).as_posix()
                   for f in (REPO / SRC_DIR).glob("*.md") if f.name != "文献清单.md")

evd_by_ku = defaultdict(list)
for e in evidence:
    evd_by_ku[e["ku_id"]].append(e)

rev_by_key = {(r["subject"], r["predicate"], r["object"]): r for r in reviews}

# ---------------- 1. 来源路径解析与断言 ----------------
def resolve(p):
    if (REPO / p).exists():
        return p
    name = Path(p).name
    for f in (REPO / SRC_DIR).glob("*.md"):
        if f.name == name:
            return f.relative_to(REPO).as_posix()
    key = re.sub(r"[^\w\u4e00-\u9fff]", "", name)
    for f in (REPO / SRC_DIR).glob("*.md"):
        if re.sub(r"[^\w\u4e00-\u9fff]", "", f.name) == key:
            return f.relative_to(REPO).as_posix()
    return p


for u in units:
    u["source"] = resolve(u["source"])

# ---------------- 2. 由证据链派生状态（不手填） ----------------
def derive_status(uid):
    """逐陈述 → 证据 → 独立组 → 整卡取最低。单源封顶 source_backed。"""
    evds = evd_by_ku.get(uid, [])
    usable = [e for e in evds if e["original_quote"]]
    groups = {e["independence_group"] for e in usable}
    if not evds:
        return "unverified", "low", []          # 无证据记录
    if not usable:
        return "unverified", "low", [e["evidence_id"] for e in evds]
    if len(groups) >= 2:
        status = "partially_verified"
    else:
        status = "source_backed"
    weak_only = all(e["match_quality"] == "weak" for e in usable)
    conf = "low" if weak_only else "medium"
    return status, conf, [e["evidence_id"] for e in evds]


nodes = []
for u in units:
    status, conf, ids = derive_status(u["id"])
    n = dict(u)
    n["evidence_status"] = status
    n["confidence"] = conf
    n["evidence_ids"] = ids
    n["topic_memberships"] = next(
        m["topics"] for m in structure["memberships"] if m["ku"] == u["id"])
    n["evidence"] = [
        dict(evidence_id=e["evidence_id"], source_span=e["source_span"],
             original_quote=e["original_quote"], claim_scope=e["claim_scope"],
             independence_group=e["independence_group"],
             match_quality=e["match_quality"], review_status=e["review_status"])
        for e in evd_by_ku.get(u["id"], [])
    ]
    nodes.append(n)

NODE_TYPE = {n["id"]: n["type"] for n in nodes}

# ---------------- 3. 关系门禁与投影 ----------------
links = []
for i, r in enumerate(relations, 1):
    p = PRED.get(r["predicate"])
    if p is None:
        raise RuntimeError(f"谓词越界：{r['predicate']} 不在 rules/predicates.json 中")
    s, t = r["source"], r["target"]
    if s not in NODE_TYPE or t not in NODE_TYPE:
        raise RuntimeError(f"无效关系端点：{s} -> {t}")
    if NODE_TYPE[s] not in p["domain"] or NODE_TYPE[t] not in p["range"]:
        raise RuntimeError(
            f"端点类型不符：{s}({NODE_TYPE[s]}) --{r['predicate']}--> {t}({NODE_TYPE[t]})，"
            f"要求 {p['domain']} -> {p['range']}")
    if p["inverse"] not in INVERSE_TERMS:
        raise RuntimeError(f"反向谓词未登记：{p['inverse']}")

    rev = rev_by_key.get((s, r["predicate"], t))
    src_evd = [e for e in evd_by_ku.get(s, []) if e["original_quote"]]
    evd = src_evd[0] if src_evd else (evd_by_ku.get(s) or [{}])[0]
    l = dict(r)
    l["relation_type"] = p["en"]
    l["inverse"] = p["inverse"]
    l["inverse_en"] = p["inverse_en"]
    l["family"] = p["family"]
    l["review_status"] = rev["verdict"] if rev else "pending"
    l["assertion_fingerprint"] = rev["assertion_fingerprint"] if rev else ""
    l["claim_scope"] = evd.get("claim_scope", "source_claim")
    l["evidence_ref"] = dict(
        doc_id=evd.get("source_id", ""),
        source_span=evd.get("source_span", "—"),
        original_quote=evd.get("original_quote", "")[:120])
    links.append(l)

# ---------------- 4. 结构投影（成员反查，不写死） ----------------
topics = []
for t in structure["topics"]:
    x = dict(t)
    x["members"] = sorted(n["id"] for n in nodes if t["id"] in n["topic_memberships"])
    topics.append(x)

pred_counts = Counter(l["predicate"] for l in links)
status_counts = Counter(n["evidence_status"] for n in nodes)
quality_counts = Counter(e["match_quality"] for e in evidence)
verdict_counts = Counter(l["review_status"] for l in links)
used_sources = {n["source"] for n in nodes}
zero_ref = [p for p in SRC_FILES if p not in used_sources]

# ---------------- 5. 机械校验（只读，结果落盘供报告引用） ----------------
def check(name, limit, actual, note=""):
    return dict(name=name, limit=limit, actual=actual,
                passed=(actual <= limit), note=note)


checks = [
    check("无效关系端点", 0, sum(1 for l in links if l["source"] not in NODE_TYPE or l["target"] not in NODE_TYPE)),
    check("谓词越界（不在受控表）", 0, sum(1 for l in links if l["predicate"] not in PRED)),
    check("端点类型不符", 0, sum(
        1 for l in links
        if NODE_TYPE[l["source"]] not in PRED[l["predicate"]]["domain"]
        or NODE_TYPE[l["target"]] not in PRED[l["predicate"]]["range"])),
    check("反向谓词未登记", 0, sum(1 for l in links if l["inverse"] not in INVERSE_TERMS)),
    check("缺证据知识元", 0, sum(1 for n in nodes if not evd_by_ku.get(n["id"]))),
    check("状态越级/手填", 0, sum(
        1 for n in nodes
        if n["evidence_status"] != derive_status(n["id"])[0]
        or n["evidence_status"] == "externally_verified"
        or n["confidence"] == "high")),
    check("来源路径缺失", 0, sum(1 for n in nodes if not (REPO / n["source"]).exists())),
    check("文献零引用", 0, len(zero_ref)),
    check("KU→Topic 成员缺失", 0, sum(1 for n in nodes if not n["topic_memberships"])),
    check("关系判读未核准（pending）", 0, verdict_counts.get("pending", 0),
          "如实标注：Tahiti / Carlton 相关边证据不足，保留 pending 不转正"),
    check("逐字原文缺失", 0, quality_counts.get("none", 0),
          "如实标注：两件作品年份归属无逐字原文，状态降为 unverified"),
    check("宽匹配证据（需人工复核）", 0,
          quality_counts.get("contextual", 0) + quality_counts.get("weak", 0),
          "如实标注：上下文命中的引文可回访，但未精确匹配陈述关键词"),
]

# 结构性错误立即阻断；证据缺口只如实记录，不抹平
hard = [c for c in checks[:9] if not c["passed"]]
if hard:
    raise RuntimeError("机械门禁未通过：" + "; ".join(c["name"] for c in hard))

validation = dict(
    generated=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    authority="build_graph.py 只读机械校验；机械通过不等于语义成立",
    summary=dict(
        ku_count=len(nodes), rel_count=len(links),
        predicate_count=len(PRED), source_count=len(SRC_FILES),
        evidence_count=len(evidence), review_count=len(reviews),
        status=dict(status_counts), evidence_quality=dict(quality_counts),
        review=dict(verdict_counts)),
    checks=checks)

# ---------------- 6. 输出 ----------------
meta = dict(
    title="孟菲斯设计知识元图谱",
    subtitle="Memphis Design Knowledge Unit Atlas · 基于 Qingyuan330/design 专题文献库",
    built="2026-12-08",
    subject="孟菲斯设计（Memphis Design, 1981—1987）",
    source_count=len(SRC_FILES),
    ku_count=len(nodes),
    rel_count=len(links),
    domain_count=len(structure["domains"]),
    dimension_count=len(structure["dimensions"]),
    theme_count=len(structure["themes"]),
    topic_count=len(topics),
    predicate_count=len(PRED),
    evidence_count=len(evidence),
    note=("语义内容登记于 rules/，证据登记于 data/evidence.json；"
          "evidence_status 由证据链派生，不手填。仅收录孟菲斯设计专题文献。"),
    predicates=sorted(PRED),
    sources=SRC_FILES,
    status=dict(status_counts),
)

graph = dict(
    meta=meta,
    domains=structure["domains"],
    dimensions=structure["dimensions"],
    themes=structure["themes"],
    topics=topics,
    nodes=nodes,
    links=links,
)

(DATA / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
(DATA / "validation.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")

print("graph:", len(nodes), "KU /", len(links), "REL /", len(PRED), "PRED /",
      len(evidence), "EVID /", len(reviews), "REVIEWS")
print("status:", dict(status_counts))
print("quality:", dict(quality_counts), "| review:", dict(verdict_counts))
print("checks:", sum(1 for c in checks if c["passed"]), "passed /",
      sum(1 for c in checks if not c["passed"]), "disclosed")
for c in checks:
    if not c["passed"]:
        print("  披露:", c["name"], "=", c["actual"], "|", c["note"])
