# -*- coding: utf-8 -*-
"""
Novel Forge - 通用网文责编内投大礼包一键打包脚本
自动生成：
  01_完整内投总包_{书名}_大纲加前N章.docx
  02_作品大纲与卖点设定集_{书名}.docx
  03_黄金前三章_试读版_{书名}.docx
  04_前N章正文_完整试读版_{书名}.docx
  05_纯文本TXT合集/ (大纲与设定.txt / 黄金前三章.txt / 前N章正文.txt)
  06_责编内投邮件模板与实操清单.md
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False


NAVY = RGBColor(0x12, 0x3A, 0x6B) if HAS_DOCX else None
DARK = RGBColor(0x22, 0x22, 0x22) if HAS_DOCX else None
MUTED = RGBColor(0x55, 0x55, 0x55) if HAS_DOCX else None


def clean_inline_md(text: str) -> str:
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def parse_ch_num(name: str) -> int:
    m = re.search(r"第(\d+)章", name)
    if m:
        return int(m.group(1))
    m2 = re.search(r"(\d+)", name)
    return int(m2.group(1)) if m2 else 0


def count_effective_chars(text: str) -> int:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    body = "\n".join(lines[1:]) if lines and lines[0].startswith("#") else text
    return len(re.sub(r"[\s#*>`~_-]+", "", body))


def read_chapter(path: pathlib.Path) -> tuple[str, list[str], int]:
    raw = path.read_text(encoding="utf-8").strip()
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if lines and lines[0].startswith("#"):
        title = lines[0].lstrip("#").strip()
        paras = [clean_inline_md(p) for p in lines[1:] if p.strip()]
    else:
        title = path.stem
        paras = [clean_inline_md(p) for p in lines if p.strip()]
    return title, paras, count_effective_chars(raw)


def set_run_font(run, font_name: str, size_pt: float, bold: bool = False, color=None):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), font_name)


def init_doc(header_text: str):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.4)
        sec.bottom_margin = Cm(2.4)
        sec.left_margin = Cm(2.6)
        sec.right_margin = Cm(2.6)
        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = hdr.add_run(header_text)
        set_run_font(r, "微软雅黑", 8.5, False, MUTED)
    return doc


def add_cover_block(doc, book_title: str, alt_title: str, author: str, platform: str, category: str, total_ch: int, total_chars: int, subtitle: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(36)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(f"《{book_title}》")
    set_run_font(r, "微软雅黑", 22, True, NAVY)

    if alt_title and alt_title != book_title:
        p_alt = doc.add_paragraph()
        p_alt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_alt.paragraph_format.space_after = Pt(8)
        r_alt = p_alt.add_run(f"（备选/强钩副书名：《{alt_title}》）")
        set_run_font(r_alt, "微软雅黑", 11, False, MUTED)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(18)
    r_sub = p_sub.add_run(subtitle)
    set_run_font(r_sub, "微软雅黑", 13, True, DARK)

    meta_lines = [
        f"作者笔名：{author}",
        f"目标平台与分类：{platform} ｜ {category}",
        f"当前存稿实况：已完成第 001–{total_ch:03d} 章，累计有效字数约 {total_chars:,} 字（全量审校通过）",
        f"文档整理日期：{datetime.date.today().isoformat()}",
    ]
    for ml in meta_lines:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.space_after = Pt(4)
        rm = pm.add_run(ml)
        set_run_font(rm, "宋体", 11, False, DARK)


def append_markdown_outline(doc, md_text: str):
    for raw_ln in md_text.splitlines():
        ln = raw_ln.strip()
        if not ln or ln == "---" or ln.startswith("| :---"):
            continue
        if ln.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(clean_inline_md(ln[2:]))
            set_run_font(r, "微软雅黑", 15, True, NAVY)
        elif ln.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(clean_inline_md(ln[3:]))
            set_run_font(r, "微软雅黑", 13, True, NAVY)
        elif ln.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(clean_inline_md(ln[4:]))
            set_run_font(r, "微软雅黑", 11.5, True, DARK)
        elif ln.startswith("|") and ln.endswith("|"):
            cells = [clean_inline_md(c) for c in ln.strip("|").split("|")]
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.4
            r = p.add_run(" ｜ ".join(cells))
            set_run_font(r, "宋体", 10.5, False, DARK)
        else:
            txt = clean_inline_md(re.sub(r"^[>\-*•]+\s*", "", ln))
            if not txt:
                continue
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(22)
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(txt)
            set_run_font(r, "宋体", 11, False, DARK)


def append_chapters_docx(doc, chapters_data: list[tuple[str, list[str], int]], page_break_first: bool = True):
    for idx, (title, paras, _) in enumerate(chapters_data):
        if page_break_first or idx > 0:
            doc.add_page_break()
        pt = doc.add_paragraph()
        pt.paragraph_format.space_before = Pt(6)
        pt.paragraph_format.space_after = Pt(12)
        rt = pt.add_run(title)
        set_run_font(rt, "微软雅黑", 14, True, NAVY)
        for para in paras:
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(24)
            p.paragraph_format.line_spacing = 1.55
            p.paragraph_format.space_after = Pt(5)
            r = p.add_run(para)
            set_run_font(r, "宋体", 12, False, DARK)


def render_plain_outline(md_text: str) -> str:
    out = []
    for raw_ln in md_text.splitlines():
        ln = raw_ln.strip()
        if not ln or ln.startswith("| :---"):
            continue
        if ln == "---":
            out.append("")
            continue
        if ln.startswith("|") and ln.endswith("|"):
            cells = [clean_inline_md(c) for c in ln.strip("|").split("|")]
            out.append(" ｜ ".join(cells))
            continue
        out.append(clean_inline_md(re.sub(r"^[#>\-*•]+\s*", "", ln)))
    return "\n".join(out).strip() + "\n"


def render_plain_chapters(chapters_data: list[tuple[str, list[str], int]]) -> str:
    blocks = []
    for title, paras, _ in chapters_data:
        body = "\n\n".join("　　" + p for p in paras)
        blocks.append(f"{title}\n\n{body}")
    return "\n\n\n".join(blocks) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Novel Forge 通用责编内投大礼包打包脚本")
    parser.add_argument("--project", help="项目根目录（含 novel.config.json）")
    parser.add_argument("--chapter-dir", help="正文目录（可覆盖配置）")
    parser.add_argument("--outline", help="大纲 Markdown 文件路径（可覆盖配置）")
    parser.add_argument("--out-dir", help="输出目录（默认 <项目根>/03_投稿大礼包）")
    parser.add_argument("--book-title", help="主投书名")
    parser.add_argument("--alt-title", default="", help="备选书名")
    parser.add_argument("--author", help="作者笔名")
    parser.add_argument("--platform", default="起点读书", help="目标平台")
    parser.add_argument("--category", default="男频·历史（架空历史）", help="目标频道与分类")
    parser.add_argument("--golden-chapters", type=int, default=3, help="黄金试读章数（默认 3）")
    parser.add_argument("--sample-chapters", type=int, default=10, help="完整试读章数（默认 10）")
    args = parser.parse_args()

    cfg = {}
    proj = pathlib.Path(args.project).resolve() if args.project else None
    if proj and (proj / "novel.config.json").exists():
        cfg = json.loads((proj / "novel.config.json").read_text(encoding="utf-8"))

    book_title = args.book_title or cfg.get("book", {}).get("title") or "未命名作品"
    alt_title = args.alt_title or cfg.get("book", {}).get("alt_title", "")
    author = args.author or cfg.get("book", {}).get("author") or "作者笔名"
    platform = args.platform or cfg.get("book", {}).get("platform") or "起点读书"

    cdir = pathlib.Path(args.chapter_dir).resolve() if args.chapter_dir else (
        proj / cfg.get("paths", {}).get("chapters_dir", "01_正文") if proj else None
    )
    outline_path = pathlib.Path(args.outline).resolve() if args.outline else (
        proj / cfg.get("paths", {}).get("outline_file", "00_总纲与细纲/01_终极总纲.md") if proj else None
    )
    out_dir = pathlib.Path(args.out_dir).resolve() if args.out_dir else (
        proj / cfg.get("paths", {}).get("submit_dir", "03_投稿大礼包") if proj else pathlib.Path("./03_投稿大礼包").resolve()
    )

    if not cdir or not cdir.is_dir():
        print("错误：未找到有效正文目录。")
        return 2
    if not outline_path or not outline_path.exists():
        print(f"错误：未找到大纲文件: {outline_path}")
        return 2

    all_files = sorted([p for p in cdir.glob("*.md") if parse_ch_num(p.name) > 0], key=lambda p: parse_ch_num(p.name))
    if not all_files:
        print(f"错误：{cdir} 中未找到章节文件。")
        return 2

    total_ch = len(all_files)
    total_chars = sum(count_effective_chars(p.read_text(encoding="utf-8")) for p in all_files)

    sample_n = min(args.sample_chapters, total_ch)
    golden_n = min(args.golden_chapters, total_ch)
    sample_data = [read_chapter(p) for p in all_files[:sample_n]]
    golden_data = sample_data[:golden_n]
    sample_chars = sum(x[2] for x in sample_data)
    golden_chars = sum(x[2] for x in golden_data)

    outline_md = outline_path.read_text(encoding="utf-8")
    safe_title = re.sub(r'[\\/:*?"<>|]', "", book_title)

    out_dir.mkdir(parents=True, exist_ok=True)
    txt_dir = out_dir / "05_纯文本TXT合集"
    txt_dir.mkdir(parents=True, exist_ok=True)

    # 1. 生成纯文本 TXT 合集（适配网页文本框）
    (txt_dir / f"大纲与设定_{safe_title}.txt").write_text(render_plain_outline(outline_md), encoding="utf-8")
    (txt_dir / f"黄金前{golden_n}章_{safe_title}.txt").write_text(render_plain_chapters(golden_data), encoding="utf-8")
    (txt_dir / f"前{sample_n}章正文_{safe_title}.txt").write_text(render_plain_chapters(sample_data), encoding="utf-8")

    # 2. 生成精排 Word（若 python-docx 可用）
    docx_files = []
    if HAS_DOCX:
        hdr = f"《{book_title}》｜{author}｜{platform}责编内投稿"

        # 01 完整总包
        d1 = init_doc(hdr)
        add_cover_block(d1, book_title, alt_title, author, platform, args.category, total_ch, total_chars, f"责编内投完整总包（大纲设定 + 前 {sample_n} 章试读正文）")
        d1.add_page_break()
        append_markdown_outline(d1, outline_md)
        append_chapters_docx(d1, sample_data, page_break_first=True)
        p1 = out_dir / f"01_完整内投总包_{safe_title}_大纲加前{sample_n}章.docx"
        d1.save(p1)
        docx_files.append(p1.name)

        # 02 独立大纲
        d2 = init_doc(hdr)
        add_cover_block(d2, book_title, alt_title, author, platform, args.category, total_ch, total_chars, "作品大纲与核心卖点设定集")
        d2.add_page_break()
        append_markdown_outline(d2, outline_md)
        p2 = out_dir / f"02_作品大纲与卖点设定集_{safe_title}.docx"
        d2.save(p2)
        docx_files.append(p2.name)

        # 03 黄金前 N 章
        d3 = init_doc(hdr)
        add_cover_block(d3, book_title, alt_title, author, platform, args.category, total_ch, total_chars, f"黄金前 {golden_n} 章试读正文（实测 {golden_chars:,} 字）")
        append_chapters_docx(d3, golden_data, page_break_first=True)
        p3 = out_dir / f"03_黄金前{golden_n}章_试读版_{safe_title}.docx"
        d3.save(p3)
        docx_files.append(p3.name)

        # 04 前 M 章完整试读
        d4 = init_doc(hdr)
        add_cover_block(d4, book_title, alt_title, author, platform, args.category, total_ch, total_chars, f"前 {sample_n} 章完整试读正文（实测 {sample_chars:,} 字）")
        append_chapters_docx(d4, sample_data, page_break_first=True)
        p4 = out_dir / f"04_前{sample_n}章正文_完整试读版_{safe_title}.docx"
        d4.save(p4)
        docx_files.append(p4.name)

    # 3. 生成责编内投邮件模板与实操清单
    alt_note = f"（备选副名：《{alt_title}》）" if alt_title and alt_title != book_title else ""
    mail_md = f"""# 《{book_title}》{platform}责编内投邮件模板与投稿实操清单

> 生成日期：{datetime.date.today().isoformat()}｜实测全书存稿：**第 001–{total_ch:03d} 章（共 {total_chars:,} 字）**｜黄金前 {golden_n} 章：**{golden_chars:,} 字**｜前 {sample_n} 章：**{sample_chars:,} 字**

---

## 一、推荐邮件标题（直接复制，勿只写“投稿”）

```text
《{book_title}》 - {args.category}内投 - 作者：{author}（已存稿{total_chars // 10000}万+字）
```

---

## 二、高转化责编自荐信正文（约 260 字，请补全 QQ 号）

```text
编辑老师您好：

向您自荐一部{args.category}长篇新书《{book_title}》{alt_note}，作者笔名：{author}。

【存稿与更新保障】
本书目前已完成全量审校存稿 {total_ch} 章、合计约 {total_chars:,} 字，大纲与后续细纲已全部定锚，上架前可稳保日更 4,000–6,000 字不断更。

【核心看点】
（请从《02_作品大纲与卖点设定集》提炼 2–3 句最有冲击力的核心梗、主角反差与金手指亮点填入此处）

【附件清单】
1. 《01_完整内投总包_{safe_title}_大纲加前{sample_n}章.docx》（若习惯分开阅读，亦可查看独立大纲与黄金前{golden_n}章试读版）

期待您的宝贵意见与指点，辛苦审稿！

作者笔名：{author}
联系 QQ：【请填入您的常用QQ号】
联系邮箱：【请填入您的常用邮箱】
```

---

## 三、投稿渠道与避坑清单（发送前 60 秒核对）

1. **首选官方直投通道**：登录**阅文作家专区 / 起点作家助手 APP**（或对应平台作家后台），在「新书内投 / 指定编辑投稿」入口提交，或前往编辑最新公开声明处核对收稿邮箱，**不要轻信网上过期的非官方邮箱**。
2. **附件选法**：
   - 若走邮箱内投：优先发 `01_完整内投总包`（单文件最省编辑时间），或发 `02_作品大纲` + `03_黄金前{golden_n}章`（双附件）；
   - 若走网页表单粘贴：直接打开 `05_纯文本TXT合集/` 复制粘贴，零格式乱码。
3. **严禁一稿多投**：同一周期内切勿把同一稿件群发给多位编辑，通常审稿周期为 3–14 个工作日，超时未回再调整转投或直发公库。
4. **发送前核对 4 项**：
   - [ ] 笔名与平台注册笔名完全一致；
   - [ ] 已将模板中的 `【请填入您的常用QQ号】` 替换为真实联系方式；
   - [ ] 已双击打开 `.docx` 抽查排版与段落无异常；
   - [ ] 签约前勿在多个平台同时勾选独家协议。
"""
    (out_dir / "06_责编内投邮件模板与实操清单.md").write_text(mail_md, encoding="utf-8")

    print("=== Novel Forge 投稿大礼包打包完成 ===")
    print(f"输出目录：{out_dir}")
    print(f"全书实测：{total_ch} 章 / {total_chars:,} 字 | 黄金前{golden_n}章：{golden_chars:,} 字 | 前{sample_n}章：{sample_chars:,} 字")
    print(f"Word 生成状态：{'成功 (' + str(len(docx_files)) + ' 份)' if HAS_DOCX else '未安装 python-docx，已生成纯文本 TXT 与邮件模板'}")
    for fn in docx_files:
        print("  [DOCX]", fn)
    return 0


if __name__ == "__main__":
    sys.exit(main())
