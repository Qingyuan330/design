# 孟菲斯设计知识蒸馏工作台（Memphis Knowledge Distillation Workbench）

一个基于本仓库「孟菲斯设计」专题文献库的知识蒸馏系统。参照《知识蒸馏系统搭建手册》的语义契约、COPYS 工作流包的受控词表思路、AURORA 极光工作台的交互形态与课程演示视频，把 `孟菲斯设计/` 下的 25 篇专题文献蒸馏为可追溯的知识元网络，并以总览、图谱、运行工作流、运行记录、知识结构、来源登记、标准与门槛七个模块呈现。

**专题边界**：仅收录「主题＝孟菲斯设计」检索所得的 25 篇文献及其派生知识元，不含任何其他专题内容。仓库根目录中原有的其他专题资料已迁往 `Qingyuan330/data`。

## 打开方式

- **在线**：https://qingyuan330.github.io/design/knowledge-atlas/ （仓库已启用 GitHub Pages，根入口自动跳转）
- **离线**：双击 `index.html`（纯静态、无外部依赖、无需联网）。推荐桌面浏览器，窗口宽度 ≥ 1100px。

## 七个模块

| 模块 | 内容 |
|---|---|
| **总览** | 库藏统计（25 来源 / 51 KU / 63 关系 / 1 领域）、9 层蒸馏流水线、领域卡片 |
| **知识元图谱** | 散点式动态导图：拖拽、缩放、框选、详情、类型/主题筛选、2013—2025 年份演化时间轴 |
| **运行工作流** | 节点式 DAG：5 组 20 节点，播放 / 暂停 / 单步 / 复位驱动状态机演示 |
| **运行记录** | 构建日志的演示回放，按层级过滤（非真实模型运行记录） |
| **知识结构** | KU → Topic → Theme → Dimension → Domain 五层结构，成员来自真实登记 |
| **来源登记** | 25 篇专题文献清单与证据状态 |
| **标准与门槛** | 15 类知识元契约、21 个受控谓词、证据九列、`data/validation.json` 的真实校验结果 |

## 图谱核心交互

| 操作 | 效果 |
|---|---|
| 拖动节点 | 重新布局，观察关系牵连 |
| 拖动空白 | 平移画布；滚轮以光标为中心缩放 |
| 单击节点 | 右侧显示知识元卡片：陈述、逐字原文与行号、证据状态、所属 Topic、关系及判读状态 |
| 双击节点 | 锁定详情并将镜头居中；Shift 拖动框选多个知识元 |
| ⌘/Ctrl + K | 搜索知识元；空格播放 / 暂停巡游；F 适配全图；Esc 清除选择 |

主题筛选与结构页均使用 `topic_memberships` 的真实成员映射，不再按关键词猜测。底部时间轴按文献发表年份回放知识元累积。

## 分层与数据契约

遵循手册「**Agent 做语义，脚本做机械**」：语义判定登记在 `rules/`，脚本只做读取、逐字原文抽取、状态派生、机械校验与投影。

```
rules/   语义登记（人工 / Agent 判定，脚本只读）
├── units.json         51 个知识元的语义字段（不含派生状态）
├── relations.json     63 条关系语义登记
├── predicates.json    21 个受控谓词：domain / range / inverse / 语义族
└── structure.json     五层结构 + KU→Topic 多对多成员
data/    证据与派生
├── source-registry.json    25 篇来源登记（doc_id / 独立性组）
├── evidence.json           53 条九列证据（逐字原文 + 行号）
├── relation-reviews.jsonl  63 条关系判读台账（含断言指纹）
├── validation.json         12 项只读机械校验结果
├── graph.json / graph-data.js
└── system.json / system-data.js
```

- **知识元**：51 个，按手册 15 类契约判类（本库出现 10 类）。老师材料中另有 COPYS 的 8 类、`知识元分析` 的八/九类写法，三者不一致；本项目以时间最新的《搭建手册》15 类为准，关系层参考 COPYS 受控词表与反向映射。
- **证据**：九列 `evidence_id / ku_id / field / source_id / source_span / original_quote / claim_scope / independence_group / accessed_date`；原文逐字取自专题 Markdown 并附 `L<n>` 行号。
- **状态派生**：`evidence_status` 与 `confidence` 由证据记录与独立性组计算，生成器不含手填状态参数。单源封顶 `source_backed`（47），两个独立组互证为 `partially_verified`（2），无逐字原文为 `unverified`（2）。`externally_verified` 与 `high` 仅人工盖章，本库未使用。
- **关系**：63 条，21 个受控谓词（已删除泛关联「关联」）；逐条校验谓词白名单、`domain/range`、反向谓词，并绑定 `evidence_ref` 与断言指纹。泛关联 `related_to / associated_with` 禁止使用。
- **结构**：KU → Topic（5）→ Theme（4）→ Dimension（3）→ Domain（1），多对多网状；层级与成员登记在 `rules/structure.json`，脚本只做投影。
- **质量门槛**：`data/validation.json` 由 `build_graph.py` 生成，9 项通过、3 项证据缺口如实披露（pending 边 2、逐字原文缺失 2、宽匹配证据 12 需人工复核）。**机械通过不等于语义成立**，未达零值的项目按实测值保留，不删除、不抹平。
- **演化轴**：以来源文献发表年份为锚点（2013—2025），非概念自身历史年份。

### 重新生成数据

```bash
python build_rules.py     # 语义登记 + 逐字原文抽取 → rules/ 与 data/ 证据层
python build_graph.py     # 状态派生 + 机械校验 → graph.json / validation.json
python build_system.py    # 流水线 / 工作流 / 契约 / 日志 + 浏览器直载版
```

生成器会把结构性错误（端点、谓词、类型、成员缺失）立即阻断；证据缺口只如实记录，不伪装成通过。所有统计量均从数据文件动态派生，不写死数字。

## 目录

```
knowledge-atlas/
├── index.html           七模块页面结构
├── style.css            极光风格样式
├── app.js               图谱物理布局、工作流状态机与各模块交互
├── build_rules.py       规则层与证据层生成器
├── build_graph.py       状态派生、门禁校验与图谱投影
├── build_system.py      流水线 / 工作流 / 契约 / 日志生成器
├── rules/               语义登记（见上）
├── data/                证据与派生数据（见上）
└── README.md
```

## 边界说明

本项目包含规则层、证据层与呈现层，但**尚未展开为手册要求的完整六工作区形态**：知识卡目前以结构化 JSON 承载，没有「一卡一 md 文件 + 内容五节 + 元数据 14 项」，证据定位以行号为主而非印刷页码，`01-rules/`、`02-sources/`、`03-knowledge/units/`、`05-scripts/` 等目录与 23 个校验脚本也未整体复刻。运行工作流是对流水线的可视化演示，不调用真实模型或服务。证据状态为单源支持的诚实降级，不代表事实已独立核实。
