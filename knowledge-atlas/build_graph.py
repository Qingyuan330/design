# -*- coding: utf-8 -*-
"""知识元图谱数据生成器（孟菲斯设计专题）。

语义内容（知识元、关系、五层结构）按《知识蒸馏系统搭建手册》契约人工判定；
本脚本只负责把语义内容序列化为 graph.json，不判类型、不判关系方向。

专题边界：仅收录「主题=孟菲斯设计」检索所得的 25 篇文献及其派生的知识元，
不含任何其他专题。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent
SRC_DIR = "孟菲斯设计"

# ---------------- 五层结构（单专题） ----------------
domains = [
    dict(id="D1", name="孟菲斯设计：语境与流变", en="Memphis Design in Context",
         note="以孟菲斯为个案，考察设计思潮的历史动因、形式语言与后续影响"),
]
dimensions = [
    dict(id="DM1", name="历史语境", domain="D1", note="消费社会、后现代主义与批判理论的交织"),
    dict(id="DM2", name="形式语言", domain="D1", note="色彩、纹样、材料与装饰的编码方式"),
    dict(id="DM3", name="跨领域流变", domain="D1", note="形式语言在海报、室内、陶瓷、新媒体中的迁移"),
]
themes = [
    dict(id="TH1", name="孟菲斯的兴起语境", dimension="DM1"),
    dict(id="TH2", name="批判理论与美学源流", dimension="DM1"),
    dict(id="TH3", name="高饱和与几何编码", dimension="DM2"),
    dict(id="TH4", name="跨媒介应用谱系", dimension="DM3"),
]
topics = [
    dict(id="T1", name="1981年意大利消费社会与孟菲斯成立", theme="TH1"),
    dict(id="T2", name="法兰克福学派／现象学／解构主义三条源流", theme="TH2"),
    dict(id="T3", name="索特萨斯：大众消费还是精英设计", theme="TH2"),
    dict(id="T4", name="撞色、几何纹样、非常规材料与戏谑装饰", theme="TH3"),
    dict(id="T5", name="孟菲斯在海报、室内、陶瓷、H5、景观中的迁移", theme="TH4"),
]

# ---------------- 知识元 ----------------
# 字段: id, title, en, type, domain, brief, source, evidence_status, confidence
N = []
def ku(id, title, en, typ, domain, brief, source, status="source_backed", conf="medium"):
    N.append(dict(id=id, title=title, en=en, type=typ, domain=domain,
                  brief=brief, source=source, evidence_status=status, confidence=conf))

# --- 人物 ---
ku("sottsass", "埃托雷·索特萨斯", "Ettore Sottsass", "person", "D1",
   "孟菲斯创始人，从奥利维蒂时期的产品设计转向80年代的后现代探索；其50—80年代取向被解读为大众消费与精英设计之间的张力。",
   "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md", "partially_verified", "medium")
ku("sparke", "彭妮·斯帕克", "Penny Sparke", "person", "D1",
   "设计史学者，孟菲斯同时期观察者，提供一手叙事与意大利批判性设计的历史梳理。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("tanglin", "唐霖", "Tang Lin", "person", "D1", "与张夫也共同梳理孟菲斯设计的三条美学源流。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("zhangfuye", "张夫也", "Zhang Fuye", "person", "D1", "设计理论学者，参与孟菲斯美学源流研究。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("chuxiaoqing", "楚小庆", "Chu Xiaoqing", "person", "D1", "以索特萨斯为个案，分析其产品设计取向中的消费与精英张力。",
   "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md")
ku("lujinghua", "卢婧华", "Lu Jinghua", "person", "D1", "从消费主义视角研究1980年代意大利孟菲斯艺术。",
   "消费主义视域下1980年代意大利孟菲斯艺术研究_卢婧华.md")
ku("zhangming", "张明", "Zhang Ming", "person", "D1", "以“40年媚俗与优雅”概括孟菲斯的历史评价变迁。",
   "孟菲斯：40年媚俗与优雅_张明.md")
ku("baoyixi", "鲍懿喜", "Bao Yixi", "person", "D1", "从视觉文化视角研究工业设计的产品视觉性深层结构。",
   "产品视觉性的深层结构——一个研究工业设计的视觉文化视角_鲍懿喜.md")

# --- 机构 / 地点 ---
ku("memphis-group", "孟菲斯集团", "Memphis Milano", "institution", "D1",
   "1981年成立于米兰的设计师团体，以反现代主义的色彩、纹样与戏谑姿态介入后现代设计。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md", "partially_verified")
ku("italy", "意大利", "Italy", "place", "D1",
   "孟菲斯兴起的地理与制度语境，70—80年代激进设计运动与消费社会交织。",
   "意大利的批判性设计(1965-1985)_彭妮·斯帕克.md")
ku("milan", "米兰", "Milan", "place", "D1", "孟菲斯集团成立与活动的城市，意大利设计产业中心。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")

# --- 文化 / 观念 ---
ku("postmodernism", "后现代主义", "Postmodernism", "culture", "D1",
   "孟菲斯所属的整体设计思潮，反对现代主义的功能决定论，转向符号、历史与多元。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("pop-design", "波普设计", "Pop Design", "culture", "D1",
   "以大众文化、鲜艳色彩与消费符号为资源的60年代设计潮流，是孟菲斯的形式先导。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("consumerism80", "1980年代消费社会", "Consumer Society (1980s)", "culture", "D1",
   "孟菲斯兴起的经济语境：消费繁荣、符号消费与设计的大众化。",
   "消费主义视域下1980年代意大利孟菲斯艺术研究_卢婧华.md")
ku("critical-design", "批判性设计", "Critical Design", "concept", "D1",
   "1965—1985年意大利设计中以批判姿态介入社会与消费议题的实践谱系。",
   "意大利的批判性设计(1965-1985)_彭妮·斯帕克.md")
ku("frankfurt", "法兰克福学派批判美学", "Frankfurt School Critical Aesthetics", "concept", "D1",
   "唐霖等梳理的第一条美学源流，强调对文化工业与消费的批判。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("phenomenology", "现象学美学", "Phenomenological Aesthetics", "concept", "D1",
   "唐霖等梳理的第二条源流，关注知觉经验与物的显现。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("deconstruction", "解构主义美学", "Deconstructive Aesthetics", "concept", "D1",
   "唐霖等梳理的第三条源流，松动现代主义的确定性与等级。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("kitsch-elegance", "媚俗与优雅", "Kitsch and Elegance", "concept", "D1",
   "张明用以描述孟菲斯四十年间评价从“媚俗”到“优雅”的翻转。",
   "孟菲斯：40年媚俗与优雅_张明.md")
ku("elite-mass", "大众消费与精英设计", "Mass Consumption vs Elite Design", "concept", "D1",
   "楚小庆分析索特萨斯产品取向的核心问题意识。",
   "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md")

# --- 术语 / 形式语言 ---
ku("color-clash", "高饱和撞色", "High-saturation Color Clash", "term", "D1",
   "孟菲斯形式语言核心：以高纯度对比色打破现代主义的克制配色。",
   "孟菲斯色彩语言在海报设计中的运用_秦丽.md")
ku("geometric", "几何纹样", "Geometric Pattern", "term", "D1",
   "以点线面、方格、斑马纹等抽象几何作为装饰母题。",
   "孟菲斯色彩语言在现代商业海报中的应用研究_梁澄.md")
ku("unconventional-mat", "非常规材料", "Unconventional Materials", "term", "D1",
   "使用塑料层压板、金属箔等非传统材料，强调材料的感官与反讽。",
   "孟菲斯：40年媚俗与优雅_张明.md")
ku("playful-ornament", "戏谑装饰", "Playful Ornament", "term", "D1",
   "以幽默、反讽、游戏化的装饰挑战“少即是多”的信条。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("visual-structure", "产品视觉性深层结构", "Deep Structure of Product Visuality", "term", "D1",
   "鲍懿喜从视觉文化视角提出的产品视觉性分析框架。",
   "产品视觉性的深层结构——一个研究工业设计的视觉文化视角_鲍懿喜.md")

# --- 作品 / 事件 ---
ku("tahiti", "Tahiti 台灯", "Tahiti Lamp", "work", "D1",
   "索特萨斯1981年代表作，以鲜艳配色与拟人化造型标志孟菲斯语言。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md", "unverified", "low")
ku("carlton", "Carlton 书架", "Carlton Bookcase", "work", "D1",
   "索特萨斯1981年作品，被视作孟菲斯最知名的家具符号。",
   "孟菲斯：40年媚俗与优雅_张明.md", "unverified", "low")
ku("founding", "孟菲斯成立（1981）", "Memphis Founded (1981)", "event", "D1",
   "1981年索特萨斯等人在米兰成立孟菲斯集团，成为后现代设计标志事件。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("dissolution", "孟菲斯解散（1987）", "Memphis Dissolved (1987)", "event", "D1",
   "1987年集团停止活动，但其形式语言持续影响后续设计。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")

# --- 出版物（核心文献） ---
ku("pub-aesthetics", "《“孟菲斯”设计的美学源流探析》", "Aesthetic Origins of Memphis", "publication", "D1",
   "唐霖、张夫也，文艺争鸣2022，CSSCI；系统梳理三条美学源流。",
   "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("pub-sparke", "《孟菲斯，1981—1987年》", "Memphis 1981–1987", "publication", "D1",
   "斯帕克、汪芸，装饰2021，CSSCI；一手叙事与反思。",
   "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("pub-critical", "《意大利的批判性设计》", "Italian Critical Design", "publication", "D1",
   "斯帕克、汪芸，装饰2016，CSSCI；批判性设计谱系。",
   "意大利的批判性设计(1965-1985)_彭妮·斯帕克.md")
ku("pub-sottsass", "《大众消费还是精英设计？》", "Mass Consumption or Elite Design?", "publication", "D1",
   "楚小庆，装饰2013，CSSCI；索特萨斯取向研究。",
   "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md")
ku("pub-kitsch", "《孟菲斯：40年媚俗与优雅》", "Memphis: 40 Years", "publication", "D1",
   "张明，装饰2021，CSSCI；历史评价的翻转。",
   "孟菲斯：40年媚俗与优雅_张明.md")

# --- 跨领域应用（工序 / 应用路径） ---
ku("app-poster", "海报设计应用", "Poster Design Application", "procedure", "D1",
   "孟菲斯色彩语言在商业海报中的迁移，强调撞色与几何构图。",
   "孟菲斯色彩语言在现代商业海报中的应用研究_梁澄.md")
ku("app-interior", "室内空间应用", "Interior Space Application", "procedure", "D1",
   "孟菲斯风格在室内装饰、儿童空间与商业空间中的运用。",
   "孟菲斯风格元素在室内设计装饰中的应用_康悦.md")
ku("app-ceramics", "陶瓷装饰应用", "Ceramic Decoration Application", "procedure", "D1",
   "孟菲斯语言在现代陶瓷装饰中的转译研究。",
   "“孟菲斯”设计风格在现代陶瓷装饰中的应用_刘璐.md")
ku("app-h5", "新媒体 H5 应用", "New Media H5 Application", "procedure", "D1",
   "孟菲斯风格在H5等新媒体界面中的动态化应用。",
   "新媒体时代下“孟菲斯”风格的设计应用研究_张圆.md")
ku("app-landscape", "景观表达应用", "Landscape Expression", "procedure", "D1",
   "孟菲斯风格与侗族文化符号结合的景观表达。",
   "基于孟菲斯风格的三江程阳八寨侗族文化符号的景观表达研究_田凡超.md")
ku("app-brand", "品牌形象应用", "Brand Identity Application", "procedure", "D1",
   "基于孟菲斯风格的食品／文创品牌形象设计。",
   "基于孟菲斯风格的“其妙”休闲食品品牌形象设计应用研究_王奥翔.md")
ku("app-leather", "皮革服装多元化应用", "Leather Garment Diversification", "procedure", "D1",
   "以孟菲斯风格为参照，讨论皮革服装设计在造型与色彩上的多元化路径。",
   "从孟菲斯风格看皮革服装设计的多元化发展_史甜祎.md")
ku("app-3d", "3D 视觉动效应用", "3D Motion Graphics Application", "procedure", "D1",
   "将孟菲斯的几何与配色语言转译为三维动态视觉，构成风格的时间维度延伸。",
   "基于孟菲斯设计风格的3D视觉动效设计研究_张鑫乐.md")
ku("app-kindergarten", "儿童室内空间色彩表达", "Color in Children's Interior", "procedure", "D1",
   "以乡镇幼儿园为例，检验孟菲斯高饱和色彩在儿童空间中的适用边界。",
   "孟菲斯色彩在儿童室内空间的表达——以乡镇幼儿园为例_杨铭琬.md")
ku("app-market", "创意市集设计应用", "Creative Market Design", "procedure", "D1",
   "孟菲斯风格在创意市集视觉与展陈系统中的场景化落地。",
   "孟菲斯风格在创意市集设计中的应用_李周尧.md")
ku("app-interior-peng", "室内空间应用（彭玲俐）", "Interior Space Application (Peng)", "procedure", "D1",
   "从空间界面与陈设角度讨论孟菲斯风格元素在室内空间中的组织方式。",
   "孟菲斯风格在室内空间中的应用_彭玲俐.md")
ku("app-interior-wang", "现代室内设计应用研究", "Modern Interior Design Application", "procedure", "D1",
   "以现代室内设计为对象，归纳孟菲斯风格元素的转译方法与适用条件。",
   "孟菲斯风格在现代室内设计中的应用研究_王若颖.md")
ku("app-leathergoods", "皮具设计应用", "Leather Goods Design Application", "procedure", "D1",
   "孟菲斯几何纹样与撞色在皮具产品上的图案化转译。",
   "孟菲斯风格在皮具设计中的研究与应用_王媛.md")
ku("app-redculture", "红色文化主题宣传画应用", "Red Culture Propaganda Poster", "procedure", "D1",
   "孟菲斯形式语言与武汉红色文化主题宣传画的结合，检验风格与本土叙事的兼容性。",
   "孟菲斯风格武汉红色文化主题宣传画设计研究_余劲松.md")
ku("app-culturalcreative", "文创产品设计应用", "Cultural Creative Product Design", "procedure", "D1",
   "以南昌“豫章好礼”为例，将孟菲斯风格用于地域文创产品的视觉开发。",
   "孟菲斯风格的南昌“豫章好礼”文创产品设计应用研究_欧阳楷文.md")
ku("app-packaging", "食品包装色彩应用", "Food Packaging Color Application", "procedure", "D1",
   "提取孟菲斯色彩元素用于食品包装，讨论高饱和配色对识别度的影响。",
   "孟菲斯风格色彩元素在食品包装设计中的运用与研究_万金灵.md")
ku("bauhaus", "包豪斯与现代主义", "Bauhaus & Modernism", "culture", "D1",
   "以功能决定论与“少即是多”为信条的现代主义设计传统，是孟菲斯明确反叛的参照系。",
   "孟菲斯与包豪斯_花花小马.md")

# ---------------- 来源路径解析 ----------------
for n in N:
    if not n["source"].startswith(SRC_DIR + "/"):
        n["source"] = SRC_DIR + "/" + n["source"]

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

for n in N:
    n["source"] = resolve(n["source"])

# 索特萨斯条目名有全角标点差异，统一取已解析成功的同文献路径
_paths = {n["id"]: n["source"] for n in N}
for n in N:
    if "索特萨斯20世纪50" in n["source"]:
        n["source"] = _paths["pub-sottsass"]

# ---------------- 关系（受控谓词） ----------------
L = []
def link(s, t, p, note=""):
    L.append(dict(source=s, target=t, predicate=p, note=note))

link("sottsass", "memphis-group", "创立", "索特萨斯为孟菲斯创始人")
link("memphis-group", "milan", "发生于", "1981年成立于米兰")
link("memphis-group", "italy", "发生于", "意大利设计语境")
link("founding", "memphis-group", "标志事件", "1981年成立")
link("dissolution", "memphis-group", "标志事件", "1987年解散")
link("sparke", "pub-sparke", "作者", "一手叙事")
link("sparke", "pub-critical", "作者", "批判性设计梳理")
link("tanglin", "pub-aesthetics", "作者", "")
link("zhangfuye", "pub-aesthetics", "作者", "")
link("chuxiaoqing", "pub-sottsass", "作者", "")
link("lujinghua", "consumerism80", "研究", "")
link("zhangming", "pub-kitsch", "作者", "")
link("baoyixi", "visual-structure", "提出", "")
link("pub-aesthetics", "frankfurt", "论证", "源流一")
link("pub-aesthetics", "phenomenology", "论证", "源流二")
link("pub-aesthetics", "deconstruction", "论证", "源流三")
link("frankfurt", "critical-design", "源流", "")
link("phenomenology", "critical-design", "源流", "")
link("deconstruction", "critical-design", "源流", "")
link("postmodernism", "pop-design", "源流", "")
link("pop-design", "memphis-group", "影响", "形式先导")
link("consumerism80", "memphis-group", "历史语境", "")
link("consumerism80", "elite-mass", "议题", "")
link("critical-design", "memphis-group", "思想背景", "")
link("sottsass", "elite-mass", "体现", "产品取向的核心张力")
link("pub-sottsass", "elite-mass", "论证", "")
link("pub-kitsch", "kitsch-elegance", "提出", "")
link("memphis-group", "color-clash", "形式语言", "")
link("memphis-group", "geometric", "形式语言", "")
link("memphis-group", "unconventional-mat", "形式语言", "")
link("memphis-group", "playful-ornament", "形式语言", "")
link("color-clash", "postmodernism", "体现", "反现代主义配色")
link("geometric", "postmodernism", "体现", "")
link("playful-ornament", "kitsch-elegance", "关联", "")
link("sottsass", "tahiti", "创作者", "1981")
link("sottsass", "carlton", "创作者", "1981")
link("tahiti", "memphis-group", "代表作", "")
link("carlton", "memphis-group", "代表作", "")
link("color-clash", "app-poster", "应用于", "")
link("geometric", "app-poster", "应用于", "")
link("color-clash", "app-interior", "应用于", "")
link("geometric", "app-interior", "应用于", "")
link("unconventional-mat", "app-ceramics", "应用于", "")
link("color-clash", "app-h5", "应用于", "")
link("geometric", "app-landscape", "应用于", "")
link("color-clash", "app-brand", "应用于", "")
link("app-poster", "dissolution", "后续影响", "形式语言在解散后持续迁移")
link("app-interior", "dissolution", "后续影响", "")
link("visual-structure", "app-poster", "分析框架", "")
link("color-clash", "app-leather", "应用于", "")
link("geometric", "app-3d", "应用于", "")
link("color-clash", "app-kindergarten", "应用于", "")
link("geometric", "app-market", "应用于", "")
link("color-clash", "app-interior-peng", "应用于", "")
link("unconventional-mat", "app-interior-wang", "应用于", "")
link("geometric", "app-leathergoods", "应用于", "")
link("color-clash", "app-redculture", "应用于", "")
link("geometric", "app-culturalcreative", "应用于", "")
link("color-clash", "app-packaging", "应用于", "")
link("app-3d", "dissolution", "后续影响", "形式语言向动态媒介迁移")
link("app-culturalcreative", "dissolution", "后续影响", "")
link("bauhaus", "postmodernism", "对照", "功能决定论与后现代多元的对照")
link("memphis-group", "bauhaus", "批评/回应", "以反现代主义姿态回应包豪斯传统")

# ---------------- 质量校验 ----------------
ids = {n["id"] for n in N}
bad = [l for l in L if l["source"] not in ids or l["target"] not in ids]
missing = [n["source"] for n in N if not (REPO / n["source"]).exists()]
assert not bad, f"无效关系端点: {bad}"
assert not missing, f"来源文件不存在: {missing}"

predicates = sorted({l["predicate"] for l in L})
sources = sorted({n["source"] for n in N})
source_files = sorted(f.relative_to(REPO).as_posix()
                      for f in (REPO / SRC_DIR).glob("*.md") if f.name != "文献清单.md")

data = dict(
    meta=dict(
        title="孟菲斯设计知识元图谱",
        subtitle="Memphis Design Knowledge Unit Atlas · 基于 Qingyuan330/design 专题文献库",
        built="2026-12-08",
        subject="孟菲斯设计（Memphis Design, 1981—1987）",
        source_count=len(source_files),
        ku_count=len(N),
        rel_count=len(L),
        domain_count=len(domains),
        dimension_count=len(dimensions),
        theme_count=len(themes),
        topic_count=len(topics),
        predicate_count=len(predicates),
        note="知识元与关系按《知识蒸馏系统搭建手册》语义契约人工抽取；状态为 source_backed / partially_verified / unverified，未做独立核实。仅收录孟菲斯设计专题文献。",
        predicates=predicates,
        sources=source_files,
    ),
    domains=domains, dimensions=dimensions, themes=themes, topics=topics,
    nodes=N, links=L
)

out = ROOT / "data" / "graph.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("sources:", len(source_files), "nodes:", len(N), "links:", len(L),
      "predicates:", len(predicates), "ku_sources:", len(sources))
