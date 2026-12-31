# -*- coding: utf-8 -*-
"""
Novel Forge - 通用长篇网文项目初始化脚手架
用法示例:
  python -X utf8 init_novel_project.py --dir "./my-novel" --title "书名" --author "笔名" --platform "起点读书" --genre "历史架空"
"""
import argparse
import datetime
import json
import pathlib
import sys


def write_if_missing(path: pathlib.Path, content: str, force: bool = False) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not force:
        return f"跳过(已存在): {path}"
    path.write_text(content, encoding="utf-8")
    return f"已生成: {path}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Novel Forge 通用长篇网文项目初始化")
    parser.add_argument("--dir", required=True, help="小说项目根目录")
    parser.add_argument("--title", required=True, help="主书名")
    parser.add_argument("--alt-title", default="", help="备选书名（可选）")
    parser.add_argument("--author", default="作者笔名", help="笔名")
    parser.add_argument("--platform", default="起点读书", help="目标平台（起点读书/番茄小说/双平台等）")
    parser.add_argument("--genre", default="历史架空", help="题材定位")
    parser.add_argument("--pov", default="第一人称", help="叙事人称（第一人称/第三人称）")
    parser.add_argument("--min-chars", type=int, default=2500, help="单章最低有效字数红线")
    parser.add_argument("--max-chars", type=int, default=3800, help="单章最高有效字数红线")
    parser.add_argument("--golden-min", type=int, default=3200, help="黄金字数带下限")
    parser.add_argument("--golden-max", type=int, default=3600, help="黄金字数带上限")
    parser.add_argument("--quote-style", choices=["curly", "corner"], default="curly", help="引号风格：curly(“”) 或 corner(「」)")
    parser.add_argument("--currency-unit", default="文", help="数值总账基础单位（如 文/元/灵石/积分）")
    parser.add_argument("--major-unit", default="两", help="大单位（无则留空）")
    parser.add_argument("--major-ratio", type=int, default=1000, help="1大单位等于多少基础单位")
    parser.add_argument("--initial-value", type=int, default=0, help="开局初始数值")
    parser.add_argument("--enable-ledger", action="store_true", default=True, help="是否启用数值总账")
    parser.add_argument("--config-only", action="store_true", help="仅生成 novel.config.json，不创建示例模板目录")
    parser.add_argument("--chapter-dir", default="01_正文", help="正文相对目录名")
    parser.add_argument("--outline-file", default="00_总纲与细纲/01_终极总纲.md", help="总纲相对路径")
    parser.add_argument("--detail-outline-file", default="00_总纲与细纲/02_统一执行细纲.md", help="执行细纲相对路径")
    parser.add_argument("--ledger-file", default="00_总纲与细纲/03_统一数值总账.json", help="数值总账相对路径")
    args = parser.parse_args()

    root = pathlib.Path(args.dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()

    config = {
        "schema_version": "1.0",
        "book": {
            "title": args.title,
            "alt_title": args.alt_title,
            "author": args.author,
            "platform": args.platform,
            "genre": args.genre,
            "pov": args.pov,
            "created_at": today,
        },
        "paths": {
            "chapters_dir": args.chapter_dir,
            "outline_file": args.outline_file,
            "detail_outline_file": args.detail_outline_file,
            "ledger_file": args.ledger_file,
            "handoff_overview": "00_项目交接总览.md",
            "handoff_prompt": "00_新对话开局接力提示词.md",
            "submit_dir": "03_投稿大礼包",
        },
        "rules": {
            "batch_size": 2,
            "min_chars": args.min_chars,
            "max_chars": args.max_chars,
            "golden_min": args.golden_min,
            "golden_max": args.golden_max,
            "quote_style": args.quote_style,
            "forbid_markdown_bold": True,
            "banned_patterns": [],
            "taboo_patterns": [],
            "style_warn_patterns": [
                {"pattern": "其实|说白了", "message": "解释腔高频词，建议删去或改为角色行动体现"},
                {"pattern": "猛地|骤然|蓦然", "message": "高频爆发副词，建议换为具体身体或器物动作"},
                {"pattern": "下意识|不由得|空气仿佛凝固|话音刚落|与此同时", "message": "高频 AI 过渡/微动作套词"},
                {"pattern": "眸色一暗|指节泛白|喉结轻滚", "message": "模板化网文套词，建议改具体物理反应"},
                {"pattern": "与其说.{1,15}不如说|一方面.{1,20}另一方面|不可否认的是|某种程度上", "message": "公文辩证腔，请改回人物口语盘算"}
            ],
            "custom_scripts": [],
        },
        "ledger": {
            "enabled": bool(args.enable_ledger),
            "unit": args.currency_unit,
            "major_unit": args.major_unit,
            "major_ratio": args.major_ratio,
        },
    }

    logs = []
    logs.append(write_if_missing(root / "novel.config.json", json.dumps(config, ensure_ascii=False, indent=2) + "\n"))

    if not args.config_only:
        for sub in [args.chapter_dir, "00_总纲与细纲", "02_封面与发布", "03_投稿大礼包"]:
            (root / sub).mkdir(parents=True, exist_ok=True)

        outline_tpl = f"""# 《{args.title}》终极总纲

> 创建日期：{today}｜笔名：{args.author}｜目标平台：{args.platform}｜题材：{args.genre}｜视角：{args.pov}

## 一、核心卖点与一句话简介
- **核心梗**：（用一句话说清主角身份、绝境、金手指反差与终极目标）
- **作品简介**（200–450 字，直抛钩子与反差）：
  > （在此填写简介）

## 二、世界观与核心矛盾
- **时代与势力格局**：
- **核心压迫与上升阶梯**：

## 三、主角与核心人物档案
- **主角**：（姓名、性格反差、生存底线、核心执念）
- **核心盟友/配角**：
- **层级反派链**：第一卷反派 → 第二卷反派 → 中后期大反派

## 四、金手指规则与代价边界
- **核心机制**：
- **明确边界与代价**（防写崩）：

## 五、全书分卷大纲
- **第一卷（第 001–020 章）**：
- **第二卷（第 021–050 章）**：
- **第三卷（第 051–090 章）**：

## 六、创作红线与避讳铁律
- 避讳字/称谓/礼法：
- 严禁提前泄露的暗线：
"""
        logs.append(write_if_missing(root / args.outline_file, outline_tpl))

        detail_tpl = f"""# 《{args.title}》统一执行细纲

> 续写唯一执行基准：写前必核对本章时间锚点、数值流水与四拍节奏。

### 第001章 《开篇标题》（第一卷）
- **时间锚点**：第 1 日
- **数值账本**：期初 `{args.initial_value} {args.currency_unit}` → 无变动 → **期末 `{args.initial_value} {args.currency_unit}`**
- **核心目标与冲突**：
- **四拍推进**：
  1. 开篇危机（前 300 字立处境与赌注）
  2. 阻滞与反咬
  3. 破局或初露底牌
  4. 章尾强钩子
"""
        logs.append(write_if_missing(root / args.detail_outline_file, detail_tpl))

        ledger_tpl = {
            "book": args.title,
            "unit": args.currency_unit,
            "major_unit": args.major_unit,
            "major_ratio": args.major_ratio,
            "chapters": [
                {
                    "chapter": 1,
                    "volume": "第一卷",
                    "title": "开篇标题",
                    "time_anchor": "第1日",
                    "sort_date": [1, 1, 1],
                    "start": args.initial_value,
                    "items": [],
                    "end": args.initial_value,
                }
            ],
        }
        logs.append(write_if_missing(root / args.ledger_file, json.dumps(ledger_tpl, ensure_ascii=False, indent=2) + "\n"))

        overview_tpl = f"""# 《{args.title}》项目交接总览

> 最近更新：{today}｜当前进度：0 章（待开写第 001 章）｜当前结余：`{args.initial_value} {args.currency_unit}`

## 一、核心文件路径
- 规则配置：`novel.config.json`
- 终极总纲：`{args.outline_file}`
- 统一执行细纲：`{args.detail_outline_file}`
- 统一数值总账：`{args.ledger_file}`
- 正文目录：`{args.chapter_dir}/`

## 二、已落锚硬设定速查
- （随章节推进逐批补充，永不失忆）
"""
        logs.append(write_if_missing(root / "00_项目交接总览.md", overview_tpl))

        handoff_tpl = f"""# 《{args.title}》新对话开局接力提示词

```markdown
你是我的网文创作搭档，接下来和我一起推进长篇小说《{args.title}》（笔名：{args.author}，目标平台：{args.platform}，题材：{args.genre}）。

### 一、开局必读
1. 读取本地主工作区 `{root}` 下的 `novel.config.json`、`{args.outline_file}`、`{args.detail_outline_file}` 与 `{args.ledger_file}`；
2. 读取 `{args.chapter_dir}/` 中最近 2 章正文对齐语感与悬念；
3. 严守 `novel.config.json` 中定义的字数红线（{args.min_chars}–{args.max_chars} 字，黄金带 {args.golden_min}–{args.golden_max} 字）、{args.pov}限知视角、标点与禁词规则。

### 二、当前进度与下一步
- 当前已完成：0 章；
- 下一步：先完善终极总纲与前 10 章细纲，确认后开写第 001–002 章，并完整走完「三视角对抗审稿 → 修订 → 三层去AI味 → 通用脚本 0 警报全绿」闭环。

### 三、自动接力铁律
单个对话窗口累计最多写 4 章（建议每次连写 2 章 × 2 批）。每次完成一批章节、写满 4 章或对话结束前，原地刷新 `00_项目交接总览.md` 与 `00_新对话开局接力提示词.md`，并在回复末尾附上一份单个代码块包裹的最新版新对话接力提示词，提醒新建空白对话窗口继续。
```
"""
        logs.append(write_if_missing(root / "00_新对话开局接力提示词.md", handoff_tpl))

    print("=== Novel Forge 项目初始化完成 ===")
    for line in logs:
        print(" -", line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
