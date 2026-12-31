# -*- coding: utf-8 -*-
"""
Novel Forge - 通用长篇网文审校与去味体检脚本（零外部依赖）
用法示例:
  python -X utf8 check_chapters.py --project "./my-novel" --chapters all
  python -X utf8 check_chapters.py --chapter-dir "./my-novel/01_正文" --chapters 1-10 --fix-punct
"""
import argparse
import json
import pathlib
import re
import sys


DEFAULT_RULES = {
    "min_chars": 2500,
    "max_chars": 3800,
    "golden_min": 3200,
    "golden_max": 3600,
    "quote_style": "curly",  # curly: “” ‘’ ; corner: 「」 『』
    "forbid_markdown_bold": True,
    "banned_patterns": [],
    "taboo_patterns": [],
    "style_warn_patterns": [
        {"pattern": r"其实|说白了", "message": "解释腔高频词，建议删去或改具体动作"},
        {"pattern": r"猛地|骤然|蓦然", "message": "高频爆发副词，建议换为具体身体或器物动作"},
        {"pattern": r"下意识|不由得|空气仿佛凝固|话音刚落|与此同时", "message": "高频 AI 过渡/微动作套词"},
        {"pattern": r"眸色一暗|指节泛白|喉结轻滚", "message": "模板化套词，建议改具体物理反应"},
        {"pattern": r"与其说.{1,15}不如说|一方面.{1,20}另一方面|不可否认的是|某种程度上", "message": "公文辩证腔"},
    ],
}


def load_config(project_dir: pathlib.Path | None):
    rules = json.loads(json.dumps(DEFAULT_RULES, ensure_ascii=False))
    chapter_dir = None
    if project_dir:
        cfg_path = project_dir / "novel.config.json"
        if cfg_path.exists():
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            cdir = cfg.get("paths", {}).get("chapters_dir")
            if cdir:
                chapter_dir = project_dir / cdir
            for k, v in cfg.get("rules", {}).items():
                rules[k] = v
        else:
            for cand in ("01_正文", "01_v3.0正文", "正文", "chapters"):
                if (project_dir / cand).is_dir():
                    chapter_dir = project_dir / cand
                    break
    return rules, chapter_dir


def parse_chapter_num(filename: str) -> int:
    m = re.search(r"第(\d+)章", filename)
    if m:
        return int(m.group(1))
    m2 = re.search(r"(\d+)", filename)
    return int(m2.group(1)) if m2 else 0


def fix_punctuation_text(raw: str, quote_style: str) -> tuple[str, bool]:
    lines = raw.splitlines()
    out_lines = []
    for i, ln in enumerate(lines):
        s = ln.rstrip()
        if i == 0 and s.startswith("#"):
            out_lines.append(s)
            continue
        # 清理异常双连字符/畸形破折号（保留标准 —— 与独立省略号 ……）
        s = re.sub(r"(?<!-)\-\-(?!-)", "——", s)
        s = re.sub(r"——{2,}", "——", s)
        s = re.sub(r"\.{3,}", "……", s)
        # 修复明显标点粘连（如 ，。 或 。，）
        s = s.replace("，。", "。").replace("。，", "，").replace("，，", "，").replace("。。", "。")
        if quote_style == "curly":
            s = s.replace("「", "“").replace("」", "”").replace("『", "‘").replace("』", "’")
        elif quote_style == "corner":
            s = s.replace("“", "「").replace("”", "」").replace("‘", "『").replace("’", "』")
        out_lines.append(s)
    new_text = "\n".join(out_lines) + ("\n" if raw.endswith("\n") else "")
    return new_text, new_text != raw


def find_adjacent_repeats(body: str, min_len: int = 20) -> list[str]:
    sentences = [s.strip() for s in re.split(r"[。！？\n]+", body) if len(s.strip()) >= min_len]
    hits = []
    for i in range(len(sentences) - 1):
        a = re.sub(r"[\s，、；：“”‘’「」『』]", "", sentences[i])
        b = re.sub(r"[\s，、；：“”‘’「」『』]", "", sentences[i + 1])
        if len(a) >= min_len and a == b:
            hits.append(sentences[i][:30])
    return hits


def check_one(path: pathlib.Path, rules: dict, fix_punct: bool = False) -> tuple[bool, list[str], list[str], int, bool]:
    raw = path.read_text(encoding="utf-8")
    changed = False
    if fix_punct:
        raw2, changed = fix_punctuation_text(raw, rules.get("quote_style", "curly"))
        if changed:
            path.write_text(raw2, encoding="utf-8")
            raw = raw2

    stripped = raw.strip()
    if not stripped:
        return False, ["文件为空"], [], 0, changed

    lines = [ln.strip() for ln in stripped.splitlines() if ln.strip()]
    body = "\n".join(lines[1:]) if lines[0].startswith("#") else stripped
    clean_body = re.sub(r"[\s#*>`~_-]+", "", body)
    char_count = len(clean_body)

    errors, warns = [], []
    min_c = int(rules.get("min_chars", 2500))
    max_c = int(rules.get("max_chars", 3800))
    if char_count < min_c:
        errors.append(f"字数不足: {char_count}（红线 {min_c}-{max_c}）")
    elif char_count > max_c:
        errors.append(f"字数超标: {char_count}（红线 {min_c}-{max_c}）")

    # 装饰符与占位符检查
    if rules.get("forbid_markdown_bold", True) and re.search(r"\*\*[^*\n]+\*\*|(?<!\*)\*[^*\n]{1,30}\*(?!\*)", body):
        errors.append("正文残留 Markdown 粗体/斜体修饰符（** 或 *）")
    if re.search(r"(TODO|TBD|待补|占位符|\[待填\])", body):
        errors.append("正文残留未替换占位符（TODO/TBD/待补）")

    # 引号风格与配对
    qstyle = rules.get("quote_style", "curly")
    if qstyle == "curly":
        if re.search(r"[「」『』]", body):
            errors.append("出现直角引号「/」，请统一为中文双引号“/”")
        if body.count("“") != body.count("”"):
            errors.append(f"中文双引号不配对（开={body.count('“')}，闭={body.count('”')}）")
    elif qstyle == "corner":
        if re.search(r"[“”‘’]", body):
            errors.append("出现弯引号“/”，请统一为直角引号「/」")
        if body.count("「") != body.count("」"):
            errors.append(f"直角引号不配对（开={body.count('「')}，闭={body.count('」')}）")

    # 标点粘连
    if re.search(r"(，。|。，|，，|。。|！！|？？)", body):
        errors.append("存在异常标点粘连（如 ，。 / ！！ / ？？）")

    # 相邻重复句
    for rep in find_adjacent_repeats(body, min_len=20):
        errors.append(f"存在20字以上相邻重复句: '{rep}...'")

    # 自定义硬禁词与避讳词
    for bucket, label in [("banned_patterns", "硬禁词"), ("taboo_patterns", "避讳红线")]:
        for item in rules.get(bucket, []):
            pat = item["pattern"] if isinstance(item, dict) else str(item)
            msg = item.get("message", pat) if isinstance(item, dict) else pat
            m = re.search(pat, body)
            if m:
                snip = body[max(0, m.start() - 8):min(len(body), m.end() + 8)].replace("\n", " ")
                errors.append(f"{label}[{msg}] -> '...{snip}...'")

    # AI 味软提醒
    for item in rules.get("style_warn_patterns", []):
        pat = item["pattern"] if isinstance(item, dict) else str(item)
        msg = item.get("message", pat) if isinstance(item, dict) else pat
        matches = list(re.finditer(pat, body))
        if matches:
            sample = body[max(0, matches[0].start() - 8):min(len(body), matches[0].end() + 8)].replace("\n", " ")
            warns.append(f"去味提示[{msg}] 命中 {len(matches)} 处，例: '...{sample}...'")

    return len(errors) == 0, errors, warns, char_count, changed


def select_files(chapter_dir: pathlib.Path, spec: str) -> list[pathlib.Path]:
    all_files = sorted(chapter_dir.glob("*.md"), key=lambda p: (parse_chapter_num(p.name), p.name))
    all_files = [p for p in all_files if parse_chapter_num(p.name) > 0]
    if spec == "all":
        return all_files
    if "-" in spec:
        a, b = map(int, spec.split("-", 1))
        return [p for p in all_files if a <= parse_chapter_num(p.name) <= b]
    target = int(spec)
    return [p for p in all_files if parse_chapter_num(p.name) == target]


def main() -> int:
    parser = argparse.ArgumentParser(description="Novel Forge 通用章节审校脚本")
    parser.add_argument("--project", help="项目根目录（含 novel.config.json）")
    parser.add_argument("--chapter-dir", help="正文目录（可覆盖配置）")
    parser.add_argument("--chapters", default="all", help="检查范围：all | 1 | 1-10")
    parser.add_argument("--fix-punct", action="store_true", help="自动修复标点粘连与引号体例")
    parser.add_argument("--strict", action="store_true", help="严格模式：存在任何去味软提醒也返回失败")
    args = parser.parse_args()

    proj = pathlib.Path(args.project).resolve() if args.project else None
    rules, cfg_dir = load_config(proj)
    chapter_dir = pathlib.Path(args.chapter_dir).resolve() if args.chapter_dir else cfg_dir
    if not chapter_dir or not chapter_dir.is_dir():
        print("错误：未找到有效正文目录，请传 --project 或 --chapter-dir。")
        return 2

    files = select_files(chapter_dir, args.chapters)
    if not files:
        print(f"未在 {chapter_dir} 匹配到章节文件（范围: {args.chapters}）。")
        return 2

    passed, total_chars, total_warns, changed_cnt = 0, 0, 0, 0
    all_ok = True
    for f in files:
        ok, errs, warns, cnt, changed = check_one(f, rules, fix_punct=args.fix_punct)
        total_chars += cnt
        total_warns += len(warns)
        if changed:
            changed_cnt += 1
        if ok:
            passed += 1
            print(f"[OK] {f.name} ({cnt} 字)")
        else:
            all_ok = False
            print(f"[FAIL] {f.name} ({cnt} 字) | " + " ; ".join(errs))
        for w in warns:
            print(f"  [WARN] {w}")

    print(f"--- 汇总: {passed}/{len(files)} 章通过 | 累计有效字数: {total_chars} 字 | 去味提示: {total_warns} 条 | 标点修复文件: {changed_cnt} ---")
    if not all_ok or (args.strict and total_warns > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
