<div align="center">
  <img src="assets/logo.png" alt="K12 题库工厂：开源 K12 小学初中语文数学英语选择题题库与 AI 出题软件" width="180" />
</div>

# K12 题库工厂 · 13 万道 K12 选择题题库（小学 / 初中 · 语文 / 数学 / 英语）

> **关键词**：K12 题库 · 小学题库 · 初中题库 · 语文选择题 · 数学选择题 · 英语选择题 · 免费题库下载 · 课标同步题库 · AI 出题软件 · 知识点地图 · macOS / Windows 题库软件 · 开源题库

> **一句话**：这是一个开源的 K12 选择题题库项目——**已经生成并入库 130,591 道带答案与解析的单选题**（小学 + 初中 × 语文 / 数学 / 英语，覆盖 1,117 个课标知识点），同时提供一套 **macOS / Windows 桌面软件**，用来浏览知识点、用你自己的大模型 API Key 继续出题、导入导出与组卷。

**English**: An open-source Chinese K12 multiple-choice question bank — **130,591 questions with answers and explanations** for grades 1–9 (Chinese, Math, English), built on a 1,225-point curriculum knowledge map, plus a cross-platform desktop app (macOS & Windows) for AI-assisted question generation, import/export and paper assembly.

![题量](https://img.shields.io/badge/%E9%A2%98%E5%BA%93-130%2C591%20%E9%81%93-brightgreen)
![知识点](https://img.shields.io/badge/%E7%9F%A5%E8%AF%86%E7%82%B9-1%2C225%20%C2%B7%2063%20%E5%86%8C-blue)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Release](https://img.shields.io/github/v/release/mtvtopcom/k12-question-bank?label=release&color=blue)
![License](https://img.shields.io/badge/%E4%BB%A3%E7%A0%81-MIT-green)
![题库许可](https://img.shields.io/badge/%E9%A2%98%E5%BA%93-CC%20BY%204.0-lightgrey)
![平台](https://img.shields.io/badge/macOS%20%2B%20Windows-%E6%A1%8C%E9%9D%A2%E5%BA%94%E7%94%A8-black)

## 目录

- [界面截图](#界面截图)
- [题库现状：130,591 道题已生成并入库](#题库现状130591-道题已生成并入库)
- [题库怎么下载、怎么用](#题库怎么下载怎么用)
- [软件功能（v1.15.0）](#软件功能v1150)
- [Windows 版发布说明（v1.15.0）](#windows-版发布说明v1150)
- [快速开始](#快速开始)
- [题库格式与字段](#题库格式与字段)
- [知识点地图](#知识点地图)
- [出题引擎：模板 + 大模型](#出题引擎模板--大模型)
- [技术架构与目录结构](#技术架构与目录结构)
- [常见问题 FAQ](#常见问题-faq)
- [路线图](#路线图)
- [许可、引用与致谢](#许可引用与致谢)

## 界面截图

<p align="center">
  <img src="assets/screenshots/04-question-bank.png" alt="K12 题库工厂「全部题库」界面：内置 130,591 道小学初中语文数学英语单选题，可按学段学科年级难度筛选并预览答案与解析" width="860">
</p>

**① 全部题库**：打开软件就能看到内置的 130,591 道题，按学段 / 学科 / 年级 / 难度筛选；选中任意一行，下方立即显示完整题干、选项、答案与解析。

<p align="center">
  <img src="assets/screenshots/01-knowledge-map.png" alt="K12 题库工厂「知识点管理」界面：63 册 1,225 个课标知识点，按学段学科年级分册浏览与编辑" width="860">
</p>

**② 知识点管理**：63 册 / 1,225 个知识点按 学段 → 学科 → 年级 → 册 组织，支持搜索、增删改、撤销与一键恢复出厂配置。

<p align="center">
  <img src="assets/screenshots/02-prompt-generator.png" alt="K12 题库工厂「选择知识点生成内容」界面：勾选 6 个小学语文数学英语知识点，按难度配比生成大模型出题提示词" width="860">
</p>

**③ 选择知识点生成内容**：勾选多个知识点、设定每点题数与难度配比，一键生成带年级红线、难度分布与输出格式的大模型出题提示词，可直接复制给 DeepSeek / 元宝 / ChatGPT。

<p align="center">
  <img src="assets/screenshots/03-api-generate.png" alt="K12 题库工厂「大模型API生成」界面：显示已选 6 个知识点、每点 5 题、预计 30 题的生成摘要与年级学科明细" width="860">
</p>

**④ 大模型 API 生成**：选择协议与模型、填入自己的 API Key 即可批量出题入库；顶部摘要实时显示已选知识点、每点题数、预计题量以及按「年级 + 学科」拆分的明细。

> 以上截图为 **macOS 版**实际运行画面（v1.15.0）。Windows 版与 macOS 版是同一套代码与界面，仅系统字体（微软雅黑 UI / Consolas）、标题栏样式与多选快捷键提示（Command / Ctrl）不同；Windows 版同样内置 130,591 道题，首次启动自动导入。

## 题库现状：130,591 道题已生成并入库

**这是本项目的核心产出**：不是示例数据、不是占位题，而是完整生成、去重、校验并入库的可用题库。全部为**单选题**，每题含题干、四个选项、正确答案、答案解析、知识点来源、难度与认知层级。

| 指标 | 数值 |
| --- | ---: |
| 题目总数 | **130,591 道** |
| 学段 | 小学（1—6 年级）、初中（7—9 年级） |
| 学科 | 语文、数学、英语 |
| 知识点覆盖 | **1,117 / 1,117（小学 + 初中 100%）** |
| 教材册次 | 54 册 · 679 个单元 |
| 年级学期 | 18 个（一年级上 — 九年级下） |
| 答案解析完整率 | 100%（130,591 / 130,591） |
| 四选项完整率 | 100% |
| 题型 | 单选题（A / B / C / D 单选） |

### 分学段 × 学科题量

| 学段 | 语文 | 数学 | 英语 | 小计 | 知识点覆盖 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 小学 | 26,400 | 24,200 | 38,206 | **88,806** | 264 / 242 / 192，全部有题 |
| 初中 | 15,600 | 14,395 | 11,790 | **41,785** | 156 / 144 / 119，全部有题 |
| **合计** | **42,000** | **38,595** | **49,996** | **130,591** | **1,117 / 1,117** |

- 幼儿园 108 个知识点暂未出题（当前题库只覆盖小学与初中）
- 每个年级学期的题量在 6,696 — 7,600 道之间，分布均匀，可直接按册抽题组卷

### 难度与认知层级分布

| 难度 | 题数 | 占比 |
| --- | ---: | ---: |
| 容易 | 4,517 | 3.5% |
| 中等 | 21,743 | 16.6% |
| 较难 | 39,196 | 30.0% |
| 难 | 65,135 | 49.9% |

| 认知层级 | 题数 | 认知层级 | 题数 |
| --- | ---: | --- | ---: |
| 记忆 | 9,835 | 分析 | 45,845 |
| 理解 | 20,470 | 评价 | 10,618 |
| 应用 | 40,986 | 创造 | 2,837 |

> 提醒：当前题库偏中高难度（较难 + 难占约 80%）。做基础巩固卷时，建议按「难度」字段二次筛选或补充容易题。

### 题目从哪来（可溯源）

| 来源 | 题数 | 说明 |
| --- | ---: | --- |
| 软件 API 直接生成 | 60,532 | 由软件内「大模型 API 生成」按知识点批量产出，单题带 `模型` 与 `生成时间` |
| 导入合并 | 69,800 | 经由「全部题库 → 导入题库」合并的历史批次（生成后用内容指纹排重、补齐学科年级） |
| 其中教师复核补充 | 259 | 人工复核后补写的修订题 |

每题都带 `知识点ID`、`知识点`、`册`、`单元`、`领域`，可反查它来自哪一册、哪个课标知识点；这也是题库能被二次加工（组卷、错题本、知识图谱）的前提。

### 题库是怎么做到 13 万道的

1. **先有地图**：按 2022 版义务教育课程标准独立梳理 63 册 / 1,225 个知识点，每个点带考核要求、核心概念、易错点、难度、认知层级、前置关系
2. **再批量出题**：软件按知识点生成「年级红线 + 难度配比 + 严格 JSON」的提示词，直接调用大模型 API 出题；单题只回必要字段，输出约 300 token
3. **并发生成**：默认 4 路、最高 16 路，实测约 3.4 倍速；按每题 250 token 估算，10 万题 16 路并发约 4—5 小时
4. **入库即质检**：四选项、答案唯一、解析非空、难度合法、`topic_id` 必须存在；按「题干 + 选项」内容指纹排重，答案冲突单独报告
5. **可复现**：题目 ID 由 `sha256(topic_id + variant + seed)` 决定，断点续跑不重复扣费

## 题库怎么下载、怎么用

仓库根目录的 [`题库/`](题库/) 就是上面这 130,591 道题，按 **学段 / 学科** 分成 6 份 gzip JSON，**整目录 18.4 MB**（未压缩约 124 MB）：

| 学段 | 语文 | 数学 | 英语 |
| --- | ---: | ---: | ---: |
| 小学 | 26,400（4.4 MB） | 24,200（2.8 MB） | 38,206（4.8 MB） |
| 初中 | 15,600（3.0 MB） | 14,395（1.4 MB） | 11,790（2.0 MB） |

三种用法，按需选：

1. **直接用软件导入（推荐）**：下载 [`题库/小学/语文.json.gz`](题库/小学/语文.json.gz) 等文件 → 打开 K12 题库工厂 → 「全部题库」→「导入题库…」。v1.14.0 起**可直接选 `.json.gz`，不必先解压**，导入时按「题干 + 选项」自动排重
2. **装完就有**：安装包内置同一批题。全新安装首次启动、且「全部题库」为空时，会自动导入 130,591 题（约 1 秒，只执行一次）；之后可用「工具 → 导入内置样题库…」按需补题
3. **自己写代码读**：

   ```python
   import gzip, json
   with gzip.open("题库/小学/语文.json.gz", "rt", encoding="utf-8") as f:
       questions = json.load(f)          # 26,400 道，23 个中文字段
   print(questions[0]["题干"], questions[0]["答案"], questions[0]["解析"])
   ```

补充说明：

- 想先在浏览器里看题：打开 [`题库/预览/`](题库/预览/)，每类放了前 30 题的普通 JSON
- 想核对完整性：[`题库/manifest.json`](题库/manifest.json) 记录了每份的题量、体积与 SHA-256
- 字段说明、导入格式、使用边界：[`题库/README.md`](题库/README.md)

### 来源与许可（使用前必读）

- **来源**：K12 题库工厂 · <https://github.com/mtvtopcom/k12-question-bank>
- **许可**：题库内容采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh)，软件代码为 [MIT](LICENSE)，两者互不替代
- **署名要求**：使用、转载、改编或再分发题库（含节选、改写、合并进自有题库）时，**须注明来源**。建议照抄：

  > 本题库来自「K12 题库工厂」（https://github.com/mtvtopcom/k12-question-bank），按 CC BY 4.0 许可使用。

- 题目由大模型生成、部分经教师复核，虽经去重与格式校验，仍建议按本校教学要求复核后使用

## 软件功能（v1.15.0）

原生桌面应用，**macOS 与 Windows 共用同一套代码**（Python 标准库 + 系统 Tcl/Tk，**零第三方依赖、无需 Xcode**），五个一级标签页，从知识点到题库一条链路：

| 能力 | 说明 |
| --- | --- |
| 知识点管理 | 按 学段 → 学科 → 年级 → 册 浏览 63 册 / 1,225 点，增删改 + 自动备份 + 撤销 + 一键恢复出厂 |
| 提示词出题 | 勾选知识点，生成可直接粘贴给 DeepSeek / 元宝 / ChatGPT 的出题指令，含年级红线与难度配比 |
| API 直连出题 | OpenAI 兼容 / Claude / Gemini 三协议，填自己的 Key 即可批量出题入库 |
| 两套题库 | 「API 任务题库」按任务管理生成结果，「全部题库」负责导入、合并与内置样题 |
| 多格式互通 | 导入 JSON / JSONL / JSON(.gz) / CSV / TSV / TXT / Excel；导出 JSON / TXT / CSV / TSV / XLSX |
| 排重与冲突 | 按「题干 + 选项」内容指纹排重，答案冲突单独报数，重复导入 0 新增 |
| 断点与并发 | 暂停 / 停止立即生效，重开自动校正为「已暂停」；4—16 路并发，限流自动降速 |
| 跨平台 | macOS（`.app`）与 Windows（免安装 zip，双击 `.bat` 启动）；字体、DPI、文件打开方式按系统自动适配 |

### 模块一 · 知识点管理

- 左侧知识地图按 学段 → 科目 → 年级 → 册 组织，默认收起、逐层展开；中间表格列知识点（含学科、年级），下方单行紧凑展示 12 个字段
- 关键词全文搜索 + 难度 / 认知层级筛选，点列头排序
- 新增 / 编辑 / 删除直接写入 `knowledge-map/volumes/`（下游出题实际消费的数据），每次改动自动备份并记入 changelog
- 「恢复原始配置」一键还原为 63 册 / 1,225 点出厂快照，恢复前整库备份，可撤销

### 模块二 · 选择知识点生成内容（提示词）

- 学段 / 科目 / 年级筛选联动（选小学只列 1—6 年级）；整行点击勾选、Shift 连选、按已选排序、全选 / 反选
- 每知识点题数 1 / 3 / 5 / 10 / 15 / 20 / 50 / 100 或自定义；难度预设「基础为主 / 均衡 / 进阶 / 挑战」或自定义四级百分比，实时换算各档题数
- 输出格式 JSON（入库）/ TXT（阅读）/ Excel（制表符）/ CSV，提示词含完整档案、年级红线、难度分布、`topic_id` 溯源与 few-shot
- 文本框可微调，一键复制或导出 `.txt` / `.md`；「本地API生成」带当前勾选直跳模块三

### 模块三 · 大模型 API 生成

- **三种协议**：OpenAI 兼容（DeepSeek / 通义千问 / Kimi / 智谱 / 豆包 / OpenAI / Ollama）、Anthropic Claude、Google Gemini，选预设自动填 Base URL 与模型
- **Key 安全**：只存本机 `~/Library/Application Support/K12题库工厂/config.json`（权限 600），不写日志、不进导出文件
- **进度可见**：进度条 + 知识点明细 + 日志 + token 用量；等待时显示「已等待 N 秒」，重试写明第几次与间隔
- **断点续跑**：暂停 / 停止立即生效，已生成题目保留；重开软件自动把残留「生成中」校正为「已暂停」
- **并发与限流**：默认 4 路、可到 16 路，实测 3.4 倍速；遇 429 全体降速，冷却后自动恢复
- **省 token**：批量用精简提示词，单题输出约减半；「关闭深度思考」默认开启，单题从约 1500 token 降到 300 左右
- **任务管理**：任务名按「年级 学科 · 知识点」自动生成，可重命名；进度明细可删知识点行（Command 多选）或清空，只调本任务要生成什么，不动已入库题目；每个任务在 `exports/` 实时写一份同名 JSON
- **小白友好**：接口区只留协议 / 预设 / 模型 / Base URL / API Key 五项，其余收进「高级设置」，每项配 ? 悬停白话与点击详解，超范围直接提示可填区间
- **质量兜底**：剥离 JSON 代码围栏与多余解释，校验四选项 / 答案唯一 / 解析非空；`topic_id + 题干` 哈希去重；5xx 退避重试，401/403 立即中止并说明

### 模块四 · API 任务题库

- 按任务切换查看（任务名后带题数），「删除本任务题目」只删题、保留任务与进度
- 关键词 / 学段 / 学科 / 年级 / 难度筛选，选中即看完整题干、选项、答案、解析、来源与生成时间
- 导出 JSON / TXT / CSV / TSV / XLSX；「按任务导出」每个任务一份「任务名.json」
- 「合并到全部题库」可选全部任务或某个任务，按内容排重，两库独立

### 模块五 · 全部题库

- **导入**：JSON / JSONL / JSON(.gz) / CSV / TSV / TXT / XLSX / XLSM，可多选；表头中英文都认，缺学科年级时按册 → 知识点回查知识地图补齐
- **排重**：与已有题、批内互相都查，全角半角 / 大小写 / 标点归一；答案冲突单独报数
- **新装自带**：内置 [`题库/`](题库/) 全部 130,591 题，首次启动自动导入；也可「工具 → 导入内置样题库…」按 ID + 内容排重补题
- **浏览 / 导出**：最新在前，筛选即时生效（60k 题不卡）；导出 JSON / TXT / CSV / TSV / XLSX，文件名带库名与日期
- **安全**：删除所选、清空题库前自动备份到 `backups/`

## Windows 版发布说明（v1.15.0）

从 v1.15.0 起，K12 题库工厂**正式支持 Windows 10 / 11**，与 macOS 版共用同一套源码，五个标签页与全部功能一致。Windows 版以**免安装 zip** 形式发布（不提供 exe 安装器）。

| 项目 | 说明 |
| --- | --- |
| 下载文件 | `K12-Question-Bank-v1.15.0-windows.zip`（约 21.5 MB，见 [Releases](https://github.com/mtvtopcom/k12-question-bank/releases/latest)） |
| 运行环境 | Windows 10 / 11（64 位）；需先安装 [python.org](https://www.python.org/downloads/windows/) 的 **Python 3.9+**（官方安装包自带 tkinter，安装时勾选 *Add python.exe to PATH*） |
| 启动方式 | 解压到任意目录（路径可含中文）→ 双击 `K12QuestionBank.bat`（自动调用 `pythonw` / `pyw`，不弹黑框；找不到 Python 时给出安装提示并暂停，不会闪退） |
| 安装行为 | 免安装、不写注册表、不需要管理员权限；卸载 = 删除解压目录 |
| 用户数据 | `%APPDATA%\K12题库工厂\`（全部题库 `all_questions.jsonl`、配置 `config.json`、备份 `backups/`、任务 `tasks/`） |
| 内置题库 | 与 macOS 版相同的 130,591 道题；首次启动且「全部题库」为空时自动导入（约 1–2 秒，只执行一次），之后可用「工具 → 导入内置样题库…」按需补题 |
| 离线可用 | 内置题库、提示词生成、导入导出、本地模板引擎全部离线；仅「大模型 API 生成」需要联网并使用自己的 Key |
| 界面差异 | Windows 下字体为微软雅黑 UI / Consolas，多选修饰键为 Ctrl，启动时声明 DPI 感知（高分屏不模糊），打开目录改用 `os.startfile`，证书错误提示改为 Windows 证书管理器路径 |

### 在 Windows 上自检

```bat
python desktop\src\app.py --self-test
```

输出 `SELF-TEST OK (17/17)` 即表示：Tk 界面可真实启动 → 内置题库 130,591 题导入成功 → 有题库后不再重复导入 → 中文表头 `.json.gz` 导入与排重 → 五种格式导出 → 关键词筛选 → 「全部题库」页刷新显示 130,592 题，全部通过。

### 没有 Windows 机器，怎么验证与发版

- 仓库自带 GitHub Actions 工作流 [`.github/workflows/windows.yml`](.github/workflows/windows.yml)：每次推送在 `windows-latest` 上跑自检 → 打 Windows zip → **解压产物后再跑一遍自检**；`macos-latest` 同步跑回归
- 打 `v*` 标签时自动把 Windows zip 上传到对应 Release，无需本地 Windows 环境
- v1.15.0 发布记录：Windows 任务 50 秒全绿（自检 17/17，解压后 17/17）；macOS 17/17
- 尚未做的：Windows 界面的人工目视验收（排版细节、文件对话框样式）。遇到显示问题欢迎带截图或 `crash.log` 提 Issue

### 已知限制

- 需要用户自备 Python 3.9+（当前不提供独立 `.exe` 包）；未做代码签名，Windows SmartScreen 可能提示「更多信息 → 仍要运行」
- Linux 版未打包；源码（Python 3.9+ 与 Tk）理论可运行，但未验证

## 快速开始

### 方式一：下载即用（推荐给老师与家长）

到 [Releases](https://github.com/mtvtopcom/k12-question-bank/releases/latest) 按系统下载：

- **macOS**：`K12-Question-Bank-v1.15.0-macos.zip`，解压后双击 `K12 题库工厂.app`。首次打开若提示「未验证的开发者」，右键 → 打开即可。
- **Windows**：`K12-Question-Bank-v1.15.0-windows.zip`，解压后双击 `K12QuestionBank.bat`。需要先装 [python.org](https://www.python.org/downloads/windows/) 的 Python 3.9+（默认自带 tkinter，安装时勾选 Add to PATH）；无需管理员权限，数据放在 `%APPDATA%\K12题库工厂\`。详见 [Windows 版发布说明](#windows-版发布说明v1150)。

**安装包已内置 13 万道题，打开即用，不需要配置 API Key**。

### 方式二：从源码运行

```bash
git clone https://github.com/mtvtopcom/k12-question-bank.git
cd k12-question-bank

# macOS
python3 desktop/build_app.py      # 生成 desktop/K12 题库工厂.app
open "desktop/K12 题库工厂.app"   # 或直接 python3 desktop/src/app.py

# Windows（在 cmd / PowerShell 里）
python desktop\build_win.py      # 生成 output\K12-Question-Bank-v*-windows.zip
python desktop\src\app.py       # 或直接运行源码
```

> 需要带 tkinter 的 Python 3：推荐 python.org 官方安装包；macOS 也可 `brew install python-tk`（系统自带 `/usr/bin/python3` 可能不含 tkinter）。
>
> 没有 Windows 机器也能验证：GitHub Actions 的 `windows-latest` 每次推送都会跑 `python desktop/src/app.py --self-test`（真实 Tk 启动 + 首启动导入 130,591 题 + 导入导出 + 刷新题库页），并在解压打包产物后再跑一遍。

### 方式三：只用数据，不用界面

见上文[题库怎么下载、怎么用](#题库怎么下载怎么用)：`题库/` 下 6 份 `.json.gz` 直接取用，或 `import gzip, json` 读取。

### 用命令行跑生成管道

```bash
# 1. 查看知识点梳理进度、领取下一册任务
python3 knowledge-map/tools/progress.py --next 5
python3 knowledge-map/tools/progress.py --prompt primary-g2-s1-math

# 2. 校验 → 合并 → 试跑（模板引擎，无需 API key）
python3 knowledge-map/tools/validate.py
python3 knowledge-map/tools/merge.py
python3 scripts/run_from_map.py --try-run

# 3. 全量生成（语义类题目需配 LLM key）
export DEEPSEEK_API_KEY=sk-xxxx
python3 scripts/run_full.py --target 100000 --resume

# 4. 题库质量验证
python3 scripts/verify.py
```

> LLM key 只从环境变量读取，绝不落盘；provider 按 OpenAI 兼容格式编写，换 Qwen / 豆包只改 `base_url` 与 `model`。

## 题库格式与字段

### 统一题目 Schema（管道内部）

```json
{
  "id": "a1b2c3...",
  "topic_id": "primary-g6-s1-math-K016",
  "grade": "六年级上", "subject": "math", "topic": "圆的周长",
  "difficulty": 2, "bloom": "理解", "type": "single_choice",
  "stem": "某部分占整体的30%，对应扇形圆心角是多少度？",
  "options": ["30°", "108°", "90°", "72°"],
  "answer": "B",
  "explanation": "圆心角 = 360° × 30% = 108°",
  "source": "template|llm", "generator_version": "v1.0",
  "quality": {"dedup_hash": "...", "qa_passed": true}
}
```

### 题库文件字段（`题库/*.json.gz`，23 个中文字段）

`题目ID`、`知识点ID`、`知识点`、`学科`、`年级`、`学段`、`册`、`单元`、`领域`、`难度`、`认知层级`、`题型`、`题干`、`选项A`—`选项D`、`答案`、`答案内容`、`解析`、`来源`、`模型`、`生成时间`。

### 导出 / 导入格式

| 格式 | 结构 | 适用场景 |
| --- | --- | --- |
| JSON | 顶层数组，每题一个对象，中文表头 | 程序入库、跨工具交换 |
| JSON(.gz) | 同上，gzip 压缩 | 大题库分发（`题库/` 用这种） |
| TXT | 逐题分段、题间空行，`A. B. C. D.` + `答案：X` + `解析：…` | 人工阅读、贴进 Word |
| CSV / TSV | 12 列固定表头 | 导入表格 / 数据库 |
| Excel `.xlsx` | 12 列，可直接打开 | 老师批量校对 |

CSV / Excel 12 列顺序：`topic_id, topic_name, stem, option_a, option_b, option_c, option_d, answer, explanation, difficulty, bloom, type`。
完整字段说明、JSON Schema 与四种格式样例见 [`docs/OUTPUT_FORMATS.md`](docs/OUTPUT_FORMATS.md)、[`docs/question-output.schema.json`](docs/question-output.schema.json)、[`docs/samples/`](docs/samples/)。

## 知识点地图

依据 2022 版义务教育课程标准（幼儿园为《3-6 岁儿童学习与发展指南》）独立梳理，**63 册 / 1,225 个知识点**全部完成，每条含课标领域、学习目标、难度、认知层级、前置关系、易错点、权威来源等 15 个字段。

| 学段 | 语文 | 数学 | 英语 | 小计 |
| --- | ---: | ---: | ---: | ---: |
| 幼儿园（小 / 中 / 大班） | 36 | 42 | 30 | 108 |
| 小学（1—6 年级） | 264 | 242 | 192 | 698 |
| 初中（7—9 年级） | 156 | 144 | 119 | 419 |
| **合计** | **456** | **428** | **341** | **1,225** |

- **结构校验**：`validate.py` 报 0 错误 / 0 警告（领域合法性、前置引用、ID 唯一、字段完整、难度与认知层级一致）
- **交叉验证**：与课标全文逐条机器比对，156 条高风险事实点联网复核，修正后 0 错误 / 0 警告，见 [`CROSS_VALIDATION.md`](knowledge-map/CROSS_VALIDATION.md)
- **颗粒度**：每册 10—27 个知识点，平均 19.4 个；63 册无空壳
- 课标领域：数学（数与代数 / 图形与几何 / 统计与概率 / 综合与实践）、语文（六大学习任务群）、英语（六要素 × 三主题范畴）

单条字段规范见 [`knowledge-map/SCHEMA.md`](knowledge-map/SCHEMA.md)，逐册梳理工作流见 [`knowledge-map/README.md`](knowledge-map/README.md)。

## 出题引擎：模板 + 大模型

| 设计 | 说明 |
| --- | --- |
| 双引擎 | 规则类（数学运算、英语词法、语文基础）走模板引擎，成本≈0；语义类（阅读、古诗、写作）走 LLM |
| 母题变体 | LLM 生成母题后程序化扩展 1→8，把 API 调用压到 1/8 |
| 确定性 ID | `sha256(topic_id + variant + seed)`，重跑幂等，断点续传不重复扣费 |
| 质量门禁 | 结构校验 → 答案一致性 → 语义去重（字符 n-gram Jaccard）→ 难度校准 → 抽检 |
| 配置驱动 | 年级、科目、配额、难度分布、模型、并发、导出格式全在 `config/config.yaml` |

内容感知模板（v1.2.1）不再考「知识点档案」，而是读知识点自身的 concept / 易错点出题：要点判断、误区识别、术语填空，每类 6 套问法模板，全库约 1.1 万道不重复题；无 API Key 时也能离线出题。数学运算类走参数化数值题，并按年级限制运算种类（幼儿园不出算式）。

LLM 路径是当前主推：提示词强制情境化题干、同质干扰项、年级红线与难度配比，并禁止「知识点归入哪个领域」这类档案题。130,591 道题库即由该路径批量生成后合并入库。

## 技术架构与目录结构

```
k12-question-bank/
├── 题库/                        # ★ 130,591 道题（6 份 json.gz，18.4MB，CC BY 4.0）+ manifest + 预览
├── assets/logo.png              # 项目 / 桌面应用 Logo
├── config/config.yaml           # 全局配置：年级、科目、配额、难度、模型、并发、导出
├── src/                         # 生成管道核心
│   ├── schema.py                # 统一题目 Schema
│   ├── config.py / storage.py   # 配置加载 / SQLite 断点续传
│   ├── quality.py               # 质量门禁 + 语义去重
│   ├── generators/              # base / template / content_aware / llm / providers
│   ├── exporters.py             # JSONL / App JSON / CSV 导出
│   └── pipeline.py              # 主调度
├── knowledge-map/               # 知识点地图（唯一数据源）
│   ├── SCHEMA.md                # 字段规范
│   ├── taxonomy/                # 课标领域 + 63 册清单
│   ├── data/                    # 各册知识点定义（元组式源文件）
│   ├── volumes/                 # 生成的分册知识点 JSON（下游消费）
│   └── tools/                   # build_volumes / validate / merge / progress
├── scripts/                     # run_from_map / run_full / verify
├── docs/                        # 输出格式说明、JSON Schema、样例
├── .github/workflows/           # CI：windows-latest + macos-latest 自检、打 Windows zip、tag 自动挂 Release
├── desktop/                     # 桌面管理台（macOS / Windows 同一套源码）
│   ├── src/                     # app.py / store.py / prompt.py / bank_import.py / seed_bank.py
│   │                            # plat.py（平台差异）/ self_test.py（--self-test 自检）
│   ├── seed/                    # 内置样题库（gzip 约 19MB，随安装包分发）
│   ├── original/                # 63 册 / 1,225 点出厂快照
│   ├── build_app.py             # macOS：生成 .app
│   └── build_win.py             # Windows：生成免安装 zip（bat 启动器 + README.txt）
├── data/                        # 运行时数据（.db 已 gitignore）
└── output/                      # 本地导出目录（产物已 gitignore）
```

## 常见问题 FAQ

**这个题库有多少题？免费吗？**
130,591 道单选题（小学 88,806 + 初中 41,785，语文 / 数学 / 英语），全部带答案与解析，免费开源。题库内容按 CC BY 4.0（署名即可，允许商用），软件代码按 MIT。

**题从哪来，准不准？**
按 2022 版义务教育课程标准梳理的 1,117 个知识点批量生成，每题可溯源到知识点与册次；经四选项 / 答案唯一 / 解析非空 / 难度合法性校验与内容指纹去重，另有 259 道经教师复核补充。仍建议按本校教材版本复核。

**怎么把题目导入自己的系统？**
下载 `题库/*.json.gz`，软件可直接导入；其他系统用 `gzip + json` 读取，字段为中文表头（题干 / 选项A—D / 答案 / 解析 / 难度…），映射到自己的 schema 即可。CSV / Excel 为 12 列固定表头。

**支持哪些教材版本和年级？**
小学 1—6 年级、初中 7—9 年级，语文 / 数学 / 英语，共 54 册、18 个年级学期、679 个单元；知识点按国家课标梳理，不绑定某一出版社的教材目录。

**需要 API Key 或联网吗？**
用内置题库、提示词生成、本地模板引擎都不需要，完全离线。只有「大模型 API 生成」需要你自己的 Key 并联网，Key 只存本机（权限 600）。

**Windows 能用吗？**
能，v1.15.0 起正式支持 Windows 10/11。下载 `K12-Question-Bank-v1.15.0-windows.zip` 免安装包，装好 python.org 的 Python 3.9+ 后双击 `K12QuestionBank.bat` 即可；首次启动同样自动导入 130,591 题，数据在 `%APPDATA%\K12题库工厂\`。Windows 版由 GitHub Actions 的 `windows-latest` 每次提交自动跑完整自检（真实 Tk 界面启动 + 导入导出 + 刷新题库页），命令行为 `python desktop\src\app.py --self-test`。Linux 未打包，源码（Python 3.9+ 与 Tk）理论可运行但未验证。

**想继续扩题到 30 万、50 万，怎么加速？**
先减 token 再加并发：① 用精简提示词（默认已开）；② 「同时生成」从 4 调到 8—16；③ 多 Key 轮换；④ 关掉深度思考（默认已开）。按每题 250 token、100 token/秒估算，10 万题 16 路约 4—5 小时。

**测试连接报 `CERTIFICATE_VERIFY_FAILED`？**
是本机 Python 根证书库为空，不是网络问题。v1.4.1 起自动改用 macOS 系统证书库；仍失败可执行 `open "/Applications/Python 3.11/Install Certificates.command"`，或把代理根证书装进「钥匙串访问」并设为始终信任。

**点了「继续」很久没输出，像卡住？**
v1.4.3 起等待时显示「已等待 N 秒」，重试写明第几次与间隔。若一直等待，多为输出上限过大而超时太短：把「等待上限」调到 240—300 秒，或把输出上限降到 8192 以内。

**可以自己增删知识点吗？**
可以。「知识点管理」支持新增 / 编辑 / 删除，自动备份、撤销、一键恢复出厂；要永久固化请改 `knowledge-map/data/*.py` 后运行 `build_volumes.py`。

## 路线图

- [x] 按册补齐全部 63 册知识点地图
- [x] macOS 桌面管理台（浏览 / 筛选 / 编辑 / 校验 / 导出 / 撤销 / 现场出题）
- [x] v1.3.0：双模块重构（知识点管理 + AI 提示词）
- [x] v1.3.1：品牌统一为「K12 题库工厂」+ Logo 图标、AI 提示词页筛选联动与参数增强
- [x] v1.3.2：AI 选点列表大号勾选框、整行选中高亮、Shift 连选、按选中状态排序
- [x] v1.3.3：勾选框尺寸与行高协调；固定浅色界面，不跟随系统深色模式
- [x] v1.3.4：新增输出格式（JSON / TXT / Excel / CSV），难度预设默认「基础为主」
- [x] v1.3.5：知识地图默认收起、列表新增学科/年级列、详情改单行紧凑格式、移除引擎提示字段、一键恢复出厂配置（63 册 / 1225 点）
- [x] v1.4.0：API 直连生成（OpenAI 兼容 / Claude / Gemini）、本地题库与五种格式导出、进度显示与断点续跑
- [x] v1.4.1：自动载入系统根证书，修复 `CERTIFICATE_VERIFY_FAILED`；证书报错按原因给出中文处理步骤
- [x] v1.4.2：暂停 / 停止立即生效（不必等慢请求返回）；思考型模型占满输出时快速失败并给出调参建议
- [x] v1.4.3：重试与等待全程可见（不再出现「点了继续没反应」）；输出上限较大时自动放宽超时；界面异常写入 crash.log
- [x] v1.5.0：两页职责拆开——「选择知识点生成内容」负责勾选与题量/难度，「大模型API生成」只配模型并看进度，并可从提示词页一键带参跳转
- [x] v1.6.0：任务可命名/改名/删除，进度明细可删知识点行或清空；暂停状态显示准确；每个任务实时写独立 JSON（任务名.json），题库支持按任务拆文件导出
- [x] v1.7.0：生成内容改大号高亮摘要（预计题数标红），任务名缩短为「年级 学科 · 知识点」，日志可清空，恢复「打开生成文件夹」按钮，任务行与控制行重新排版不再截断
- [x] v1.8.0：接口配置按小白视角重排——必填项只留 5 个，其余参数收进「高级设置」，标签改成「灵活度 / 输出上限 / 等待上限 / 每次题数」等白话，每项配 ? 悬停提示与点击详解；默认输出上限提到 8192，减少截断
- [x] v1.8.1：修「每次题数填 100 却按 10 题请求」——批次上限从 10 放宽到 100，参数超出范围不再静默改值而是明确提示；等待上限随每批题数自动放宽（最多 600 秒），输出上限可填到 100 万
- [x] v1.9.0：并发生成（默认 4 路、可到 16 路），实测 3.4 倍速；批量生成改用精简提示词，单题 token 减半；限流自动降速并恢复；进度行显示题/分与预计剩余；题库列表超过 2000 题只渲染最近部分，避免卡顿
- [x] v1.10.0：新增「关闭深度思考」开关（默认开启），单题 token 从 1500 降到 300 左右、速度提升 2~3 倍；三家协议分别适配关思考参数，服务不认时自动逐级退让并写日志
- [x] v1.10.1：修复切换筛选条件后上一次的勾选仍留在选中集合里——导致标题出现「已勾选 300 / 156」，且 API 页会把不属于当前筛选的知识点一起生成；现在切筛选只保留仍在结果里的勾选，并提示取消了几个
- [x] v1.11.0：API 页「生成内容」新增年级学科明细（七年级英语 39 点 / 3900 题，随窗口宽度自动折行），核对来源不用再回模块二翻列表；「还有题未完成」确认框改为「是 / 否 / 取消」，取消即关闭不做任何操作，Esc 与关窗同效
- [x] v1.11.1：修所有下拉菜单的勾选错位——单选项原先共用 Tk 全局变量 `selectedButton`，勾选会停在上一次点过的项上、与实际筛选值脱节（题库页最明显）；现在每个下拉绑定自己的变量，勾选始终跟当前值一致。题库页在年级前新增「学段」筛选，选定学段后年级只列该学段；筛选自动生效并合并连续改动，60k 题不再每次重扫
- [x] v1.12.0：题库拆成「API 任务题库」与「全部题库」两套。前者按任务切换查看与管理，删除本任务题目不影响任务进度；后者支持 JSON / JSONL / CSV / TSV / Excel / TXT 多选导入，按「题干 + 选项」内容指纹自动排重（与已有题、批内互相都查，答案冲突单独报数），还可一键把 API 题库全部或单个任务合并进来；两库独立存储，删除互不影响
- [x] v1.13.0：API 任务题库、全部题库升为一级标签页（知识点管理 / 选择知识点生成内容 / 大模型API生成 / API 任务题库 / 全部题库）；全部题库的「从 API 题库合并…」可先选全部任务或某个具体任务；导出改为 JSON / TXT / CSV / TSV / Excel `.xlsx`（去掉 JSONL），导出的学科年级难度写中文；导入兼容本软件导出的文件，缺学科年级时按册 / 知识点回查知识地图补齐，`.xls` 支持 HTML / XML 表格
- [x] v1.13.1：修复「从 API 题库合并」弹框跟随 macOS 深色模式整块变黑的问题——弹框列表显式用白底深字，并把整个 App 的 AppKit 外观固定为 Aqua，系统提示框、下拉菜单、窗口标题栏也一并保持白天外观
- [x] v1.14.0：题库累计 **130,591 题**入库（10 万题目标达成）；按学段学科拆成 6 份 gzip JSON（`.json.gz`）公开到 `题库/`，整目录 18.4MB（未压缩约 124MB），附 manifest、每类前 30 题预览与署名说明（CC BY 4.0）；安装包内置同批样题，新装首启动自动导入「全部题库」，并新增「工具 → 导入内置样题库…」按 ID + 内容排重补题；导入支持 `.json.gz`
- [x] v1.15.0：正式支持 Windows 10/11（免安装 zip + `K12QuestionBank.bat`，与 macOS 同一套源码）；平台差异集中到 `plat.py`（微软雅黑 UI / Consolas 字体、DPI 感知、`os.startfile`、Ctrl 文案、Windows 证书提示）；新增 `--self-test` 全链路自检与 GitHub Actions `windows-latest` / `macos-latest` 双平台 CI，打 tag 自动把 Windows 包挂到 Release
- [x] 内容感知型模板生成器 v1.2.1（考知识内容而非知识点档案，全库约 1.1 万题容量）
- [x] 桌面端集成本地出题：单点 / 批量生成、题目预览、JSONL / CSV 导出
- [ ] 全库质量报告（题量已于 v1.14.0 达到 130,591 题，质量报告待补）

## 版本号说明

自 v1.3.5 起版本号统一为 `1.x.y`（主版本.次版本.修订号），此前的跳跃式编号一并折算：原 `3.5 → 1.3.5`、`3.0 → 1.3.0`、`2.1 → 1.2.1`。历史提交信息里的旧编号保留原样，以 [Releases](https://github.com/mtvtopcom/k12-question-bank/releases) 与本表为准。

## 许可、引用与致谢

- **软件代码**：[MIT](LICENSE) © 2026 mtvtopcom
- **题库内容**（`题库/`）：[CC BY 4.0](题库/README.md)，转载、改编或再分发须注明来源「K12 题库工厂」

在论文、产品或教研材料中引用本题库，建议使用：

```text
K12 题库工厂 (K12 Question Bank Factory). 2026. 中文 K12 选择题题库
（130,591 题，小学/初中 · 语文/数学/英语）. GitHub.
https://github.com/mtvtopcom/k12-question-bank (CC BY 4.0)
```

- 知识点依据教育部《义务教育课程方案和课程标准（2022 年版）》与《3-6 岁儿童学习与发展指南》独立梳理，非官方出版物的复制
- 题库由大模型生成 + 教师复核，欢迎通过 [Issues](https://github.com/mtvtopcom/k12-question-bank/issues) 报错题、提需求
