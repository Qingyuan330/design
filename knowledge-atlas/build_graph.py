# -*- coding: utf-8 -*-
"""知识元图谱数据生成器。
语义内容（知识元、关系、五层结构）按《知识蒸馏系统搭建手册》契约人工判定；
本脚本只负责把语义内容序列化为 graph.json，不判类型、不判关系方向。
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent

# ---------------- 五层结构 ----------------
domains = [
    dict(id="D1", name="设计思潮的语境与流变", en="Design Thought in Context", note="以孟菲斯为个案，考察设计思潮的历史动因、形式语言与后续影响"),
    dict(id="D2", name="宠物服饰设计与情感转向", en="Pet Apparel & Emotional Design", note="考察宠物服饰的情感化、智能化与传统文化转译"),
]
dimensions = [
    dict(id="DM1", name="历史语境", domain="D1", note="消费社会、后现代主义与批判理论的交织"),
    dict(id="DM2", name="形式语言", domain="D1", note="色彩、纹样、材料与装饰的编码方式"),
    dict(id="DM3", name="跨领域流变", domain="D1", note="形式语言在海报、室内、文创、新媒体中的迁移"),
    dict(id="DM4", name="情感与文化", domain="D2", note="人宠关系、传统元素与审美转译"),
    dict(id="DM5", name="功能与智能", domain="D2", note="物联网、智能化与交互设计"),
    dict(id="DM6", name="产业与市场", domain="D2", note="宠物经济、品牌与教育"),
]
themes = [
    dict(id="TH1", name="孟菲斯的兴起语境", dimension="DM1"),
    dict(id="TH2", name="批判理论与美学源流", dimension="DM1"),
    dict(id="TH3", name="高饱和与几何编码", dimension="DM2"),
    dict(id="TH4", name="跨媒介应用谱系", dimension="DM3"),
    dict(id="TH5", name="情感化设计与亲宠关系", dimension="DM4"),
    dict(id="TH6", name="传统元素的当代转译", dimension="DM4"),
    dict(id="TH7", name="智能交互与功能创新", dimension="DM5"),
    dict(id="TH8", name="宠物经济与产业教育", dimension="DM6"),
]
topics = [
    dict(id="T1", name="1981年意大利消费社会与孟菲斯成立", theme="TH1"),
    dict(id="T2", name="法兰克福学派／现象学／解构主义三条源流", theme="TH2"),
    dict(id="T3", name="索特萨斯：大众消费还是精英设计", theme="TH2"),
    dict(id="T4", name="撞色、几何纹样、非常规材料与戏谑装饰", theme="TH3"),
    dict(id="T5", name="孟菲斯在海报、室内、陶瓷、H5、景观中的迁移", theme="TH4"),
    dict(id="T6", name="诺曼情感化三层次与亲宠服装", theme="TH5"),
    dict(id="T7", name="共生理念与人宠协同设计", theme="TH5"),
    dict(id="T8", name="中国风、浮世绘、国风元素的转译", theme="TH6"),
    dict(id="T9", name="物联网与智能宠物服饰交互", theme="TH7"),
    dict(id="T10", name="植物染与功能性材料工艺", theme="TH7"),
    dict(id="T11", name="宠物经济、善因营销与微专业建设", theme="TH8"),
]

# ---------------- 知识元 ----------------
# 字段: id, title, en, type, domain, brief, source, evidence_status, confidence
N = []
def ku(id, title, en, typ, domain, brief, source, status="source_backed", conf="medium"):
    N.append(dict(id=id, title=title, en=en, type=typ, domain=domain,
                  brief=brief, source=source, evidence_status=status, confidence=conf))

# --- D1 人物 ---
ku("sottsass", "埃托雷·索特萨斯", "Ettore Sottsass", "person", "D1", "孟菲斯创始人，从奥利维蒂时期的产品设计转向80年代的后现代探索；其50—80年代取向被解读为大众消费与精英设计之间的张力。", "大众消费还是精英设计——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md", "partially_verified", "medium")
ku("sparke", "彭妮·斯帕克", "Penny Sparke", "person", "D1", "设计史学者，孟菲斯同时期观察者，提供一手叙事与意大利批判性设计的历史梳理。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("tanglin", "唐霖", "Tang Lin", "person", "D1", "与张夫也共同梳理孟菲斯设计的三条美学源流。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("zhangfuye", "张夫也", "Zhang Fuye", "person", "D1", "设计理论学者，参与孟菲斯美学源流研究。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("chuxiaoqing", "楚小庆", "Chu Xiaoqing", "person", "D1", "以索特萨斯为个案，分析其产品设计取向中的消费与精英张力。", "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md")
ku("lujinghua", "卢婧华", "Lu Jinghua", "person", "D1", "从消费主义视角研究1980年代意大利孟菲斯艺术。", "消费主义视域下1980年代意大利孟菲斯艺术研究_卢婧华.md")
ku("zhangming", "张明", "Zhang Ming", "person", "D1", "以“40年媚俗与优雅”概括孟菲斯的历史评价变迁。", "孟菲斯：40年媚俗与优雅_张明.md")
ku("baoyixi", "鲍懿喜", "Bao Yixi", "person", "D1", "从视觉文化视角研究工业设计的产品视觉性深层结构。", "产品视觉性的深层结构——一个研究工业设计的视觉文化视角_鲍懿喜.md")

# --- D1 机构/地点 ---
ku("memphis-group", "孟菲斯集团", "Memphis Milano", "institution", "D1", "1981年成立于米兰的设计师团体，以反现代主义的色彩、纹样与戏谑姿态介入后现代设计。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md", "partially_verified")
ku("italy", "意大利", "Italy", "place", "D1", "孟菲斯兴起的地理与制度语境，70—80年代设计 Radical 运动与消费社会交织。", "意大利的批判性设计(1965-1985)_彭妮·斯帕克.md")
ku("milan", "米兰", "Milan", "place", "D1", "孟菲斯集团成立与活动的城市，意大利设计产业中心。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")

# --- D1 文化/观念 ---
ku("postmodernism", "后现代主义", "Postmodernism", "culture", "D1", "孟菲斯所属的整体设计思潮，反对现代主义的功能决定论，转向符号、历史与多元。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("pop-design", "波普设计", "Pop Design", "culture", "D1", "以大众文化、鲜艳色彩与消费符号为资源的60年代设计潮流，是孟菲斯的形式先导。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("consumerism80", "1980年代消费社会", "Consumer Society (1980s)", "culture", "D1", "孟菲斯兴起的经济语境：消费繁荣、符号消费与设计的大众化。", "消费主义视域下1980年代意大利孟菲斯艺术研究_卢婧华.md")
ku("critical-design", "批判性设计", "Critical Design", "concept", "D1", "1965—1985年意大利设计中以批判姿态介入社会与消费议题的实践谱系。", "意大利的批判性设计(1965-1985)_彭妮·斯帕克.md")
ku("frankfurt", "法兰克福学派批判美学", "Frankfurt School Critical Aesthetics", "concept", "D1", "唐霖等梳理的第一条美学源流，强调对文化工业与消费的批判。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("phenomenology", "现象学美学", "Phenomenological Aesthetics", "concept", "D1", "唐霖等梳理的第二条源流，关注知觉经验与物的显现。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("deconstruction", "解构主义美学", "Deconstructive Aesthetics", "concept", "D1", "唐霖等梳理的第三条源流，松动现代主义的确定性与等级。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("kitsch-elegance", "媚俗与优雅", "Kitsch and Elegance", "concept", "D1", "张明用以描述孟菲斯四十年间评价从“媚俗”到“优雅”的翻转。", "孟菲斯：40年媚俗与优雅_张明.md")
ku("elite-mass", "大众消费与精英设计", "Mass Consumption vs Elite Design", "concept", "D1", "楚小庆分析索特萨斯产品取向的核心问题意识。", "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md")

# --- D1 术语/形式语言 ---
ku("color-clash", "高饱和撞色", "High-saturation Color Clash", "term", "D1", "孟菲斯形式语言核心：以高纯度对比色打破现代主义的克制配色。", "孟菲斯色彩语言在海报设计中的运用_秦丽.md")
ku("geometric", "几何纹样", "Geometric Pattern", "term", "D1", "以点线面、方格、斑马纹等抽象几何作为装饰母题。", "孟菲斯色彩语言在现代商业海报中的应用研究_梁澄.md")
ku("unconventional-mat", "非常规材料", "Unconventional Materials", "term", "D1", "使用塑料层压板、金属箔等非传统材料，强调材料的感官与反讽。", "孟菲斯：40年媚俗与优雅_张明.md")
ku("playful-ornament", "戏谑装饰", "Playful Ornament", "term", "D1", "以幽默、反讽、游戏化的装饰挑战“少即是多”的信条。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("visual-structure", "产品视觉性深层结构", "Deep Structure of Product Visuality", "term", "D1", "鲍懿喜从视觉文化视角提出的产品视觉性分析框架。", "产品视觉性的深层结构——一个研究工业设计的视觉文化视角_鲍懿喜.md")

# --- D1 作品/事件 ---
ku("tahiti", "Tahiti 台灯", "Tahiti Lamp", "work", "D1", "索特萨斯1981年代表作，以鲜艳配色与拟人化造型标志孟菲斯语言。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md", "unverified", "low")
ku("carlton", "Carlton 书架", "Carlton Bookcase", "work", "D1", "索特萨斯1981年作品，被视作孟菲斯最知名的家具符号。", "孟菲斯：40年媚俗与优雅_张明.md", "unverified", "low")
ku("founding", "孟菲斯成立（1981）", "Memphis Founded (1981)", "event", "D1", "1981年索特萨斯等人在米兰成立孟菲斯集团，成为后现代设计标志事件。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("dissolution", "孟菲斯解散（1987）", "Memphis Dissolved (1987)", "event", "D1", "1987年集团停止活动，但其形式语言持续影响后续设计。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")

# --- D1 出版物（核心文献） ---
ku("pub-aesthetics", "《“孟菲斯”设计的美学源流探析》", "Aesthetic Origins of Memphis", "publication", "D1", "唐霖、张夫也，文艺争鸣2022，CSSCI；系统梳理三条美学源流。", "“孟菲斯”设计的美学源流探析_唐霖.md")
ku("pub-sparke", "《孟菲斯，1981—1987年》", "Memphis 1981–1987", "publication", "D1", "斯帕克、汪芸，装饰2021，CSSCI；一手叙事与反思。", "孟菲斯,1981—1987年_一些文字与反思_彭妮·斯帕克.md")
ku("pub-critical", "《意大利的批判性设计》", "Italian Critical Design", "publication", "D1", "斯帕克、汪芸，装饰2016，CSSCI；批判性设计谱系。", "意大利的批判性设计(1965-1985)_彭妮·斯帕克.md")
ku("pub-sottsass", "《大众消费还是精英设计？》", "Mass Consumption or Elite Design?", "publication", "D1", "楚小庆，装饰2013，CSSCI；索特萨斯取向研究。", "大众消费还是精英设计_——索特萨斯20世纪50至80年代的产品设计取向_楚小庆.md")
ku("pub-kitsch", "《孟菲斯：40年媚俗与优雅》", "Memphis: 40 Years", "publication", "D1", "张明，装饰2021，CSSCI；历史评价的翻转。", "孟菲斯：40年媚俗与优雅_张明.md")

# --- D1 跨领域应用（观念/术语） ---
ku("app-poster", "海报设计应用", "Poster Design Application", "procedure", "D1", "孟菲斯色彩语言在商业海报中的迁移，强调撞色与几何构图。", "孟菲斯色彩语言在现代商业海报中的应用研究_梁澄.md")
ku("app-interior", "室内空间应用", "Interior Space Application", "procedure", "D1", "孟菲斯风格在室内装饰、儿童空间与商业空间中的运用。", "孟菲斯风格元素在室内设计装饰中的应用_康悦.md")
ku("app-ceramics", "陶瓷装饰应用", "Ceramic Decoration Application", "procedure", "D1", "孟菲斯语言在现代陶瓷装饰中的转译研究。", "“孟菲斯”设计风格在现代陶瓷装饰中的应用_刘璐.md")
ku("app-h5", "新媒体 H5 应用", "New Media H5 Application", "procedure", "D1", "孟菲斯风格在H5等新媒体界面中的动态化应用。", "新媒体时代下“孟菲斯”风格的设计应用研究_张圆.md")
ku("app-landscape", "景观表达应用", "Landscape Expression", "procedure", "D1", "孟菲斯风格与侗族文化符号结合的景观表达。", "基于孟菲斯风格的三江程阳八寨侗族文化符号的景观表达研究_田凡超.md")
ku("app-brand", "品牌形象应用", "Brand Identity Application", "procedure", "D1", "基于孟菲斯风格的食品／文创品牌形象设计。", "基于孟菲斯风格的“其妙”休闲食品品牌形象设计应用研究_王奥翔.md")

# --- D2 人物 ---
ku("norman", "唐纳德·诺曼", "Donald Norman", "person", "D2", "情感化设计三层次理论（本能／行为／反思）提出者，被宠物智能服饰研究用作理论基础。", "基于情感化需求的宠物智能服饰设计-宋媛瑞禄书果于宛齐.md")
ku("tianyaohui", "田耀辉", "Tian Yaohui", "person", "D2", "提出基于物联网的新型智能宠物服饰设计方案。", "宠物智能服饰交互设计创新-田耀辉王千沈凯译黎心蕾.md")
ku("shenyanping", "申炎平", "Shen Yanping", "person", "D2", "硕士论文研究亲宠服装的情感化设计。", "亲宠服装情感化设计研究_申炎平.md")
ku("luroufeng", "陆柔峰", "Lu Roufeng", "person", "D2", "研究植物染在宠物狗服装中的应用。", "植物染在宠物狗服装设计中的应用_陆柔峰.md")
ku("qusi yu", "屈思雨", "Qu Siyu", "person", "D2", "从日本浮世绘猫画分析宠物服饰审美特征。", "日本浮世绘艺术中猫服饰的审美特征探析_屈思雨.md")
ku("sunyufang", "孙玉芳", "Sun Yufang", "person", "D2", "探讨亲宠服装概念与情感表达。", "浅谈“亲宠”服装设计_孙玉芳.md")
ku("renyiwen", "任艺文", "Ren Yiwen", "person", "D2", "研究善因营销对宠物服装消费者认知与购买意愿的影响。", "善因营销对宠物服装消费者品牌认知和购买意愿影响研究-任艺文.md")
ku("husuifang", "胡穗芳", "Hu Suifang", "person", "D2", "探索宠物服饰微专业建设与产学研融合。", "数智时代高校微专业建设探索与实践——以“宠物服饰及周边产品设计”微专业为例-胡穗芳.md")

# --- D2 观念 ---
ku("emotional-design", "情感化设计", "Emotional Design", "concept", "D2", "以本能／行为／反思三层次组织设计，强调情感而非仅功能。", "基于情感化需求的宠物智能服饰设计-宋媛瑞禄书果于宛齐.md")
ku("symbiosis", "共生理念", "Symbiosis", "concept", "D2", "以人与宠物共生关系为设计出发点，强调双方的福祉。", "基于共生理念的宠物犬亲宠服装设计研究-郭子月.md")
ku("human-pet", "人宠协同", "Human–Pet Collaboration", "concept", "D2", "从人与宠物共同活动场景出发设计功能性服饰。", "人宠协同视角下的功能性宠物服饰设计——以宠物犬风雨衣为例-黄柠一戴伟芳程文莉.md")
ku("companion-econ", "陪伴经济", "Companion Economy", "concept", "D2", "独居人群增长推动宠物从“饲养”转向“情感陪伴”的经济形态。", "宠物智能服饰交互设计创新-田耀辉王千沈凯译黎心蕾.md")
ku("cause-marketing", "善因营销", "Cause-related Marketing", "concept", "D2", "将公益议题与品牌营销结合，影响消费者品牌认知与购买意愿。", "善因营销对宠物服装消费者品牌认知和购买意愿影响研究-任艺文.md")
ku("pet-economy", "宠物经济", "Pet Economy", "concept", "D2", "由养宠人群扩大与消费升级驱动的新兴市场，智能用品为增长点。", "宠物智能服饰交互设计创新-田耀辉王千沈凯译黎心蕾.md")

# --- D2 术语/工艺 ---
ku("qinchong", "亲宠服装", "Human–Pet Apparel", "term", "D2", "以人与宠物和谐关系的情感表达为核心、以舒适为设计基础的服装形式。", "浅谈“亲宠”服装设计_孙玉芳.md")
ku("smart-pet", "宠物智能服饰", "Smart Pet Apparel", "term", "D2", "基于物联网，监测宠物运动、睡眠、饮水等数据并可视化反馈的服饰。", "宠物智能服饰交互设计创新-田耀辉王千沈凯译黎心蕾.md")
ku("plant-dye", "植物染", "Plant Dyeing", "procedure", "D2", "以植物染料进行宠物服装染色的工艺，强调安全与可持续。", "植物染在宠物狗服装设计中的应用_陆柔峰.md")
ku("chinoiserie", "中国风 Chinoiserie", "Chinoiserie", "term", "D2", "17—18世纪欧洲对中国趣味的想象与再创造，被转译进当代宠物纺织品。", "17—18世纪欧洲“中国风Chinoiserie”在当代宠物纺织品设计中的应用-魏佩姗.md")
ku("ukiyoe-cat", "浮世绘猫服饰", "Ukiyo-e Cat Apparel", "term", "D2", "日本浮世绘猫画中的服饰款式、色彩与纹饰，作为宠物服饰审美资源。", "日本浮世绘艺术中猫服饰的审美特征探析_屈思雨.md")
ku("guofeng", "国风元素", "Guofeng Elements", "term", "D2", "中国传统文化符号在现代服装与亲宠服饰中的创新性应用。", "国风元素在亲宠服装服饰上的应用与创新研究-孔钟媛.md")
ku("functional-pet", "功能性宠物服饰", "Functional Pet Apparel", "term", "D2", "以风雨衣等具体场景为导向、兼顾宠物活动需求的设计。", "人宠协同视角下的功能性宠物服饰设计——以宠物犬风雨衣为例-黄柠一戴伟芳程文莉.md")
ku("micro-major", "微专业", "Micro-major", "term", "D2", "高校围绕产业需求设置的短周期、模块化人才培养单元。", "数智时代高校微专业建设探索与实践——以“宠物服饰及周边产品设计”微专业为例-胡穗芳.md")
ku("iot", "物联网", "IoT", "term", "D2", "智能宠物服饰的数据采集与传输基础技术。", "宠物智能服饰交互设计创新-田耀辉王千沈凯译黎心蕾.md")
ku("ai-design", "人工智能", "Artificial Intelligence", "term", "D2", "被用于宠物服装设计中的辅助生成与决策技术。", "人工智能在宠物服装设计中的应用研究-孔祥金.md")
ku("comfort", "舒适性设计", "Comfort-oriented Design", "term", "D2", "亲宠服装以舒适为设计基础的原则。", "浅谈“亲宠”服装设计_孙玉芳.md")

# --- D2 出版物 ---
ku("pub-emotional", "《亲宠服装情感化设计研究》", "Emotional Design of Pet Apparel", "publication", "D2", "申炎平硕士论文，系统研究亲宠服装情感化设计。", "亲宠服装情感化设计研究_申炎平.md")
ku("pub-smart", "《宠物智能服饰交互设计创新》", "Smart Pet Apparel Interaction", "publication", "D2", "田耀辉等，商业消费；提出物联网智能服饰方案。", "宠物智能服饰交互设计创新-田耀辉王千沈凯译黎心蕾.md")
ku("pub-plantdye", "《植物染在宠物狗服装设计中的应用》", "Plant Dyeing in Pet Apparel", "publication", "D2", "陆柔峰，植物染工艺研究。", "植物染在宠物狗服装设计中的应用_陆柔峰.md")
ku("pub-ukiyoe", "《日本浮世绘艺术中猫服饰的审美特征探析》", "Cat Apparel in Ukiyo-e", "publication", "D2", "屈思雨，宠物服饰审美资源研究。", "日本浮世绘艺术中猫服饰的审美特征探析_屈思雨.md")
ku("pub-symbiosis", "《基于共生理念的宠物犬亲宠服装设计研究》", "Symbiosis-based Pet Apparel", "publication", "D2", "郭子月硕士论文，共生理念设计研究。", "基于共生理念的宠物犬亲宠服装设计研究-郭子月.md")
ku("pub-chinoiserie", "《中国风在当代宠物纺织品设计中的应用》", "Chinoiserie in Pet Textiles", "publication", "D2", "魏佩姗，跨文化元素转译研究。", "17—18世纪欧洲“中国风Chinoiserie”在当代宠物纺织品设计中的应用-魏佩姗.md")

# 修正 id 中的空格，并把 D1 来源指向实际子目录；用文件名模糊匹配兜底差异
for n in N:
    if n["id"] == "qusi yu":
        n["id"] = "qusiyu"
    if n["domain"] == "D1" and not n["source"].startswith("孟菲斯设计/"):
        n["source"] = "孟菲斯设计/" + n["source"]

repo = ROOT.parent
def resolve(p):
    if (repo / p).exists():
        return p
    name = Path(p).name
    for sub in ("孟菲斯设计", "."):
        for f in (repo / sub).glob("*.md"):
            if f.name == name:
                return f.relative_to(repo).as_posix()
    # 去掉标点后比对
    import re as _re
    key = _re.sub(r"[^\w\u4e00-\u9fff]", "", name)
    for sub in ("孟菲斯设计", "."):
        for f in (repo / sub).glob("*.md"):
            if _re.sub(r"[^\w\u4e00-\u9fff]", "", f.name) == key:
                return f.relative_to(repo).as_posix()
    return p

for n in N:
    n["source"] = resolve(n["source"])

# 索特萨斯条目名有全角标点差异，统一取已解析成功的同文献路径
_paths = {n["id"]: n["source"] for n in N}
for n in N:
    if "索特萨斯20世纪50" in n["source"]:
        n["source"] = _paths["pub-sottsass"]

# ---------------- 关系（受控谓词） ----------------
# 字段: source, target, predicate, note
L = []
def link(s, t, p, note=""):
    L.append(dict(source=s, target=t, predicate=p, note=note))

# D1 关系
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

# D2 关系
link("norman", "emotional-design", "提出", "三层次理论")
link("pub-emotional", "emotional-design", "应用", "")
link("shenyanping", "pub-emotional", "作者", "")
link("emotional-design", "qinchong", "理论基础", "")
link("emotional-design", "smart-pet", "理论基础", "")
link("symbiosis", "qinchong", "设计理念", "")
link("pub-symbiosis", "symbiosis", "研究", "")
link("human-pet", "functional-pet", "设计视角", "")
link("companion-econ", "pet-economy", "驱动", "")
link("pet-economy", "smart-pet", "市场背景", "")
link("pet-economy", "micro-major", "产业需求", "")
link("iot", "smart-pet", "支撑技术", "")
link("ai-design", "smart-pet", "支撑技术", "")
link("tianyaohui", "pub-smart", "作者", "")
link("pub-smart", "smart-pet", "研究", "")
link("comfort", "qinchong", "设计原则", "")
link("sunyufang", "qinchong", "研究", "")
link("plant-dye", "qinchong", "工艺", "")
link("luroufeng", "pub-plantdye", "作者", "")
link("chinoiserie", "pub-chinoiserie", "研究对象", "")
link("ukiyoe-cat", "pub-ukiyoe", "研究对象", "")
link("qusi yu" if False else "qusiyu", "pub-ukiyoe", "作者", "")
link("guofeng", "qinchong", "元素来源", "")
link("renyiwen", "cause-marketing", "研究", "")
link("cause-marketing", "pet-economy", "营销方式", "")
link("husuifang", "micro-major", "研究", "")
link("pub-chinoiserie", "guofeng", "关联", "跨文化转译")
link("pub-ukiyoe", "qinchong", "审美资源", "")

# 跨领域桥接
link("color-clash", "chinoiserie", "形式参照", "跨文化色彩资源")
link("geometric", "ukiyoe-cat", "形式参照", "纹样资源")
link("app-brand", "cause-marketing", "方法借鉴", "品牌形象与公益营销")
link("postmodernism", "guofeng", "语境", "传统元素的当代再编码")

# ---------------- 写出 ----------------
data = dict(
    meta=dict(
        title="设计知识元图谱",
        subtitle="Knowledge Unit Atlas · 基于 Qingyuan330/design 文献知识库",
        built="2026-12-08",
        source_count=46,
        note="知识元与关系按《知识蒸馏系统搭建手册》语义契约人工抽取；状态为 source_backed / partially_verified / unverified，未做独立核实。",
        predicates=["创立", "发生于", "作者", "研究", "论证", "源流", "影响", "历史语境", "议题", "思想背景", "体现", "提出", "标志事件", "形式语言", "应用于", "后续影响", "分析框架", "代表作", "创作者", "关联", "理论基础", "设计理念", "设计视角", "驱动", "市场背景", "产业需求", "支撑技术", "设计原则", "工艺", "研究对象", "元素来源", "营销方式", "形式参照", "方法借鉴", "语境"]
    ),
    domains=domains, dimensions=dimensions, themes=themes, topics=topics,
    nodes=N, links=L
)

out = ROOT / "data" / "graph.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("nodes:", len(N), "links:", len(L), "bytes:", out.stat().st_size)
