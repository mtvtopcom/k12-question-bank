#!/usr/bin/env python3
"""知识点地图「交叉验证」：把每条知识点与权威课标基准逐条比对。

这是 build_volumes.py / validate.py 之外的第三道关：前两者校验结构
（字段齐全、ID 唯一、引用存在、领域合法），本脚本校验**内容与课标的一致性**，
规则来自对教育部官方课标原文与 2024 审定新教材目录的核对（见 RULES 注释中的来源）。

校验维度：
  1. 数学 domain/theme 与学段匹配（2022课标表2：四个领域各学段主题不同）
  2. 2022课标调整点：百分数∈统计与概率、负数∈综合与实践、负数量词
  3. 幼儿园去小学化：不得正面要求拼音书写/汉字书写/竖式/应用题训练
  4. 英语 domain∈六要素、theme∈要素/主题范畴/技能子项
  5. 教材来源合规：低年级英语用"新起点"（一起点）而非"PEP"（三起点）
  6. 认知层级与难度一致性（记忆1-2/理解1-3/应用2-3/分析评价创造3-4）
  7. 非英语学科的孤立英文单词（排除学科符号与拼音）
  8. 初中地理/历史/生物/物理/化学（2022课标 + 2024审定新教材，本报告新增）：
     - theme 必须属于该 domain 的课标主题（themes_by_domain 逐 domain 校验）
     - 开课年级合规：地理、生物 7-8 年级；物理 8-9 年级；化学 9 年级；历史 7-9 年级
     - 教材单元覆盖：每册必须覆盖其全部章节/课（逐册核对 2024 新教材目录）
     - 课标核心主题/必做实验/关键公式与史实锚点覆盖（全量检索）
     - 事实红线：concept 中不得出现已核实的错误表述（防回退）
     - 必做实验全覆盖：物理测量/探究类、化学 8 个学生必做实验

用法：
    python3 knowledge-map/tools/cross_validate.py           # 输出报告
    python3 knowledge-map/tools/cross_validate.py --json    # 机器可读
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
KM_ROOT = os.path.dirname(HERE)
VOL_DIR = os.path.join(KM_ROOT, "volumes")
STANDARDS = os.path.join(KM_ROOT, "taxonomy", "standards.json")

# ── 规则基准（来自 2022 版课标 / 《3-6岁指南》原文核对）─────────────
DIFFICULTY_BAND = {
    "记忆": (1, 2), "理解": (1, 3), "应用": (2, 3),
    "分析": (3, 4), "评价": (3, 4), "创造": (3, 4),
}
# 课标明确调整：这些词在小学数与代数领域出现即为旧课标残留
MATH_DOMAIN_RULES = [
    ("百分数", "统计与概率", "2022课标将百分数移入统计与概率（作为统计量）"),
    ("负数", "综合与实践", "2022课标将负数移入综合与实践（主题活动）"),
]
# 小学不得出现的初中概念词（concept 中若正面出现即为超纲）
PRIMARY_ADVANCED = [
    "绝对值", "一元二次方程", "二次函数", "全等三角形", "相似三角形",
    "勾股定理", "因式分解", "分式方程", "二次根式", "三角函数", "判别式",
]
# 去小学化敏感词（正面出现即违规；否定语境另判）
KG_BAN_WORDS = ["书写汉字", "写汉字", "抄写", "拼音书写", "默写", "列竖式",
                "竖式计算", "100以内加减", "应用题训练", "机械背诵"]
# 否定语境标记：出现这些词说明是"教学禁区"的正确表述
KG_NEG_MARKERS = ["不要求", "不进行", "避免", "禁止", "而非", "不是"]
# 英语低年级错误来源：PEP 为三年级起点，一二年级应为新起点
EN_G12_BAD_SOURCE = re.compile(r"PEP[一二]")

# ══ 初中五科交叉验证基准（2022 课标 + 人教版/统编版 2024 审定新教材）══
NEW_SUBJECTS = ("geography", "history", "biology", "physics", "chemistry")

# 开课年级（2022 课程方案：地理、生物 7-8 年级；物理 8-9 年级；化学 9 年级；历史 7-9 年级）
SUBJECT_GRADE_SCOPE = {
    "geography": {"g7", "g8"},
    "biology": {"g7", "g8"},
    "physics": {"g8", "g9"},
    "chemistry": {"g9"},
    "history": {"g7", "g8", "g9"},
}

# 2024 审定新教材逐册目录覆盖（每条为必须出现在某条知识点 unit/source 中的关键词）
EXPECTED_UNITS = {
    "junior-g7-s1-geography": ["第一章 地球", "第二章 地图", "第三章 陆地和海洋", "第四章 天气与气候", "第五章 居民与文化", "第六章 发展与合作"],
    "junior-g7-s2-geography": ["第七章", "第八章", "第九章", "第十章", "第十一章"],
    "junior-g8-s1-geography": ["第一章 从世界看中国", "第二章 中国的自然环境", "第三章 中国的自然资源", "第四章 中国的经济发展", "第五章 建设美丽中国"],
    "junior-g8-s2-geography": ["第六章 中国的地理差异", "第七章 北方地区", "第八章 南方地区", "第九章 西北地区", "第十章 青藏地区", "第十一章 奋进中的中国"],
    "junior-g7-s1-biology": ["认识生物", "认识细胞", "从细胞到生物体", "藻类与植物的类群", "动物的类群", "微生物", "生物分类的方法"],
    "junior-g7-s2-biology": ["被子植物的一生", "植物体内的物质与能量变化", "人的生殖和发育", "人体的营养", "人体的呼吸", "人体内物质的运输", "人体内废物的排出"],
    "junior-g8-s1-biology": ["人体生命活动的调节", "健康地生活", "生态系统", "生态安全"],
    "junior-g8-s2-biology": ["生物的生殖", "生物的遗传与变异", "生物的进化", "生物多样性及其保护"],
    "junior-g8-s1-physics": ["第一章", "第二章", "第三章", "第四章", "第五章", "第六章"],
    "junior-g8-s2-physics": ["第七章", "第八章", "第九章", "第十章", "第十一章", "第十二章"],
    "junior-g9-full-physics": ["第十三章", "第十四章", "第十五章", "第十六章", "第十七章", "第十八章", "第十九章", "第二十章", "第二十一章", "第二十二章"],
    "junior-g9-s1-chemistry": ["绪论", "第一单元", "第二单元", "第三单元", "第四单元", "第五单元", "第六单元", "第七单元"],
    "junior-g9-s2-chemistry": ["第八单元", "第九单元", "第十单元", "第十一单元"],
}
# 历史六册逐课覆盖：每个 volume 对应课数（第1课…第N课 必须在 source 中出现）
HISTORY_LESSONS = {
    "junior-g7-s1-history": 21, "junior-g7-s2-history": 22,
    "junior-g8-s1-history": 22, "junior-g8-s2-history": 24,
    "junior-g9-s1-history": 22, "junior-g9-s2-history": 22,
}

# 课标核心主题 / 关键事实锚点（任一锚点命中即算覆盖）
REQUIRED_ANCHORS = {
    "geography": [
        "秦岭—淮河", "黑河—腾冲", "南水北调", "西气东输", "三江源", "34个省级行政区",
        "板块", "季风", "等高线", "马六甲海峡", "台湾", "香港", "澳门", "极地",
    ],
    "history": [
        "十一届三中全会", "家庭联产承包责任制", "社会主义市场经济体制", "一国两制",
        "一带一路", "人类命运共同体", "遵义会议", "五四运动", "抗日战争",
        "工业革命", "十月革命", "《汉谟拉比法典》", "种姓制度", "文艺复兴",
        "新航路", "明治维新", "三大改造", "脱贫攻坚",
    ],
    "biology": [
        "细胞壁", "叶绿体", "线粒体", "光合作用", "呼吸作用", "反射弧", "抗体",
        "DNA", "自然选择", "生态系统", "食物链", "基因", "染色体", "显微镜",
    ],
    "physics": [
        "v=s/t", "G=mg", "p=F/S", "p=ρgh", "F浮=G排=ρ液gV排", "W=Fs", "P=W/t",
        "F1L1=F2L2", "W有/W总", "I=U/R", "P=UI", "Q=I²Rt", "Q=cmΔt", "Q放=mq",
        "c=λf", "3.0×10^8", "9.8 N/kg",
    ],
    "chemistry": [
        "2KMnO4", "2H2O2", "CaCO3+2HCl", "CO2+Ca(OH)2", "Fe+CuSO4", "3CO+Fe2O3",
        "C+2CuO", "H+ + OH-", "NaHCO3", "Fe+2HCl", "CH4+2O2", "CH4",
        "质量守恒定律", "催化剂", "复分解反应", "溶解度", "溶质质量分数",
    ],
}

# 学生必做实验 / 必做探究覆盖（关键词任一命中）
REQUIRED_EXPERIMENTS = {
    "physics": [
        "刻度尺", "停表", "天平", "温度计", "凸透镜成像", "杠杆", "滑轮",
        "电流表", "电压表", "滑动变阻器", "伏安法", "弹簧测力计",
        "阿基米德原理", "牛顿第一定律", "二力平衡",
    ],
    "chemistry": [
        "粗盐中难溶性杂质", "氧气的实验室制取", "二氧化碳的实验室制取",
        "常见金属的物理性质", "常见的酸", "溶质质量分数的氯化钠溶液",
        "水的组成", "燃烧的三个条件",
    ],
}

# 事实红线：concept 字段不得出现的错误表述（正则），命中即错误
FACT_BLACKLIST = {
    "geography": [
        (r"地球自东向西自转", "地球自西向东自转"),
        (r"本初子午线是180°经线", "本初子午线是0°经线"),
        (r"秦岭—淮河线大致与400毫米年等降水量线一致", "秦岭—淮河线与800毫米年等降水量线一致"),
        (r"(我国|中国)地势东高西低", "我国地势西高东低"),
        (r"亚洲的地势东高西低", "亚洲地势中部高、四周低"),
    ],
    "history": [
        (r"十月革命推翻(了)?沙皇专制", "推翻沙皇专制的是二月革命"),
        (r"五四运动是中国旧民主主义革命的开端", "五四运动是新民主主义革命的开端"),
        (r"中国共产党成立(标志|标志着)新民主主义革命的开始", "新民主主义革命开端是五四运动"),
        (r"一国两制.*(最早|首先)(是)?为解决香港问题", "一国两制最早是为解决台湾问题提出"),
    ],
    "biology": [
        (r"病毒有细胞结构", "病毒没有细胞结构"),
        (r"成熟的红细胞有细胞核", "哺乳动物成熟红细胞无细胞核"),
        (r"光合作用的场所是线粒体", "光合作用场所是叶绿体"),
        (r"呼吸作用的场所是叶绿体", "呼吸作用主要场所是线粒体"),
        (r"接种疫苗属于非特异性免疫", "接种疫苗属于特异性免疫"),
    ],
    "physics": [
        (r"光在真空中的传播速度约为340", "光速约3.0×10^8 m/s"),
        (r"凸透镜对光(有|起)发散作用", "凸透镜对光有会聚作用"),
        (r"近视眼(应|需)?(配戴|佩戴)凸透镜", "近视眼配戴凹透镜"),
        (r"1\s*kW·h\s*=\s*3\.6×10\^?3\s*J", "1 kW·h=3.6×10^6 J"),
        (r"标准大气压(约|约为|等于)1(\.0)?×10\^?3\s*Pa", "标准大气压约1.013×10^5 Pa"),
        (r"密度与质量成正比", "密度是物质特性，与质量体积无关"),
    ],
    "chemistry": [
        (r"水由氢气和氧气组成", "水由氢元素和氧元素组成"),
        (r"空气中氮气约占21%", "氮气约占78%"),
        (r"空气中氧气约占78%", "氧气约占21%"),
        (r"催化剂能(增加|增多)生成物的质量", "催化剂只改变反应速率"),
        (r"铁与稀盐酸反应生成FeCl3", "铁与稀盐酸反应生成FeCl2"),
    ],
}

# 课标调调整核查：确认 2024 新教材新增主题在册（防使用旧目录）
NEW_TEXTBOOK_SIGNALS = {
    "junior-g8-s2-history": ["社会主义制度建立", "脱贫攻坚", "新发展格局"],   # 2024 新版八下 7 单元 24 课
    "junior-g9-s1-history": ["中古时期的非洲", "第一国际", "从原始社会到奴隶社会"],  # 2024 新版九上
    "junior-g9-s2-history": ["亚非拉国家的成长", "社会主义的曲折发展", "时事溯源"],
    "junior-g8-s1-geography": ["建设美丽中国", "海洋资源", "束水攻沙"],
    "junior-g8-s2-geography": ["奋进中的中国", "三江源", "二十四节气"],
    "junior-g7-s1-biology": ["从细胞到生物体", "微生物的分布", "生物分类的方法"],
}


def load_all():
    rows = []
    for f in sorted(glob.glob(os.path.join(VOL_DIR, "*", "*", "*.json"))):
        doc = json.load(open(f, encoding="utf-8"))
        for kp in doc["knowledge_points"]:
            kp2 = dict(kp)
            kp2.update(stage=doc["stage"], subject=doc["subject"],
                       school_stage=doc["school_stage"], volume_id=doc["volume_id"],
                       grade=doc["grade"])
            rows.append(kp2)
    return rows


def get_valid_themes(std, school_stage, subject):
    if school_stage == "S0":
        return set()
    dom = std["domains"].get(subject, {})
    if "themes_by_domain" in dom:
        return {t for ts in dom["themes_by_domain"].values() for t in ts}
    if subject == "math":
        t = std["domains"]["math"]["themes_by_stage"]
        return {x for d in t.values() for x in d.get(school_stage, [])}
    if subject == "chinese":
        return set()
    if subject == "english":
        en = std["domains"]["english"]
        return (set(en["items"]) | set(en["themes"]) |
                set(en["language_knowledge"]) | set(en["language_skills"]) |
                {"综合技能"})
    return set()


def check(rows, std):
    issues = []  # (级别, 维度, 知识点ID, 说明)

    def add(level, dim, kp, msg):
        issues.append((level, dim, kp.get("id", "?"), msg))

    themes_by = {}
    for kp in rows:
        key = (kp["school_stage"], kp["subject"])
        themes_by.setdefault(key, get_valid_themes(std, *key))

    for kp in rows:
        sid, subj, ss = kp["id"], kp["subject"], kp["school_stage"]
        name, obj, concept = kp.get("name", ""), kp.get("objective", ""), kp.get("concept", "")
        text = name + obj + concept

        # 1. theme 学段匹配
        allowed = themes_by[(ss, subj)]
        if allowed and kp.get("theme") and kp["theme"] not in allowed:
            add("错误", "theme-学段", kp,
                f"theme={kp['theme']!r} 不属于 {ss} 合法主题")

        # 1b. 新五科：theme 必须属于该 domain（2022 课标主题归属）
        tbd = std["domains"].get(subj, {}).get("themes_by_domain")
        if tbd and kp["domain"] in tbd and kp["theme"] not in tbd[kp["domain"]]:
            add("错误", "theme-归属", kp,
                f"theme={kp['theme']!r} 不属于领域「{kp['domain']}」合法主题")

        # 1c. 新五科：开课年级合规
        if subj in SUBJECT_GRADE_SCOPE and kp["grade"] not in SUBJECT_GRADE_SCOPE[subj]:
            add("错误", "开课年级", kp,
                f"{subj} 不应在 {kp['grade']} 开课（合规格 {sorted(SUBJECT_GRADE_SCOPE[subj])}）")

        # 2. 数学课标调整点
        if subj == "math" and kp["stage"] == "primary":
            for kw, right_domain, why in MATH_DOMAIN_RULES:
                if kw in name and kp["domain"] != right_domain:
                    add("错误", "课标调整点", kp,
                        f"「{kw}」domain={kp['domain']}，应为{right_domain}（{why}）")
            for term in PRIMARY_ADVANCED:
                pos = text.find(term)
                if pos >= 0 and not re.search(r"(不|未|避免|不是|非).{0,4}" + re.escape(term), text):
                    add("警告", "小学超纲", kp, f"小学知识点含初中概念「{term}」")

        # 3. 幼儿园去小学化
        if kp["stage"] == "kg":
            for w in KG_BAN_WORDS:
                if w in text:
                    ctx = text[max(0, text.find(w) - 12): text.find(w) + 12]
                    if not any(m in ctx for m in KG_NEG_MARKERS):
                        add("错误", "去小学化", kp, f"疑似正面要求小学化内容「{w}」：{ctx}")

        # 4. 英语来源合规
        vid = kp.get("volume_id", "")
        if subj == "english" and ("-g1-" in vid or "-g2-" in vid):
            if EN_G12_BAD_SOURCE.search(kp.get("source", "")):
                add("错误", "教材版本", kp, "一二年级英语来源用 PEP（三起点），应为新起点（一起点）")

        # 5. 难度—认知层级
        band = DIFFICULTY_BAND.get(kp.get("bloom"))
        if band and not band[0] <= kp.get("difficulty", 0) <= band[1]:
            add("错误", "难度-认知", kp,
                f"difficulty={kp['difficulty']} 与 bloom={kp['bloom']} 不符（应{band[0]}-{band[1]}）")

        # 6. 非英语学科的孤立英文单词（排除学科符号与拼音）
        if subj != "english":
            allow = {"sin", "cos", "tan", "cm", "kg", "km", "min"}
            pinyin = {"yue", "zhi", "chi", "shi", "yuan", "yin", "yun",
                      "ang", "eng", "ing", "ong", "ying"}
            for field in (name, obj, concept):
                for w in re.findall(r"(?<![A-Za-z])[a-z]{3,}(?![A-Za-z])", field):
                    if w not in allow and w not in pinyin:
                        add("警告", "中英夹杂", kp, f"{field[:20]}…含孤立英文词「{w}」")

        # 7. 新五科：事实红线（仅查 concept，避免误伤 common_mistakes）
        if subj in FACT_BLACKLIST:
            for pat, why in FACT_BLACKLIST[subj]:
                if re.search(pat, concept):
                    add("错误", "事实红线", kp, f"concept 命中错误表述 /{pat}/（正确：{why}）")

    # ══ 册级 / 学科级覆盖检查 ══
    by_subject = defaultdict(list)
    for kp in rows:
        by_subject[kp["subject"]].append(kp)

    for subj in NEW_SUBJECTS:
        kps = by_subject.get(subj, [])
        if not kps:
            continue
        blob = "\n".join(k["name"] + " " + k["objective"] + " " + k["concept"] for k in kps)
        ref = {"id": f"{subj}-[all]", "subject": subj, "grade": "-"}
        # 8a. 课标领域全覆盖
        for dom in std["domains"][subj]["items"]:
            if not any(k["domain"] == dom for k in kps):
                add("错误", "领域覆盖", ref, f"课标领域「{dom}」未被任何知识点覆盖")
        # 8b. 课标主题全覆盖
        for dom, themes in std["domains"][subj]["themes_by_domain"].items():
            for th in themes:
                if not any(k["theme"] == th for k in kps):
                    add("警告", "主题覆盖", ref, f"领域「{dom}」下的课标主题「{th}」未被覆盖")
        # 8c. 关键公式/史实锚点
        for anchor in REQUIRED_ANCHORS.get(subj, []):
            if anchor not in blob:
                add("错误", "关键锚点", ref, f"缺少课标关键事实/公式锚点「{anchor}」")
        # 8d. 必做实验
        for exp in REQUIRED_EXPERIMENTS.get(subj, []):
            if exp not in blob:
                add("错误", "必做实验", ref, f"缺少学生必做实验/必做探究「{exp}」")

    # 8e. 逐册教材章节/课覆盖
    by_vol = defaultdict(list)
    for kp in rows:
        by_vol[kp["volume_id"]].append(kp)
    for vid, kws in EXPECTED_UNITS.items():
        kps = by_vol.get(vid, [])
        if not kps:
            add("错误", "教材覆盖", {"id": vid}, "册次缺失")
            continue
        hay = "\n".join(k["unit"] + " " + k["source"] for k in kps)
        for kw in kws:
            if kw not in hay:
                add("错误", "教材覆盖", {"id": vid}, f"未覆盖教材章节「{kw}」")
    for vid, n in HISTORY_LESSONS.items():
        kps = by_vol.get(vid, [])
        if not kps:
            add("错误", "教材覆盖", {"id": vid}, "册次缺失")
            continue
        src = "\n".join(k["source"] for k in kps)
        for i in range(1, n + 1):
            if f"第{i}课" not in src:
                add("错误", "教材覆盖", {"id": vid}, f"未覆盖教材「第{i}课」")
    for vid, signals in NEW_TEXTBOOK_SIGNALS.items():
        kps = by_vol.get(vid, [])
        blob = "\n".join(k["name"] + k["concept"] + k["unit"] for k in kps)
        for s in signals:
            if s not in blob:
                add("错误", "新教材特征", {"id": vid}, f"缺少 2024 新教材特征内容「{s}」")

    return issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    std = json.load(open(STANDARDS, encoding="utf-8"))
    rows = load_all()
    issues = check(rows, std)

    errors = [i for i in issues if i[0] == "错误"]
    warns = [i for i in issues if i[0] == "警告"]

    new_rows = [r for r in rows if r["subject"] in NEW_SUBJECTS]
    by_sub = Counter(r["subject"] for r in rows)

    if args.json:
        print(json.dumps({
            "知识点总数": len(rows),
            "初中五科知识点数": len(new_rows),
            "分科": dict(by_sub),
            "错误数": len(errors), "警告数": len(warns),
            "问题明细": [{"级别": l, "维度": d, "ID": k, "说明": m} for l, d, k, m in issues],
        }, ensure_ascii=False, indent=2))
        return

    print("=" * 64)
    print("知识点地图交叉验证报告（与 2022 课标 / 2024 审定新教材逐条比对）")
    print("=" * 64)
    print(f"校验知识点：{len(rows)} 条（其中初中五科新增 {len(new_rows)} 条）")
    print(f"分科：{dict(by_sub)}")
    print(f"错误：{len(errors)}  |  警告：{len(warns)}")
    if issues:
        dim = Counter(d for _, d, _, _ in issues)
        print("\n问题维度分布：")
        for k, v in dim.most_common():
            print(f"  {k:14s} {v}")
        print("\n问题明细（前 60 条）：")
        for lv, d, kid, msg in issues[:60]:
            print(f"  [{lv}] {kid}  {d}: {msg}")
        if len(issues) > 60:
            print(f"  ... 另有 {len(issues) - 60} 条")
    else:
        print(f"\n✅ 全部通过：{len(rows)} 条知识点与 2022 课标、2024 审定新教材基准一致，无内容级偏差。")
    print("=" * 64)


if __name__ == "__main__":
    main()
