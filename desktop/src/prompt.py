#!/usr/bin/env python3
"""为单个知识点生成「大模型出题提示词」。

设计目标：把知识点的完整档案（考核要求、核心概念、易错点、年级认知水平等）
组织成一份可直接复制到 DeepSeek / 元宝 / ChatGPT 的指令，让模型按指定格式
（JSON / TXT / Excel(TSV) / CSV）输出高质量选择题。

关键约束（对应用户反馈）：
  - 禁止把知识点名称当题干主语、禁止「属于哪个领域 / 学习目标是什么 /
    前置知识点是谁」这类档案题——考的是知识内容本身。
  - 干扰项优先用本知识点的易错点，且贴合年级认知水平。
  - 输出格式可选，便于直接入库或粘贴到表格。
仅依赖 Python 标准库。
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

STAGE_CN = {"kg": "幼儿园", "primary": "小学", "junior": "初中"}
SUBJECT_CN = {"chinese": "语文", "math": "数学", "english": "英语", "science": "科学",
              "geography": "地理", "history": "历史", "biology": "生物",
              "physics": "物理", "chemistry": "化学"}
GRADE_CN = {
    "k1": "小班", "k2": "中班", "k3": "大班",
    "g1": "一年级", "g2": "二年级", "g3": "三年级",
    "g4": "四年级", "g5": "五年级", "g6": "六年级",
    "g7": "七年级", "g8": "八年级", "g9": "九年级",
}
TERM_CN = {"s1": "上册", "s2": "下册", "full": "全一册"}
# 难度展示名与界面保持一致（JSON 字段仍用数字 1-4）
DIFFICULTY_CN = {1: "容易", 2: "中等", 3: "较难", 4: "难"}

# 大模型输出格式：json / txt / xlsx（Excel 可粘贴的制表符表格）/ csv
OUTPUT_FORMATS = ("json", "txt", "xlsx", "csv")
FORMAT_LABEL = {"json": "JSON", "txt": "TXT", "xlsx": "Excel", "csv": "CSV"}
FORMAT_CLOSING = {
    "json": "严格 JSON 数组",
    "txt": "纯文本分段格式",
    "xlsx": "含表头的制表符表格，可直接粘贴到 Excel",
    "csv": "含表头的 CSV 文本",
}

# 按学科给的 few-shot 示例：只展示「情境化题干 + 内容型选项 + 解析」的范式，
# 不照抄任何真实知识点，避免模型把示例内容当成答案来源。
EXAMPLES: Dict[str, str] = {
    "chinese": """示例（仅参考题型风格，不要照抄内容）：
知识点：小学语文「用音序查字法查字典」；学习目标：能按音序在字典中查到指定汉字；核心要点：先查大写字母再查音节；易错点：把声母当音序、声调标错。
输出示例：
[
  {
    "stem": "要查「帆」字，按音序查字法应先查下面的哪一项？",
    "options": ["大写字母 F", "声母 f", "部首「巾」", "笔画数 6"],
    "answer": "A",
    "explanation": "音序查字法先查音节首字母的大写形式，帆读 fān，音序是 F。声母 f 不是音序，部首属于部首查字法。",
    "difficulty": 2,
    "bloom": "应用",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "math": """示例（仅参考题型风格，不要照抄内容）：
知识点：小学数学「长方形周长的计算」；学习目标：能计算长方形的周长；核心要点：周长 = (长 + 宽) × 2；易错点：只算长加宽、忘乘 2。
输出示例：
[
  {
    "stem": "一个长方形花坛长 8 米、宽 5 米，绕它走一圈是多少米？",
    "options": ["26 米", "13 米", "40 米", "21 米"],
    "answer": "A",
    "explanation": "绕一圈即周长，(8+5)×2=26 米。13 米只是长加宽，忘了乘 2；40 米是误把长乘宽当作周长。",
    "difficulty": 2,
    "bloom": "应用",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "english": """示例（仅参考题型风格，不要照抄内容）：
知识点：小学英语「用 Hello / Hi 问候」；学习目标：能在见面情境中用 Hello 打招呼；核心要点：见面用 Hello/Hi，回答也用 Hello/Hi；易错点：把 Hello 当告别语、与 Thank you 混用。
输出示例：
[
  {
    "stem": "早上见到同学，下面哪一句是最合适的问候？",
    "options": ["Hello!", "Goodbye!", "Thank you!", "Sorry!"],
    "answer": "A",
    "explanation": "Hello 用于见面问候；Goodbye 用于告别，Thank you 表感谢，Sorry 表道歉，都不符合见面场景。",
    "difficulty": 1,
    "bloom": "应用",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "geography": """示例（仅参考题型风格，不要照抄内容）：
知识点：初中地理「地球的公转与四季变化」；学习目标：能说出地球公转的方向、周期，解释四季变化和昼夜长短变化；核心要点：地球绕太阳自西向东公转，周期约一年，地轴倾斜且空间指向不变；易错点：误认为四季由地球离太阳远近决定、把公转周期当成一个月。
输出示例：
[
  {
    "stem": "关于地球公转的叙述，正确的是？",
    "options": ["绕太阳自西向东，周期约一年", "绕地轴自西向东，周期约一天", "绕太阳自东向西，周期约一年", "绕地轴自东向西，周期约一天"],
    "answer": "A",
    "explanation": "地球绕太阳自西向东公转，周期约一年；绕地轴自西向东自转的周期约一天，方向与周期都不对应公转。",
    "difficulty": 2,
    "bloom": "理解",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "history": """示例（仅参考题型风格，不要照抄内容）：
知识点：初中历史「秦统一中国」；学习目标：能说出秦统一的时间、意义和巩固统一的措施；核心要点：公元前 221 年秦灭六国，建立我国历史上第一个统一多民族的封建国家，定都咸阳，统一文字为小篆；易错点：把统一文字写成隶书、把郡县制与分封制混淆。
输出示例：
[
  {
    "stem": "公元前 221 年秦灭六国后，为巩固统一采取的措施是？",
    "options": ["统一文字为小篆", "在全国推行分封制", "定都洛阳", "设置西域都护"],
    "answer": "A",
    "explanation": "秦统一后以小篆作为通用文字颁行全国；分封制是西周制度，秦朝推行郡县制，都城在咸阳，西域都护设于西汉。",
    "difficulty": 2,
    "bloom": "理解",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "biology": """示例（仅参考题型风格，不要照抄内容）：
知识点：初中生物「生物的特征」；学习目标：能举例说明生物的共同特征；核心要点：生物需要营养、能呼吸、能排出废物、能对外界刺激作出反应、能生长和繁殖、有遗传和变异的特性，除病毒外都由细胞构成；易错点：把珊瑚当成生物、认为病毒不是生物。
输出示例：
[
  {
    "stem": "下列各项中，属于生物共同特征的是？",
    "options": ["能生长和繁殖", "都能进行光合作用", "都由许多细胞构成", "都不会发生变异"],
    "answer": "A",
    "explanation": "生长和繁殖是一切生物的共同特征；动物不能进行光合作用，单细胞生物只有一个细胞，生物普遍存在变异。",
    "difficulty": 1,
    "bloom": "理解",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "physics": """示例（仅参考题型风格，不要照抄内容）：
知识点：初中物理「凸透镜成像的规律」；学习目标：能总结凸透镜成像规律并解释成像变化；核心要点：u>2f 时成倒立、缩小实像；f<u<2f 时成倒立、放大实像；u<f 时成正立、放大虚像；易错点：把 u<f 的虚像记成实像、认为实像总是放大。
输出示例：
[
  {
    "stem": "物体位于凸透镜前，物距满足 f<u<2f 时，所成的像是？",
    "options": ["倒立、放大的实像", "倒立、缩小的实像", "正立、放大的虚像", "正立、缩小的虚像"],
    "answer": "A",
    "explanation": "f<u<2f 时成倒立、放大的实像，v>2f；u>2f 时才是倒立、缩小的实像，u<f 时成正立、放大的虚像。",
    "difficulty": 2,
    "bloom": "理解",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
    "chemistry": """示例（仅参考题型风格，不要照抄内容）：
知识点：初中化学「质量守恒定律」；学习目标：理解质量守恒定律的内容和微观解释；核心要点：参加化学反应的各物质的质量总和等于反应后生成的各物质的质量总和；反应前后原子的种类、数目、质量不变；易错点：认为蜡烛燃烧后质量变小不遵守质量守恒定律。
输出示例：
[
  {
    "stem": "关于质量守恒定律，下列说法正确的是？",
    "options": ["化学反应前后原子的种类和数目都不变", "化学反应前后分子的种类和数目都不变", "10 g 冰融化成 10 g 水符合质量守恒定律", "蜡烛燃烧后质量变小，说明质量不守恒"],
    "answer": "A",
    "explanation": "化学变化中原子种类、数目、质量不变，所以质量守恒；分子种类一定改变，冰融化是物理变化，蜡烛燃烧生成气体逸散但总质量守恒。",
    "difficulty": 2,
    "bloom": "理解",
    "type": "single_choice",
    "topic_name": "示例知识点",
    "topic_id": "example-001"
  }
]""",
}
DEFAULT_EXAMPLE = EXAMPLES["chinese"]

# 非 JSON 格式的 few-shot：内容与上面的示例一致，仅换成目标排版
TXT_EXAMPLE = """示例（仅参考题型风格与解析写法，不要照抄内容）：
第 1 题
【题干】一个长方形花坛长 8 米、宽 5 米，绕它走一圈是多少米？
【选项】A. 26 米　B. 13 米　C. 40 米　D. 21 米
【答案】A
【解析】绕一圈即周长，(8+5)×2=26 米。13 米只是长加宽，忘了乘 2；40 米是误把长乘宽当作周长。
【难度】中等
【知识点】示例知识点（example-001）"""

CSV_EXAMPLE = """示例（仅参考题型风格与解析写法，不要照抄内容）：
topic_id,topic_name,stem,option_a,option_b,option_c,option_d,answer,explanation,difficulty,bloom,type
example-001,示例知识点,"一个长方形花坛长 8 米、宽 5 米，绕它走一圈是多少米？",26 米,13 米,40 米,21 米,A,"绕一圈即周长，(8+5)×2=26 米。13 米只是长加宽，忘了乘 2；40 米是误把长乘宽当作周长。",2,应用,single_choice"""

TSV_EXAMPLE = ("示例（仅参考题型风格与解析写法，不要照抄内容）：\n"
               "topic_id\ttopic_name\tstem\toption_a\toption_b\toption_c\toption_d\tanswer\texplanation\tdifficulty\tbloom\ttype\n"
               "example-001\t示例知识点\t一个长方形花坛长 8 米、宽 5 米，绕它走一圈是多少米？\t26 米\t13 米\t40 米\t21 米\tA\t"
               "绕一圈即周长，(8+5)×2=26 米。13 米只是长加宽，忘了乘 2；40 米是误把长乘宽当作周长。\t2\t应用\tsingle_choice")


def _grade_label(grade: str, term: str, stage: str) -> str:
    g = GRADE_CN.get(grade, grade)
    if stage == "kg":
        return g
    return g + TERM_CN.get(term, "")


def _buddy_age_note(stage: str, grade: str) -> str:
    """给模型一条年级认知水平提示，避免超纲。"""
    if stage == "kg":
        return ("这是幼儿园内容，题目必须是游戏化、生活化的情境题，"
                "不出算式、不考书写与抽象符号，语言简短具体，每题题干不超过 40 字。")
    if grade in ("g1", "g2"):
        return "这是小学低年级内容，题干要简短、情境具体，避免复杂长句和多步推理。"
    if grade in ("g7", "g8", "g9"):
        return "这是初中内容，题目应体现概念理解与简单应用，可含必要的符号表达。"
    return "题目难度与语言须符合该年级学生的认知水平，不出超纲内容。"


def _grade_redline(stage: str, grade: str) -> str:
    """硬约束文本：明确禁止超出该知识点所属年级的课标水平。"""
    if stage == "kg":
        return ("本题组属于幼儿园水平，**严禁超出当前年级水平**：不得出现任何加减乘除算式、"
                "数字计算、拼音书写、汉字抄写、抽象符号，也不得引入小学阶段才要求的知识与技能；"
                "只能用游戏化、生活化的口头情境。")
    if grade in ("g1", "g2"):
        return ("本题组属于小学低年级水平，**严禁超出当前年级水平**：不得出现多步混合运算、"
                "分数与小数运算、复杂长句与多步推理，不得引入三年级及以上才学习的概念、"
                "字词、句式或运算规则。")
    if grade in ("g3", "g4"):
        return ("本题组属于小学中年级水平，**严禁超出当前年级水平**：不得引入分数乘除、"
                "方程、几何证明、高年级文言文实词虚词等超出本年级课标的内容，"
                "运算不得超出现学运算种类。")
    if grade in ("g5", "g6"):
        return ("本题组属于小学高年级水平，**严禁超出当前年级水平**：不得引入初中的方程、"
                "函数、几何证明、理化概念，不得使用初中英语语法术语或超出小学范围的文言文知识。")
    if grade in ("g7", "g8", "g9"):
        return ("本题组属于初中水平，**严禁超出当前年级水平**：不得引入高中阶段才学习的"
                "函数导数、解析几何、立体几何证明、复杂语法与生活经验，也不得提前使用后续年级内容。")
    return "本题组**严禁超出当前选择年级的水平**，不得使用该年级课标范围之外的概念与技能。"


def allocate_difficulty(n: int, mix: Optional[Dict[int, int]]) -> Dict[int, int]:
    """按四级占比把 n 道题分配到难度 1-4（最大余数法，保证总数恰为 n）。

    mix 为 {难度: 百分比}；无有效占比时全部落到难度 2（兼容旧行为）。
    """
    ratios = {d: max(0, int((mix or {}).get(d, 0) or 0)) for d in (1, 2, 3, 4)}
    if sum(ratios.values()) <= 0 or n <= 0:
        return {1: 0, 2: n, 3: 0, 4: 0}
    raw = {d: n * ratios[d] / sum(ratios.values()) for d in ratios}
    alloc = {d: int(raw[d]) for d in ratios}
    order = sorted(ratios, key=lambda d: (-(raw[d] - alloc[d]), -ratios[d]))
    for d in order[:n - sum(alloc.values())]:
        alloc[d] += 1
    return alloc


def difficulty_spec(n: int, mix: Optional[Dict[int, int]],
                    default_level: int = 2) -> str:
    """把难度分配转成一句可直接写进提示词的说明。"""
    alloc = allocate_difficulty(n, mix)
    if mix and sum(max(0, int(v or 0)) for v in mix.values()) > 0:
        return "；".join(f"{DIFFICULTY_CN[d]}（对应 difficulty={d}）{alloc[d]} 题"
                        for d in (1, 2, 3, 4))
    level = int(default_level or 2)
    return f"{DIFFICULTY_CN.get(level, '中等')}（对应 difficulty={level}）"


def _format_block(fmt: str, kp: Dict[str, Any]) -> str:
    """按目标输出格式给出「输出格式」段落的指令。"""
    if fmt == "txt":
        return """## 输出格式（严格遵守）
用纯文本输出：不要 JSON、不要 Markdown 表格、不要代码块标记。每道题按下面的分段格式输出，题与题之间空一行：
第 1 题
【题干】……
【选项】A. ……　B. ……　C. ……　D. ……
【答案】A
【解析】……
【难度】容易 / 中等 / 较难 / 难
【知识点】知识点名称（topic_id）

题号从 1 开始连续编号；每题必须有【知识点】一行，写明该题来源知识点的名称和 topic_id。"""
    if fmt == "csv":
        return """## 输出格式（严格遵守）
只输出 CSV 文本：第一行是表头，从第二行起每行一道题，字段之间用英文逗号分隔。字段内容含逗号、双引号或换行时，用英文双引号包裹整个字段，字段内的双引号写成两个双引号。不要在 CSV 前后添加标题、解释或代码块标记。
表头固定为（顺序不要改）：
topic_id,topic_name,stem,option_a,option_b,option_c,option_d,answer,explanation,difficulty,bloom,type
其中 answer 只填 A/B/C/D，difficulty 填 1/2/3/4，type 固定填 single_choice。"""
    if fmt == "xlsx":
        return """## 输出格式（严格遵守）
大模型无法直接生成二进制 .xlsx 文件，因此请输出「制表符表格（TSV）」：第一行是表头，从第二行起每行一道题，字段之间用 Tab 制表符分隔；不要用引号包裹字段，不要用 Markdown 表格，不要代码块标记。用户会把整段内容复制到 Excel，再另存为 .xlsx。
表头固定为（顺序不要改，字段之间是 Tab）：
topic_id	topic_name	stem	option_a	option_b	option_c	option_d	answer	explanation	difficulty	bloom	type
其中 answer 只填 A/B/C/D，difficulty 填 1/2/3/4，type 固定填 single_choice。"""
    return f"""## 输出格式（严格遵守）
只输出一个 JSON 数组，不要任何 Markdown 代码块标记、不要解释文字、不要前后缀。每个元素格式如下（difficulty 按该题实际难度填 1/2/3/4，不要照抄示例里的值）：
[
  {{
    "topic_id": "{kp.get('id', '')}",
    "topic_name": "{kp.get('name', '')}",
    "stem": "题干文字",
    "options": ["A 选项内容", "B 选项内容", "C 选项内容", "D 选项内容"],
    "answer": "A",
    "explanation": "解析文字",
    "difficulty": {int(kp.get('difficulty', 2) or 2)},
    "bloom": "{kp.get('bloom', '理解')}",
    "type": "single_choice"
  }}
]
每道题都必须原样带上 topic_id 和 topic_name 两个字段，标明该题来源于上面「知识点档案」中的这个知识点，便于入库后溯源。"""


def _difficulty_rule(fmt: str) -> str:
    """不同输出格式下「难度」该怎么写。"""
    if fmt == "txt":
        return "每题的【难度】行必须写该题实际难度（容易 / 中等 / 较难 / 难），不得与分配不符。"
    if fmt in ("csv", "xlsx"):
        return ("每题的 difficulty 列必须填该题实际难度对应的数字（1=容易、2=中等、3=较难、4=难），"
                "不得随意填写或与要求不符。")
    return ("每题的 difficulty 字段必须填写该题实际难度对应的数字（1=容易、2=中等、3=较难、4=难），"
            "不得随意填写或与题目要求不符。")


def _example_for(fmt: str, subject: str) -> str:
    """按输出格式挑选 few-shot 示例。"""
    if fmt == "txt":
        return TXT_EXAMPLE
    if fmt == "csv":
        return CSV_EXAMPLE
    if fmt == "xlsx":
        return TSV_EXAMPLE
    return EXAMPLES.get(subject, DEFAULT_EXAMPLE)


def build_lean_prompt(kp: Dict[str, Any], vol: Dict[str, Any], n: int = 20,
                      difficulty_mix: Optional[Dict[int, int]] = None) -> str:
    """精简版出题提示词（批量生成用）。

    与 build_prompt 的区别：只保留考核必需的档案字段，输出只要 5 个字段，
    解析限 30~60 字，不附 few-shot 示例。每题输出 token 约为完整版的一半，
    批次越大越明显——批量跑几万题时优先用这一版。
    界面上的「生成提示词」仍用完整版，方便用户粘到别处精修。
    """
    stage = vol.get("stage", "")
    grade = vol.get("grade", "")
    term = vol.get("term", "")
    grade_label = _grade_label(grade, term, stage)
    subject_cn = SUBJECT_CN.get(vol.get("subject", ""), vol.get("subject", ""))
    mistakes = kp.get("common_mistakes") or []
    mistakes_text = "；".join(str(m) for m in mistakes) or "（未标注，按常见错误设计干扰项）"
    band = DIFFICULTY_CN.get(int(kp.get("difficulty", 2) or 2), "理解应用")
    spec = difficulty_spec(n, difficulty_mix, int(kp.get("difficulty", 2) or 2))

    return f"""你是资深中小学命题专家。针对下面这一个知识点，命制 **{n} 道单项选择题**。

## 知识点
- 名称：{kp.get('name', '')}
- 学段年级：{STAGE_CN.get(stage, stage)} · {grade_label} · {subject_cn}
- 学习目标：{kp.get('objective', '')}
- 核心概念：{kp.get('concept', '')}
- 易错点：{mistakes_text}
- 难度基准：{kp.get('difficulty', 2)}（{band}）
- 难度分布（严格执行）：{spec}

## 命题要求
1. 考内容不考档案：创设情境让学生运用知识作答；禁止问「属于哪个领域」「学习目标是什么」「前置知识是谁」。
2. 正确答案唯一，能由学习目标与核心概念明确推出。
3. 至少 1 个干扰项取自上面的易错点，其余为同学科同主题的常见错误认识；禁止明显荒谬的选项。
4. 不得超出{grade_label}水平：{_grade_redline(stage, grade)}
5. {n} 道题的情境和问法各不相同，不要只替换数字或个别词语。
6. 解析只写 30~60 字，点明关键依据即可，不要逐项分析。
7. 每题 4 个选项，正确项位置尽量分散。

## 输出
只输出 JSON 数组，不要 Markdown 代码块、不要解释文字。每个元素只要这 5 个字段：
[{{"stem":"题干","options":["A项","B项","C项","D项"],"answer":"A","explanation":"30~60字解析","difficulty":2}}]
difficulty 按该题实际难度填 1/2/3/4；不要输出 topic_id、topic_name、bloom、type。"""


def build_prompt(kp: Dict[str, Any], vol: Dict[str, Any], n: int = 5,
                 title_by_id: Optional[Dict[str, str]] = None,
                 difficulty_mix: Optional[Dict[int, int]] = None,
                 output_format: str = "json") -> str:
    """为单个知识点生成完整的大模型出题提示词。

    kp: 知识点 dict（volumes/*.json 里的原始字段）
    vol: 册元数据 dict
    n: 期望生成的题目数
    title_by_id: 可选，前置知识点 ID → 名称 的映射
    """
    stage = vol.get("stage", "")
    grade = vol.get("grade", "")
    subject = vol.get("subject", "")
    term = vol.get("term", "")
    grade_label = _grade_label(grade, term, stage)

    # 前置知识点：能查到名字就用名字，查不到保留 ID
    pre_ids = kp.get("prerequisites") or []
    title_by_id = title_by_id or {}
    pre_text = "、".join(title_by_id.get(pid, pid) for pid in pre_ids) or "无"

    mistakes = kp.get("common_mistakes") or []
    mistakes_text = "；".join(str(m) for m in mistakes) or "（该知识点未标注易错点，请依据核心概念设计合理干扰项）"
    types_text = "、".join(kp.get("suggested_types") or []) or "未指定"
    band = DIFFICULTY_CN.get(int(kp.get("difficulty", 2) or 2), "理解应用")

    profile = f"""| 字段 | 内容 |
|---|---|
| 学段 / 年级 | {STAGE_CN.get(stage, stage)} · {grade_label} |
| 科目 | {SUBJECT_CN.get(subject, subject)} |
| 课标领域 | {kp.get('domain', '')} |
| 主题 | {kp.get('theme', '')} |
| 单元 | {kp.get('unit', '')} |
| 知识点名称 | {kp.get('name', '')} |
| **学习目标（考核要求）** | {kp.get('objective', '')} |
| 难度 | {kp.get('difficulty', 2)}（{band}） |
| 认知层级 | {kp.get('bloom', '理解')} |
| 核心概念 / 讲解 | {kp.get('concept', '')} |
| **易错点** | {mistakes_text} |
| 前置知识 | {pre_text} |
| 建议题型 | {types_text} |
| 权威来源 | {kp.get('source', '')} |"""

    output_format = output_format if output_format in OUTPUT_FORMATS else "json"
    spec = difficulty_spec(n, difficulty_mix, int(kp.get("difficulty", 2) or 2))

    return f"""你是一位资深的中小学命题专家，熟悉中国教育部课程标准和《3-6岁儿童学习与发展指南》，擅长根据知识点命制高质量的选择题。

## 任务
根据下面的知识点，命制 **{n} 道单项选择题**。
难度分布（必须严格执行）：{spec}。

## 知识点档案
{profile}

## 命题规则（必须逐条遵守）
1. **考内容，不考档案**：题目必须考查学生对「学习目标」所描述的知识、技能或能力的掌握。严禁把知识点名称当作题干主语来问，禁止出现下列题型：
   - ✗「知识点『X』属于哪个领域？」
   - ✗「以下哪项是『X』的学习目标？」
   - ✗「学习『X』之前应先掌握哪个知识点？」
   - ✗「『X』对应哪个主题 / 课标要求？」
   要创设真实的学习或生活情境，让学生运用知识作答，而不是复述概念定义。
2. **正确项唯一且明确**：正确答案必须能从「核心概念 / 学习目标」中明确推出，不得模棱两可；同一题只有一个正确答案。
3. **干扰项有迷惑性且同质**：至少 1 个干扰项直接取自或改编自本知识点的「易错点」；其余干扰项应是同学科、同主题下学生常见的错误认识，长度和表述风格与正确项相当。禁止出现明显荒谬、跨科串味或与题干无关的干扰项。
4. **年级红线（硬性约束）**：本知识点属于{grade_label}（{STAGE_CN.get(stage, stage)}）水平。**题目禁止超出当前选择年级的水平**。{_grade_redline(stage, grade)}
   同时注意：{_buddy_age_note(stage, grade)}
5. **难度分布**：严格按上面「难度分布」指定的各难度题数出题；{_difficulty_rule(output_format)}
6. **避免机械重复**：{n} 道题的题干要有不同的情境和问法，不要只是替换个别词语的同一道题。
7. **解析到位**：每题解析要说明正确项为什么对、干扰项为什么错，能帮助学生理解。
8. **选项规范**：每题 4 个选项（A/B/C/D），正确答案的位置尽量分散，不要集中在某一项。

{_format_block(output_format, kp)}

{_example_for(output_format, subject)}

## 现在开始
请针对上面的知识点，输出 {n} 道符合全部规则的题目（{FORMAT_CLOSING[output_format]}）。"""


def build_batch_prompt(points: List[Dict[str, Any]], n_per: int = 3,
                       title_by_id: Optional[Dict[str, str]] = None,
                       difficulty_mix: Optional[Dict[int, int]] = None,
                       output_format: str = "json") -> str:
    """为多个知识点生成一条批量提示词（每点 n_per 题）。"""
    title_by_id = title_by_id or {}
    output_format = output_format if output_format in OUTPUT_FORMATS else "json"
    chunks = []
    for i, item in enumerate(points, 1):
        kp, vol = item["kp"], item["vol"]
        stage, grade = vol.get("stage", ""), vol.get("grade", "")
        grade_label = _grade_label(grade, vol.get("term", ""), stage)
        chunks.append(
            f"### 第 {i} 题组 · {kp.get('name', '')}（{STAGE_CN.get(stage, '')}"
            f"{grade_label}{SUBJECT_CN.get(vol.get('subject',''), '')}）\n"
            f"- 知识点 ID：{kp.get('id', '')}\n"
            f"- 学习目标：{kp.get('objective', '')}\n"
            f"- 核心概念：{kp.get('concept', '')}\n"
            f"- 易错点：{'；'.join(str(m) for m in (kp.get('common_mistakes') or [])) or '无'}\n"
            f"- 难度：{kp.get('difficulty', 2)} · {kp.get('bloom', '理解')}\n"
            f"- 年级红线：{_grade_redline(stage, grade)}"
        )
    spec = difficulty_spec(n_per, difficulty_mix)
    return f"""你是一位资深的中小学命题专家。请为下面 {len(points)} 个知识点各命制 {n_per} 道单项选择题（共 {len(points) * n_per} 道）。
每组难度分布（必须严格执行）：{spec}。

## 命题规则（必须逐条遵守）
1. **考内容，不考档案**：围绕每个知识点的「学习目标」创设情境题，严禁把知识点名称当题干来问，禁止「属于哪个领域 / 学习目标是什么 / 前置知识点是谁」这类档案题。
2. 正确项唯一明确，能从核心概念推出；至少 1 个干扰项取自该知识点的易错点，其余为同学科同主题的典型错误认识；禁止明显荒谬或跨科串味的选项。
3. **年级红线（硬性约束）**：题目禁止超出当前选择年级的水平。每组题目必须严格遵守该组知识点标注的「年级红线」，不得使用该年级课标范围之外的概念、运算、词汇与推理难度。
4. 每组难度分布按上面的指定执行；{_difficulty_rule(output_format)}题干情境化、不机械重复。
5. 每组题目之间用 topic_name 字段标明所属知识点，不要混淆。

## 知识点清单
{chr(10).join(chunks)}

{_format_block(output_format, {"id": "知识点ID", "name": "知识点名称", "difficulty": 2, "bloom": "理解"})}

## 示例（参考风格）
{_example_for(output_format, (points[0]["vol"].get("subject", "") if points else ""))}

## 现在开始
请输出 {len(points) * n_per} 道符合全部规则的题目（{FORMAT_CLOSING[output_format]}）。"""
