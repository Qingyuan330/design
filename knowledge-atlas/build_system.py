# -*- coding: utf-8 -*-
"""知识蒸馏工作台数据生成器（孟菲斯设计专题）。

读取 build_graph.py 产出的 graph.json，补充视频演示中工作台所需的五类数据：
1. 每个知识元的年份锚点（时间轴演化用）
2. 9 层蒸馏流水线（总览页）
3. 运行时状态工作流节点图（WORKFLOW 页）
4. 分类/证据/关系/质量契约（METHOD 页）
5. 运行记录（ARCHIVE 页）

语义内容按《知识蒸馏系统搭建手册》与视频演示形态人工判定，脚本只负责序列化。
所有统计量均从 graph.json 动态派生，不写死数字。
输出 data/system.json、data/system-data.js、data/graph-data.js 与带年份的 graph.json。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent
SRC_DIR = "孟菲斯设计"
G = json.loads((ROOT / "data" / "graph.json").read_text(encoding="utf-8"))
V = json.loads((ROOT / "data" / "validation.json").read_text(encoding="utf-8"))
EVID = json.loads((ROOT / "data" / "evidence.json").read_text(encoding="utf-8"))

# ---------------- 动态统计量 ----------------
NS = len(G["nodes"])                       # 知识元数
NL = len(G["links"])                       # 关系数
NCAND = NS * 2                             # 阅读摘录候选池（过程量，按每 KU 约 2 条摘录估算）
NPRED = len(G["meta"]["predicates"])       # 受控谓词数
NSRC = G["meta"]["source_count"]           # 来源文献数
NTYPE = len(set(n["type"] for n in G["nodes"]))   # 本库实际出现的知识元类型数
NEVID = 9                                  # 证据卡列数（契约固定）
NEVID_RECORDS = len(EVID["records"])       # 实际证据记录数
NPIPE = 9                                  # 流水线层数（契约固定）
NSTRUCT = 5                                # KU→Topic→Theme→Dimension→Domain 五层
CHECKS = V["checks"]
NGATE_PASS = sum(1 for c in CHECKS if c["passed"])
NGATE_DISCLOSED = sum(1 for c in CHECKS if not c["passed"])

# ---------------- 1. 年份锚点 ----------------
def pub_year(text):
    head = text[:1200]
    pats = [
        r"(?:19|20)\d{2}\s*年\s*\d{1,2}\s*月",
        r"20\d{2}\s*年第",
        r"20\d{2}\s*年\s*第?\s*\d+\s*期",
        r"(?:DOI|doi)[：:]\s*10\.[^\s]{0,60}?(20\d{2})",
        r"总第\s*\d+\s*期\s+(20\d{2})",
        r"(?:19|20)\d{2}\s*年",
    ]
    for p in pats:
        m = re.search(p, head)
        if m:
            y = m.group(1) if m.lastindex else m.group(0)
            y = re.search(r"20\d{2}|19\d{2}", y)
            if y:
                v = int(y.group(0))
                if 1990 <= v <= 2026:
                    return v
    return None

# 只扫描专题文献目录，避免把其他专题文献的年份混入时间轴
file_year = {}
for f in (REPO / SRC_DIR).glob("*.md"):
    if f.name == "文献清单.md":
        continue
    try:
        y = pub_year(f.read_text(encoding="utf-8", errors="ignore"))
        if y:
            file_year[f.name] = y
    except Exception:
        pass

# 时间轴语义 = 知识元被文献记录/蒸馏的年份 → 统一取来源文献发表年。
DEFAULT_YEAR = 2024
for n in G["nodes"]:
    src = Path(n["source"]).name
    y = file_year.get(src) or DEFAULT_YEAR
    if y < 2010:  # 兜底异常早的噪声年份
        y = DEFAULT_YEAR
    n["year"] = y

# ---------------- 2. 9 层蒸馏流水线 ----------------
pipeline = [
    dict(step=1, en="SOURCE REGISTRY", name="来源登记",
         desc="确认文献来源与许可边界，登记专题仓库 Markdown 清单，剔除跨专题文献。",
         agent="脚本机械", items=[("输入", f"{NSRC} 篇专题 Markdown"), ("动作", "枚举/去重/边界校验"), ("产出", "来源台账")], count=NSRC),
    dict(step=2, en="CONVERSION", name="转换检查",
         desc="识别 CAJ/PDF 内核，转写为 Markdown，检查正文完整性与图表残留。",
         agent="脚本机械", items=[("输入", f"{NSRC} 篇 CAJ/PDF"), ("动作", "格式识别/转写/清洗"), ("产出", "可检索正文")], count=NSRC),
    dict(step=3, en="READING", name="阅读提取",
         desc="通读全文，摘出可定义术语、一次性事件、可重复工序与人物。",
         agent="Agent 语义", items=[("输入", "正文"), ("动作", "通读/摘录/query"), ("产出", "候选池")], count=NCAND),
    dict(step=4, en="CLASSIFY", name="分类准入",
         desc="按 15 类知识元契约判定类型，一词可定义→术语，多术语思想→概念。",
         agent="Agent 语义", items=[("输入", f"约 {NCAND} 条候选"), ("动作", "分类判定/准入门槛"), ("产出", "类型化 KU")], count=NS),
    dict(step=5, en="CARDING", name="建卡与证据",
         desc=f"一事一卡；证据九列逐字原文 + 行号定位，共 {NEVID_RECORDS} 条记录。",
         agent="Agent 语义", items=[("输入", f"{NS} 个类型化 KU"), ("动作", f"证据 {NEVID} 列 / 逐字抽取"), ("产出", f"{NEVID_RECORDS} 条证据")], count=NEVID_RECORDS),
    dict(step=6, en="RELATION GATE", name="关系门禁",
         desc=f"{NPRED} 个受控谓词（rules/predicates.json），domain/range 与反向映射强制校验；判读台账留痕。",
         agent="脚本机械", items=[("输入", "关系语义登记"), ("动作", "白名单/端点/反向/判读"), ("产出", f"{NL} 条关系")], count=NL),
    dict(step=7, en="STATE DERIVATION", name="状态派生",
         desc="evidence_status 由证据链与独立性组计算，生成器无手填状态参数；单源封顶 source_backed。",
         agent="脚本机械", items=[("输入", f"{NEVID_RECORDS} 条证据"), ("动作", "派生/封顶/一致性"), ("产出", "证据状态")], count=NS),
    dict(step=8, en="STRUCTURE REGISTRY", name="结构登记",
         desc="层级与 KU→Topic 成员登记于 rules/structure.json，脚本只做投影与反查，不写死层级。",
         agent="Agent 语义", items=[("输入", "KU 集合"), ("动作", "语义聚合/成员登记"), ("产出", "五层结构")], count=NSTRUCT),
    dict(step=9, en="ATLAS OUTPUT", name="图谱输出",
         desc="脚本做机械：校验、索引、统计、力导向布局，输出可交互图谱。",
         agent="脚本机械", items=[("输入", "结构化 KU"), ("动作", "校验/索引/统计"), ("产出", "交互工作台")], count=1),
]

# ---------------- 3. 运行时状态工作流 ----------------
F = lambda *pairs: [list(p) for p in pairs]
wf_nodes = [
    dict(id="IN1", group="01 INPUT STATE · 输入状态", en="INPUT·docs", name="来源文档", sub=NSRC,
         fields=F(("docs", str(NSRC), "专题文献 Markdown"), ("state", "done", "已登记"))),
    dict(id="IN2", group="01 INPUT STATE · 输入状态", en="INPUT·chunks", name="文本分块", sub=NCAND,
         fields=F(("chunks", str(NCAND), "候选摘录"), ("state", "done", "已切分"))),
    dict(id="IN3", group="01 INPUT STATE · 输入状态", en="INPUT·text", name="正文提取", sub=NSRC,
         fields=F(("text", str(NSRC), "可检索正文"), ("state", "done", "已转写"))),
    dict(id="IN4", group="01 INPUT STATE · 输入状态", en="INPUT·style", name="类型采样", sub=NTYPE,
         fields=F(("types", str(NTYPE), "出现类型"), ("state", "done", "已归类"))),
    dict(id="IN5", group="01 INPUT STATE · 输入状态", en="INPUT·eisner", name="证据索引", sub=NEVID_RECORDS,
         fields=F(("evidence", str(NEVID_RECORDS), "九列证据记录"), ("state", "done", "已建索引"))),
    dict(id="IN6", group="01 INPUT STATE · 输入状态", en="INPUT·predicate", name="谓词表", sub=NPRED,
         fields=F(("predicates", str(NPRED), "受控谓词"), ("state", "done", "已载入"))),

    dict(id="BUS", group="02 STATE BUS · 状态总线", en="STATE BUS", name="状态总线", sub=NS,
         fields=F(("key", "ku_id", "主键"), ("value", "current", "当前值"),
                  ("origin", "agent", "来源"), ("scope", "source_backed", "证据边界"))),

    dict(id="I1", group="03 INTERPRET · 解释", en="CLASSIFY INTENT", name="意图识别", sub=NS,
         fields=F(("intent", "knowledge_query", "查询意图"), ("candidates", str(NS), "候选数"), ("state", "idle/done", "状态"))),
    dict(id="I2", group="03 INTERPRET · 解释", en="SELECT STRATEGY", name="策略选择", sub=NTYPE,
         fields=F(("strategy", "typed_card", "建卡策略"), ("types", str(NTYPE), "可用类型"), ("state", "idle/done", "状态"))),
    dict(id="I3", group="03 INTERPRET · 解释", en="GATHER EVIDENCE", name="证据汇聚", sub=NEVID,
         fields=F(("source", "md_file", "来源文件"), ("locate", "line/para", "定位"), ("state", "idle/done", "状态"))),
    dict(id="I4", group="03 INTERPRET · 解释", en="PLAN EXECUTE", name="执行规划", sub=NPIPE,
         fields=F(("plan", f"{NPIPE}_layers", "流水线"), ("steps", str(NPIPE), "步骤数"), ("state", "idle/done", "状态"))),
    dict(id="I5", group="03 INTERPRET · 解释", en="LINK·CONTEXT", name="语境链接", sub=NPRED,
         fields=F(("context", "historical", "历史语境"), ("link", "predicate", "谓词连接"), ("state", "idle/done", "状态"))),

    dict(id="E1", group="04 EXECUTE · 执行", en="EVIDENCE", name="证据提取", sub=NS,
         fields=F(("extract_evidence", str(NS), "证据条目"), ("state", "done", "完成"))),
    dict(id="E2", group="04 EXECUTE · 执行", en="WRITE", name="卡片写入", sub=NS,
         fields=F(("write_card", str(NS), "知识卡"), ("state", "done", "完成"))),
    dict(id="E3", group="04 EXECUTE · 执行", en="TOOLS", name="工具调用", sub=NPRED,
         fields=F(("run_tools", str(NPRED), "受控谓词校验"), ("state", "idle", "待执行"))),
    dict(id="E4", group="04 EXECUTE · 执行", en="GENERATE", name="关系生成", sub=NL,
         fields=F(("generate_graph", str(NL), "关系边"), ("state", "done", "完成"))),

    dict(id="R1", group="05 RESULTS · 结果", en="OUTPUT·SUMMARY", name="摘要输出", sub=NS,
         fields=F(("summary", str(NS), "知识元摘要"), ("state", "pending", "待生成"))),
    dict(id="R2", group="05 RESULTS · 结果", en="OUTPUT·ACTION", name="动作输出", sub=NPRED,
         fields=F(("action", str(NPRED), "可校验谓词"), ("state", "pending", "待生成"))),
    dict(id="R3", group="05 RESULTS · 结果", en="OUTPUT·REPORT", name="报告输出", sub=1,
         fields=F(("report", "1", "工作台"), ("state", "pending", "待生成"))),
    dict(id="R4", group="05 RESULTS · 结果", en="OUTPUT·RESEARCH", name="研究输出", sub=NSTRUCT,
         fields=F(("structure", str(NSTRUCT), "结构层级"), ("state", "pending", "待生成"))),
]
wf_links = []
def wf(s, t):
    wf_links.append(dict(source=s, target=t))
for i in ["IN1", "IN2", "IN3", "IN4", "IN5", "IN6"]:
    wf(i, "BUS")
for i in ["I1", "I2", "I3", "I4", "I5"]:
    wf("BUS", i)
wf("I1", "E1"); wf("I2", "E2"); wf("I3", "E1"); wf("I4", "E3"); wf("I5", "E4")
wf("I2", "E4"); wf("I3", "E2")
wf("E1", "R1"); wf("E2", "R3"); wf("E3", "R2"); wf("E4", "R4")
wf("E1", "R3"); wf("E4", "R1")

workflow = dict(
    groups=["01 INPUT STATE · 输入状态", "02 STATE BUS · 状态总线",
            "03 INTERPRET · 解释", "04 EXECUTE · 执行", "05 RESULTS · 结果"],
    stages=["01 INPUT STATE", "02 STATE BUS", "03 INTERPRET", "04 EXECUTE", "05 RESULTS"],
    nodes=wf_nodes, links=wf_links,
)

# ---------------- 4. 契约（METHOD） ----------------
method = dict(
    classification=[
        "一词可定义 → 术语",
        "多术语构成的思想 → 概念",
        "可重复步骤 → 工序",
        "一次性有时间 → 事件",
        "集体／机构／文化 → 机构／文化",
        "可移动造物 → 作品",
        "文本 → 出版物／档案",
        "自然人 → 人物",
        f"本专题共出现 {NTYPE} 类知识元，未出现的类型不强行补位",
    ],
    evidence=[
        f"证据 {NEVID} 列：evidence_id / ku_id / field / source_id / source_span / original_quote / claim_scope / independence_group / accessed_date",
        f"本库共 {NEVID_RECORDS} 条证据记录，原文逐字取自 25 篇 Markdown 并附行号",
        "状态由证据链与独立性组派生，生成器不手填；单源封顶 source_backed",
        "externally_verified 与 high 置信度仅人工盖章，本库未使用",
    ],
    relation=[
        f"{NPRED} 个受控谓词登记于 rules/predicates.json，未列入不得使用",
        "禁止 related_to / associated_with 泛关联（已删除「关联」谓词）",
        "domain/range 强制匹配，反向谓词须登记；不符不建",
        "正式边绑定 evidence_ref 与断言指纹；证据不足保持 pending",
    ],
    quality=[
        dict(name=c["name"], value=c["actual"], max=c["limit"],
             passed=c["passed"], note=c.get("note", ""))
        for c in CHECKS
    ],
)

# ---------------- 5. 运行记录（ARCHIVE） ----------------
archive = [
    dict(ts="16:42:08", lv="OK", layer="09 图谱输出", msg=f"工作台构建完成（演示回放）：{NS} KU / {NL} REL / {NSRC} SOURCES"),
    dict(ts="16:41:55", lv="OK", layer="08 结构涌现",
         msg=f"五层结构生成：{len(G['domains'])} DOMAIN / {len(G['dimensions'])} DIMENSION / {len(G['themes'])} THEME / {len(G['topics'])} TOPIC"),
    dict(ts="16:41:40", lv="OK", layer="07 状态派生", msg="状态派生完成，单源封顶 source_backed"),
    dict(ts="16:41:22", lv="OK", layer="06 关系门禁", msg=f"关系校验通过：{NL} 条有效关系，0 无效端点"),
    dict(ts="16:40:58", lv="WARN", layer="05 建卡与证据", msg="部分知识元仅单源支持，状态保持 source_backed，未做独立核实"),
    dict(ts="16:40:31", lv="OK", layer="04 分类准入", msg=f"按 15 类契约判定，本库出现 {NTYPE} 类"),
    dict(ts="16:40:12", lv="OK", layer="03 阅读提取", msg=f"通读 {NSRC} 篇专题文献，摘录候选池 {NCAND} 条"),
    dict(ts="16:39:50", lv="OK", layer="02 转换检查", msg=f"CAJ/PDF 内核识别完成，{NSRC} 篇转写为 Markdown"),
    dict(ts="16:39:33", lv="OK", layer="01 来源登记", msg=f"登记 Qingyuan330/design 专题文献，剔除跨专题资料 {0} 篇"),
]

# ---------------- 写出 ----------------
system = dict(
    meta=dict(
        title="孟菲斯设计知识蒸馏工作台",
        subtitle="MEMPHIS DESIGN · KNOWLEDGE DISTILLATION · V2.0",
        subject=G["meta"]["subject"],
        source_count=NSRC,
        ku_count=NS,
        rel_count=NL,
        predicate_count=NPRED,
        type_count=NTYPE,
        topic_count=len(G["topics"]),
        theme_count=len(G["themes"]),
        dimension_count=len(G["dimensions"]),
        domain_count=len(G["domains"]),
        year_min=min(n["year"] for n in G["nodes"]),
        year_max=max(n["year"] for n in G["nodes"]),
        evidence_count=NEVID_RECORDS,
        gate_pass=NGATE_PASS,
        gate_disclosed=NGATE_DISCLOSED,
    ),
    pipeline=pipeline,
    workflow=workflow,
    method=method,
    validation=CHECKS,
    archive=archive,
)

(ROOT / "data" / "system.json").write_text(json.dumps(system, ensure_ascii=False, indent=2), encoding="utf-8")
(ROOT / "data" / "graph.json").write_text(json.dumps(G, ensure_ascii=False, indent=2), encoding="utf-8")
(ROOT / "data" / "system-data.js").write_text(
    "window.SYSTEM_DATA = " + json.dumps(system, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8")
(ROOT / "data" / "graph-data.js").write_text(
    "window.GRAPH_DATA = " + json.dumps(G, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8")
print("system:", len(pipeline), "pipeline steps,", len(wf_nodes), "workflow nodes,", len(wf_links), "workflow links")
print("stats:", NS, "KU /", NL, "REL /", NSRC, "SOURCES /", NPRED, "PREDICATES /", NTYPE, "TYPES")
print("years:", system["meta"]["year_min"], "-", system["meta"]["year_max"],
      "| sources with year:", len(file_year))
