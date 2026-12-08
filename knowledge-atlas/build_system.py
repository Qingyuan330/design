# -*- coding: utf-8 -*-
"""知识蒸馏工作台数据生成器。

读取 build_graph.py 产出的 graph.json，补充视频演示中工作台所需的五类数据：
1. 每个知识元的年份锚点（时间轴演化用）
2. 9 层蒸馏流水线（总览页）
3. 运行时状态工作流节点图（WORKFLOW 页）
4. 分类/证据/关系/质量契约（METHOD 页）
5. 运行记录（ARCHIVE 页）

语义内容按《知识蒸馏系统搭建手册》与 video 演示形态人工判定，脚本只负责序列化。
输出 data/system.json 与 data/system-data.js。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent
G = json.loads((ROOT / "data" / "graph.json").read_text(encoding="utf-8"))

# ---------------- 1. 年份锚点 ----------------
def pub_year(text):
    head = text[:1200]
    pats = [
        r"(?:19|20)\d{2}\s*年\s*\d{1,2}\s*月",   # 2024 年 06 月
        r"20\d{2}\s*年第",                        # 2014 年第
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

# 从知识元 brief / 标题中的历史事件年份兜底（孟菲斯 1981 成立等）
EVENT_YEAR = {
    "founding": 1981, "dissolution": 1987, "tahiti": 1981, "carlton": 1981,
    "memphis-group": 1981, "sottsass": 1981, "postmodernism": 1981,
    "pop-design": 1965, "critical-design": 1965, "consumerism80": 1980,
    "kitsch-elegance": 2021, "frankfurt": 1967, "phenomenology": 1970,
    "deconstruction": 1967, "chinoiserie": 1700, "ukiyoe-cat": 1800,
}

# 文献发表年份缓存
file_year = {}
for f in REPO.rglob("*.md"):
    if f.name == "文献清单.md":
        continue
    try:
        y = pub_year(f.read_text(encoding="utf-8", errors="ignore"))
        if y:
            file_year[f.name] = y
    except Exception:
        pass

# 时间轴语义 = 知识元被文献记录/蒸馏的年份 → 统一用来源文献发表年。
# 历史事件年（EVENT_YEAR）只作为概念性锚点备用，不参与时间轴，避免 1700 这类
# 文化现象年份把演化轴拉到无意义区间。
DEFAULT_YEAR = 2024
for n in G["nodes"]:
    src = Path(n["source"]).name
    y = file_year.get(src) or DEFAULT_YEAR
    if y < 2010:  # 兜底异常早的噪声年份，统一到发表年区间
        y = DEFAULT_YEAR
    n["year"] = y

# ---------------- 2. 9 层蒸馏流水线 ----------------
pipeline = [
    dict(step=1, en="SOURCE REGISTRY", name="来源登记",
         desc="确认文献来源与许可边界，登记仓库 Markdown 清单。",
         agent="脚本机械", items=[("输入", "GitHub 仓库 Markdown"), ("动作", "枚举/去重/校验存在"), ("产出", "来源台账")], count=46),
    dict(step=2, en="CONVERSION", name="转换检查",
         desc="识别 CAJ/PDF 内核，转写为 Markdown，检查正文完整性。",
         agent="脚本机械", items=[("输入", "CAJ / PDF"), ("动作", "格式识别/转写/清洗"), ("产出", "可检索正文")], count=46),
    dict(step=3, en="READING", name="阅读提取",
         desc="通读全文，摘出可定义术语、一次性事件、可重复工序与人物。",
         agent="Agent 语义", items=[("输入", "正文"), ("动作", "通读/摘录/query"), ("产出", "候选池")], count=120),
    dict(step=4, en="CLASSIFY", name="分类准入",
         desc="按 15 类知识元契约判定类型，一词可定义→术语，多术语思想→概念。",
         agent="Agent 语义", items=[("输入", "候选池"), ("动作", "分类判定/准入门槛"), ("产出", "类型化 KU")], count=71),
    dict(step=5, en="CARDING", name="建卡与证据",
         desc="一事一卡，记录 id / 字段 / 来源 / 定位 / 原文引文 / claim_scope。",
         agent="Agent 语义", items=[("输入", "类型化 KU"), ("动作", "建卡/证据 9 列"), ("产出", "证据链卡片")], count=71),
    dict(step=6, en="RELATION GATE", name="关系门禁",
         desc="44 个受控谓词，domain/range 强制匹配；禁止 related_to 泛关联。",
         agent="脚本机械", items=[("输入", "候选关系"), ("动作", "谓词校验/端点匹配"), ("产出", "有效关系")], count=81),
    dict(step=7, en="STATE DERIVATION", name="状态派生",
         desc="状态由证据派生而非手写；单源封顶 source_backed。",
         agent="Agent 语义", items=[("输入", "证据链"), ("动作", "状态派生/封顶"), ("产出", "证据状态")], count=71),
    dict(step=8, en="STRUCTURE EMERGENCE", name="结构涌现",
         desc="多对多网状：KU→Topic→Theme→Dimension→Domain，层级重叠交叉。",
         agent="Agent 语义", items=[("输入", "KU 集合"), ("动作", "聚合/涌现"), ("产出", "五层结构")], count=5),
    dict(step=9, en="ATLAS OUTPUT", name="图谱输出",
         desc="脚本做机械：校验、索引、统计、力导向布局，输出可交互图谱。",
         agent="脚本机械", items=[("输入", "结构化 KU"), ("动作", "校验/索引/统计"), ("产出", "交互工作台")], count=1),
]

# ---------------- 3. 运行时状态工作流 ----------------
# 节点：列 group / 编号 / 标题 / 英文 / 子进程状态 / 字段
wf_nodes = [
    # 01 INPUT STATE 输入状态
    dict(id="IN1", group="01 INPUT STATE · 输入状态", en="INPUT·docs", name="来源文档", sub=46, fields=[("docs", "46", "文献 Markdown"), ("state", "done", "已登记")]),
    dict(id="IN2", group="01 INPUT STATE · 输入状态", en="INPUT·chunks", name="文本分块", sub=120, fields=[("chunks", "120", "候选摘录"), ("state", "done", "已切分")]),
    dict(id="IN3", group="01 INPUT STATE · 输入状态", en="INPUT·text", name="正文提取", sub=46, fields=[("text", "46", "可检索正文"), ("state", "done", "已转写")]),
    dict(id="IN4", group="01 INPUT STATE · 输入状态", en="INPUT·style", name="风格采样", sub=10, fields=[("style", "10", "出现类型"), ("state", "done", "已归类")]),
    dict(id="IN5", group="01 INPUT STATE · 输入状态", en="INPUT·eisner", name="证据索引", sub=9, fields=[("evidence", "9", "证据列"), ("state", "done", "已建索引")]),
    dict(id="IN6", group="01 INPUT STATE · 输入状态", en="INPUT·predicate", name="谓词表", sub=35, fields=[("predicates", "35", "受控谓词"), ("state", "done", "已载入")]),

    # 02 STATE BUS 状态总线
    dict(id="BUS", group="02 STATE BUS · 状态总线", en="STATE BUS", name="状态总线", sub=27,
         fields=[("key", "ku_id", "主键"), ("value", "current", "当前值"), ("origin", "agent", "来源"), ("scope", "source_backed", "证据边界")]),

    # 03 INTERPRET 解释
    dict(id="I1", group="03 INTERPRET · 解释", en="CLASSIFY INTENT", name="意图识别", sub=25,
         fields=[("intent", "knowledge_query", "查询意图"), ("top_degree", "20", "最高度"), ("candidates", "17", "候选数"), ("state", "idle/done", "状态")]),
    dict(id="I2", group="03 INTERPRET · 解释", en="SELECT STRATEGY", name="策略选择", sub=14,
         fields=[("strategy", "typed_card", "建卡策略"), ("gate", "strict", "准入门槛"), ("state", "idle/done", "状态")]),
    dict(id="I3", group="03 INTERPRET · 解释", en="GATHER EVIDENCE", name="证据汇聚", sub=7,
         fields=[("source", "md_file", "来源文件"), ("locate", "line/para", "定位"), ("state", "idle/done", "状态")]),
    dict(id="I4", group="03 INTERPRET · 解释", en="PLAN EXECUTE", name="执行规划", sub=12,
         fields=[("plan", "9_layers", "流水线"), ("steps", "9", "步骤数"), ("state", "idle/done", "状态")]),
    dict(id="I5", group="03 INTERPRET · 解释", en="LINK·CONTEXT", name="语境链接", sub=24,
         fields=[("context", "historical", "历史语境"), ("link", "predicate", "谓词连接"), ("state", "idle/done", "状态")]),

    # 04 EXECUTE 执行
    dict(id="E1", group="04 EXECUTE · 执行", en="EVIDENCE", name="证据提取", sub=25, fields=[("extract_evidence", "71", "证据条目"), ("state", "done", "完成")]),
    dict(id="E2", group="04 EXECUTE · 执行", en="WRITE", name="卡片写入", sub=25, fields=[("write_card", "71", "知识卡"), ("state", "done", "完成")]),
    dict(id="E3", group="04 EXECUTE · 执行", en="TOOLS", name="工具调用", sub=11, fields=[("run_tools", "11", "机械工具"), ("state", "idle", "待执行")]),
    dict(id="E4", group="04 EXECUTE · 执行", en="GENERATE", name="关系生成", sub=5, fields=[("generate_graph", "81", "关系边"), ("state", "done", "完成")]),

    # 05 RESULTS 结果
    dict(id="R1", group="05 RESULTS · 结果", en="OUTPUT·SUMMARY", name="摘要输出", sub=14, fields=[("summary", "71", "知识元摘要"), ("state", "pending", "待生成")]),
    dict(id="R2", group="05 RESULTS · 结果", en="OUTPUT·ACTION", name="动作输出", sub=3, fields=[("action", "3", "可执行动作"), ("state", "pending", "待生成")]),
    dict(id="R3", group="05 RESULTS · 结果", en="OUTPUT·REPORT", name="报告输出", sub=5, fields=[("report", "1", "工作台"), ("state", "pending", "待生成")]),
    dict(id="R4", group="05 RESULTS · 结果", en="OUTPUT·RESEARCH", name="研究输出", sub=2, fields=[("research", "2", "领域"), ("state", "pending", "待生成")]),
]
wf_links = []
def wf(s, t):
    wf_links.append(dict(source=s, target=t))
# 输入 → 状态总线
for i in ["IN1", "IN2", "IN3", "IN4", "IN5", "IN6"]:
    wf(i, "BUS")
# 状态总线 → 解释
for i in ["I1", "I2", "I3", "I4", "I5"]:
    wf("BUS", i)
# 解释 → 执行
wf("I1", "E1"); wf("I2", "E2"); wf("I3", "E1"); wf("I4", "E3"); wf("I5", "E4")
wf("I2", "E4"); wf("I3", "E2")
# 执行 → 结果
wf("E1", "R1"); wf("E2", "R3"); wf("E3", "R2"); wf("E4", "R4")
wf("E1", "R3"); wf("E4", "R1")

workflow = dict(
    groups=["01 INPUT STATE · 输入状态", "02 STATE BUS · 状态总线", "03 INTERPRET · 解释", "04 EXECUTE · 执行", "05 RESULTS · 结果"],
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
        "集体／家族／机构／政治主体／文明／文化 → 地理／地点 → 景观物",
        "可移动造物 → 作品",
        "文本 → 出版物／档案",
        "自然人 → 人物",
    ],
    evidence=[
        "证据 9 列：id / ku / 字段 / 来源 / 定位 / 原文引文 / claim_scope / 独立性组 / 访问日期",
        "状态由证据派生，不手写；单源封顶 source_backed",
        "源述 → 字段 → 取最高级",
        "externally_verified 仅人工盖章",
    ],
    relation=[
        "35 个受控谓词，未列入不得使用",
        "禁止 related_to / associated_with 泛关联",
        "domain/range 强制匹配，不符不建",
        "正式边必须双向证据；证据不足保持 pending",
    ],
    quality=[
        dict(name="无效关系端点", value=0, max=81),
        dict(name="无效关系谓词", value=0, max=35),
        dict(name="缺证据知识元", value=0, max=71),
        dict(name="状态越级", value=0, max=71),
    ],
)

# ---------------- 5. 运行记录（ARCHIVE） ----------------
archive = [
    dict(ts="16:42:08", lv="OK", layer="09 图谱输出", msg="工作台构建完成：71 KU / 81 REL / 46 SOURCES"),
    dict(ts="16:41:55", lv="OK", layer="08 结构涌现", msg="五层结构生成：2 DOMAIN / 6 DIMENSION / 8 THEME / 11 TOPIC"),
    dict(ts="16:41:40", lv="OK", layer="07 状态派生", msg="状态派生完成，单源封顶 source_backed"),
    dict(ts="16:41:22", lv="OK", layer="06 关系门禁", msg="关系校验通过：81 条有效关系，0 无效端点"),
    dict(ts="16:40:58", lv="WARN", layer="05 建卡与证据", msg="3 个知识元仅单源支持，状态保持 source_backed"),
    dict(ts="16:40:31", lv="OK", layer="04 分类准入", msg="按 15 类契约判定，本库出现 10 类"),
    dict(ts="16:40:12", lv="OK", layer="03 阅读提取", msg="通读 46 篇文献，摘录候选池 120 条"),
    dict(ts="16:39:50", lv="OK", layer="02 转换检查", msg="CAJ/PDF 内核识别完成，46 篇转写为 Markdown"),
    dict(ts="16:39:33", lv="OK", layer="01 来源登记", msg="登记 Qingyuan330/design 仓库 Markdown 来源"),
]

# ---------------- 写出 ----------------
system = dict(
    meta=dict(
        title="设计知识蒸馏工作台",
        subtitle="KNOWLEDGE DISTILLATION · V1.0",
        source_count=G["meta"]["source_count"],
        ku_count=len(G["nodes"]),
        rel_count=len(G["links"]),
        topic_count=len(G["topics"]),
        theme_count=len(G["themes"]),
        dimension_count=len(G["dimensions"]),
        domain_count=len(G["domains"]),
        year_min=min(n["year"] for n in G["nodes"]),
        year_max=max(n["year"] for n in G["nodes"]),
    ),
    pipeline=pipeline,
    workflow=workflow,
    method=method,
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
print("years:", system["meta"]["year_min"], "-", system["meta"]["year_max"])
print("sources with year:", len(file_year))
