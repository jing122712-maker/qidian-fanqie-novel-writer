<p align="center">
  <img src="assets/logo.svg" alt="起点番茄写作 Logo" width="88" />
</p>

<h1 align="center">起点番茄写作（高质直出 · 多部小说已过签约）</h1>

<p align="center">
  <strong>专为起点读书 / 番茄小说打造的长篇网文高质直出 AI 工业化创作插件</strong><br/>
  多部实战小说已过签约验证 · 单窗口最多写 4 章防失忆换窗接力 · 统一数值对账 · 三视角对抗审稿 · 三层去 AI 味 · 责编内投一键打包
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Python-3.10+-green.svg" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Platform-起点读书%20%7C%20番茄小说-red.svg" alt="起点读书 | 番茄小说" />
  <img src="https://img.shields.io/badge/Window%20Rule-新建窗口最多写4章-orange.svg" alt="新建窗口最多写4章" />
</p>

---

## 为什么这套方法能做到「高质直出 · 多部过签」？

用 AI 写几千字短篇很容易，但要稳定冲过**起点、番茄签约线**并连载几十万字不崩，普通提示词几乎都会死在四个坑里：

1. **同一窗口写太长导致严重降智**：一个窗口连写十几章后，上下文塞满废话与旧草稿，AI 开始出现文风变水、句式复读、人物失忆和细节穿帮；
2. **数值与时间线算术崩盘**：钱粮、铜板、灵石、天数、时辰越写越对不上，读者一算账就出戏弃书；
3. **满屏 AI 腔与降智过场**：堆砌“其实/说白了/猛地/空气仿佛凝固”、百字说明书长台词、三层同义复述、反派降智送人头；
4. **内投打包繁琐**：存稿够了准备投起点/番茄责编时，还要手工清 Markdown 符号、拆黄金前三章、排精排 Word、写自荐信。

**起点番茄写作（高质直出 · 多部小说已过签约）**将经过多部签约实战打磨的创作流，封装成开箱即用的 **AI Agent 插件 + 自动化 Python 工具箱**，适配历史架空、都市脑洞、玄幻仙侠、科幻、悬疑、古言等全题材。

---

## ⚠️ 最核心的使用铁律：新建窗口最多写 4 章！

> **高质直出的第一秘诀：每新建一个空白对话窗口，最多只写 4 章！**
>
> - **推荐节奏**：一个全新窗口内，每次让 AI 串行连写 **2 章** → 自动走完「三视角对抗审稿 → 精修去 AI 味 → 脚本零警报验收」→ 同一窗口**最多再续写 2 章（合计 4 章封顶）**。
> - **满 4 章必须换窗**：写满第 4 章后，AI 会自动原地刷新本地交接文件，并在回复末尾输出一个**可直接复制的最新版「新对话开局接力提示词」代码块**。
> - **1 秒无损换窗**：直接**新建一个全新的空白对话窗口**，把那段接力提示词原样粘贴进去发送，AI 会先静默读取最近 2 章正文、细纲与数值总账对齐状态，以 100% 满血注意力继续高质直出下一轮 4 章！
> - **为什么必须卡死 4 章？** 每次写 2 章加上三视角对抗审稿和精修，会消耗大量上下文；卡死单窗口 ≤ 4 章，才能让第 50 章、第 200 章的文笔张力、爽点密度与逻辑严谨度，始终保持和黄金前三章一样的高水准。

---

## 黄金创作流水线

```mermaid
flowchart LR
    A["1. 开书建档<br/>nf-init"] --> B["2. 新建空白窗口<br/>粘贴接力词对齐近2章+细纲+账本"]
    B --> C["3. 串行连写 2 章<br/>nf-write"]
    C --> D["4. 三视角对抗审稿<br/>架构 / 人设 / 事实"]
    D --> E["5. 精修 + 三层去AI味<br/>nf-review-deslop"]
    E --> F["6. 自动化脚本验收<br/>字数/禁词/标点/账本"]
    F -->|有警报| E
    F -->|0警报全绿| G{"本窗口已写满 4 章？"}
    G -->|仅写了 2 章| C
    G -->|已满 4 章 / 收工| H["7. 自动生成新接力词<br/>nf-handoff → 新建空白窗口"]
    H --> I["8. 存稿达标一键打包<br/>nf-submit（起点/番茄内投包）"]
```

---

## 内置核心能力矩阵

| 类型 | 名称 | 核心职责 |
| :--- | :--- | :--- |
| **护栏规则** | `rules/AGENTS.md` | 长篇网文创作六条铁律（含**单窗口最多写 4 章强制换窗接力**、写前必读、先诊后改、限知视角、纯文本无残符、严禁篡改锁定账本） |
| **技能 1** | `nf-init` | 一句话生成标准工程目录、`novel.config.json` 规则配置、终极总纲、执行细纲、数值总账与交接模板；支持 `--config-only` 零侵入接入已有老书 |
| **技能 2** | `nf-write` | 连章写作五步闭环：静默对齐真相 → 串行连写 2 章（单窗最多 4 章）→ 三视角审稿修订 → 三层去 AI 味与脚本全绿 → 刷新交接词 |
| **技能 3** | `nf-review-deslop` | 并行调用三位对抗审稿子助手（只诊不改）+ 表达/用笔/局部因果三层去味 + `check_chapters.py` / `check_ledger.py` 自动验收 |
| **技能 4** | `nf-handoff` | 每次完批或写满 4 章自动原地刷新《项目交接总览》与《新对话开局接力提示词》，末尾吐出单个可复制代码块，换新窗口 1 秒无缝接棒 |
| **技能 5** | `nf-submit` | 一键打包起点/番茄责编内投大礼包：精排 Word（完整总包 / 独立大纲 / 黄金前三章 / 前十章）、无残符纯文本 TXT 合集、高转化自荐邮件模板与避坑清单 |
| **审稿子助手 1** | `nf-architect` | 结构与商业留存总编（只读）：专查商业毒点、首屏留存、反派智商、爽点阻力、情绪账本与章尾追读钩子 |
| **审稿子助手 2** | `nf-character` | 人设与对话设计师（只读）：专查动机 OOC、对话张力、百字说明书演讲、称谓礼法与跨章模板复读 |
| **审稿子助手 3** | `nf-consistency` | 事实、时间线与数值审计师（只读）：Grep-first + 推理链严查避讳字、算术闭合、时间线天数时辰、道具流转与限知视角 |

---

## 目录结构

```text
qidian-fanqie-novel-writer/
├── plugin.json                                     # 插件清单
├── README.md                                       # 完整使用教程
├── LICENSE                                         # MIT 开源协议
├── requirements.txt                                # 可选依赖（仅打包 Word 需 python-docx）
├── assets/
│   └── logo.svg                                    # 插件图标
├── rules/
│   └── AGENTS.md                                   # 全局创作护栏（含单窗最多写4章铁律）
├── agents/                                         # 三位只读对抗审稿子助手
│   ├── nf-architect.md
│   ├── nf-character.md
│   └── nf-consistency.md
├── skills/                                         # 五大核心技能与自动化 Python 脚本
│   ├── nf-init/
│   │   ├── SKILL.md
│   │   └── scripts/init_novel_project.py           # 零依赖：新书初始化 / 老书补挂配置
│   ├── nf-write/
│   │   └── SKILL.md                                # 连章写作五步闭环主流程
│   ├── nf-review-deslop/
│   │   ├── SKILL.md                                # 三视角审稿 + 三层去 AI 味指南
│   │   └── scripts/
│   │       ├── check_chapters.py                   # 零依赖：字数/禁词/避讳/AI腔/标点/重复句体检
│   │       └── check_ledger.py                     # 零依赖：跨章数值总账算术与时间序校验
│   ├── nf-handoff/
│   │   └── SKILL.md                                # 满4章换窗防失忆接力引擎
│   └── nf-submit/
│       ├── SKILL.md                                # 起点/番茄责编内投大礼包打包说明
│       └── scripts/build_submit_pack.py            # 生成精排 Word + TXT + 自荐邮件模板
└── examples/
    └── novel.config.example.json                   # 一本书的完整规则配置范本
```

---

## 快速安装

### 环境要求
- **Python 3.10+**（初始化、正文审校、数值总账复算 **3 个脚本全纯标准库，零额外依赖**）
- 仅在使用一键打包 `.docx` 精排 Word 内投包时安装：
  ```bash
  pip install -r requirements.txt
  # 或：pip install python-docx
  ```

### 方式一：Google Antigravity 插件安装（推荐，开箱即用全部 5 技能 + 3 子助手 + 规则）

- **Windows (PowerShell)**：
  ```powershell
  git clone https://github.com/jing122712-maker/qidian-fanqie-novel-writer.git "$env:USERPROFILE\.gemini\config\plugins\novel-forge"
  ```
- **macOS / Linux**：
  ```bash
  git clone https://github.com/jing122712-maker/qidian-fanqie-novel-writer.git "$HOME/.gemini/config/plugins/novel-forge"
  ```

重启或在插件管理中启用 **起点番茄写作（高质直出·多部小说已过签约）** 即可直接使用。

### 方式二：Claude Code / Cursor / Codex CLI 等 Agent 接入

本仓库完全兼容通用 `SKILL.md` + `AGENTS.md` 规范：
1. 将 `skills/*` 复制到你的小说目录 `.agents/skills/`（或 `.claude/skills/`）；
2. 将 `agents/*.md` 复制到对应子助手目录（如 `.claude/agents/`）；
3. 将 `rules/AGENTS.md` 合并到你的 `AGENTS.md` / `CLAUDE.md` / `.cursorrules`。

---

## 保姆级实战教程（从开书到过签）

### 第 1 步：开新书建档（窗口 1）

打开你的空小说目录，对 AI 说：

> “帮我初始化一本新小说，书名《XXX》，笔名 XXX，目标平台起点读书（或番茄小说），题材历史架空，第一人称，单章字数 3200–3600 字（番茄可设 2000–2500 字），启用铜板银两数值总账。”

然后和 AI 敲定 `00_总纲与细纲/01_终极总纲.md` 与前 10 章细纲，让它刷新一次交接文档并生成接力提示词。

> **已有写了一半的老书？** 对 AI 说：“给当前目录补挂 `novel.config.json`，指向我现有的正文和细纲目录，不要搬动原文件。”即可零侵入接入。

---

### 第 2 步：新建空白窗口，按「2+2 ≤ 4 章」高质直出正文（窗口 2、3、4…）

1. **新建一个全新的空白对话窗口**；
2. 粘贴上一轮末尾生成的**「新对话开局接力提示词」**代码块发送，AI 会先静默读取最近 2 章正文、细纲与数值总账对齐状态；
3. 确认后让 AI **先连写第 1–2 章**，自动走完：
   - 串行落盘正文 → 并行调用 `nf-architect` / `nf-character` / `nf-consistency` 三视角挑刺 → 统筹精修 → 三层去 AI 味 → 跑通 `check_chapters.py` 与 `check_ledger.py` 至 **0 警报全绿**；
4. 验收满意后，在**同一个窗口内最多再续写 2 章（第 3–4 章）**；
5. **写满 4 章立刻停手换窗！** 复制 AI 末尾自动吐出的最新版「新对话开局接力提示词」→ **新建一个空白窗口**粘贴进去，开启第 5–8 章的高质直出循环！

---

### 第 3 步：存稿达标，一键打包起点/番茄内投大礼包

写满前 10 章（或攒够数万至十几万存稿准备冲击签约）后，直接对 AI 说：

> “把这本书打包成起点（或番茄）责编内投大礼包，主投书名《XXX》，笔名 XXX。”

脚本会在 `03_投稿大礼包/` 自动生成全套签约投稿材料：
- `01_完整内投总包_{书名}_大纲加前10章.docx`（一文到底精排 Word，责编一次点开即可审完全部大纲与正文）
- `02_作品大纲与卖点设定集_{书名}.docx`
- `03_黄金前三章_试读版_{书名}.docx`
- `04_前十章正文_完整试读版_{书名}.docx`
- `05_纯文本TXT合集/`（清除全部 Markdown 残符，直接粘贴阅文作家助手 / 番茄作家后台文本框）
- `06_责编内投邮件模板与实操清单.md`（自动填入实测存稿字数的高转化自荐信 + 防踩坑核对表）

---

## 独立命令行脚本速查

```bash
# 1. 初始化新书骨架（起点可设 3200-3600 字，番茄可设 2000-2500 字）
python -X utf8 skills/nf-init/scripts/init_novel_project.py \
  --dir "./my-novel" \
  --title "你的书名" \
  --author "你的笔名" \
  --platform "起点读书" \
  --genre "历史架空" \
  --pov "第一人称" \
  --min-chars 2500 --max-chars 3800 --golden-min 3200 --golden-max 3600

# 2. 正文字数、禁词、避讳、AI高频腔、标点与重复句自动体检（--fix-punct 自动归一化标点）
python -X utf8 skills/nf-review-deslop/scripts/check_chapters.py \
  --project "./my-novel" --chapters all --fix-punct

# 3. 跨章数值/资产总账自动复算与时间序校验
python -X utf8 skills/nf-review-deslop/scripts/check_ledger.py \
  --project "./my-novel"

# 4. 一键打包起点/番茄责编内投大礼包（Word + TXT + 自荐邮件）
python -X utf8 skills/nf-submit/scripts/build_submit_pack.py \
  --project "./my-novel" \
  --platform "起点读书" \
  --category "男频·历史（架空历史）" \
  --book-title "你的书名" \
  --author "你的笔名" \
  --sample-chapters 10 --golden-chapters 3
```

---

## 定制本书专属红线（`novel.config.json`）

参考 [`examples/novel.config.example.json`](examples/novel.config.example.json)，一本书的所有硬规则都集中在一个 JSON 文件里：
- **字数带**：自由切换起点节奏（3000–3600 字）或番茄竖屏快节奏（2000–2500 字）；
- **引号风格**：`curly`（中文弯引号 `“”`）或 `corner`（直角引号 `「」`），脚本自动防混用；
- **硬禁词与避讳**：自定义 `banned_patterns`（商标、废稿名、提前剧透词）与 `taboo_patterns`（国姓避讳、错用官称）；
- **去 AI 味预警词**：按个人文风自由增删 `style_warn_patterns`；
- **通用数值总账**：支持铜板/银两、元/万元、灵石、功勋、兵力等任意单位及换算进制。

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源，欢迎 Star、Fork、自由使用与二次开发。
