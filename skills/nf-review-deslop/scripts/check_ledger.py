# -*- coding: utf-8 -*-
"""
Novel Forge - 通用跨章数值/资产/资源总账自动复算校验脚本（零外部依赖）
兼容 Novel Forge 标准账本格式（chapter/start/end/delta）及历史项目账本格式（new_chapter/start_wen/end_wen/delta_wen）。
用法:
  python -X utf8 check_ledger.py --project "./my-novel"
  python -X utf8 check_ledger.py --ledger "./my-novel/00_总纲与细纲/03_统一数值总账.json"
"""
import argparse
import json
import pathlib
import sys


def resolve_ledger(project: pathlib.Path | None, ledger_arg: str | None) -> pathlib.Path | None:
    if ledger_arg:
        return pathlib.Path(ledger_arg).resolve()
    if not project:
        return None
    cfg_path = project / "novel.config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        if not cfg.get("ledger", {}).get("enabled", True):
            return None
        lf = cfg.get("paths", {}).get("ledger_file")
        if lf:
            return (project / lf).resolve()
    for p in project.rglob("*总账*.json"):
        return p.resolve()
    return None


def get_num_field(rec: dict, keys: tuple[str, ...]):
    for k in keys:
        if k in rec:
            return rec[k]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Novel Forge 通用跨章数值总账校验脚本")
    parser.add_argument("--project", help="项目根目录")
    parser.add_argument("--ledger", help="账本 JSON 绝对路径（可覆盖配置）")
    args = parser.parse_args()

    proj = pathlib.Path(args.project).resolve() if args.project else None
    lpath = resolve_ledger(proj, args.ledger)
    if not lpath:
        print("提示：当前项目未启用数值总账或未找到账本 JSON，跳过对账。")
        return 0
    if not lpath.exists():
        print(f"错误：账本文件不存在: {lpath}")
        return 2

    data = json.loads(lpath.read_text(encoding="utf-8"))
    chapters = data.get("chapters", [])
    if not chapters:
        print("错误：账本 chapters 列表为空。")
        return 1

    unit = data.get("unit", "单位")
    errors = []
    prev_end = None
    prev_date = None

    for idx, rec in enumerate(chapters, 1):
        ch = get_num_field(rec, ("chapter", "new_chapter"))
        if ch != idx:
            errors.append(f"章号顺序错位：第 {idx} 条记录章号为 {ch}")
        start_v = get_num_field(rec, ("start", "start_wen"))
        end_v = get_num_field(rec, ("end", "end_wen"))
        if not isinstance(start_v, (int, float)) or not isinstance(end_v, (int, float)):
            errors.append(f"第{ch:03d}章期初/期末非数字: start={start_v}, end={end_v}")
            continue
        items = rec.get("items", [])
        delta_sum = 0
        for it in items:
            dv = get_num_field(it, ("delta", "delta_wen"))
            if not isinstance(dv, (int, float)):
                errors.append(f"第{ch:03d}章流水项数值非法: {it}")
            else:
                delta_sum += dv
        if start_v + delta_sum != end_v:
            errors.append(f"第{ch:03d}章算术不闭合: {start_v} + ({delta_sum:+}) = {start_v + delta_sum} != 期末 {end_v}")
        if prev_end is not None and start_v != prev_end:
            errors.append(f"跨章断账: 第{ch-1:03d}章期末 {prev_end} != 第{ch:03d}章期初 {start_v}")
        sd = tuple(rec.get("sort_date", []))
        if prev_date is not None and sd and sd < prev_date:
            errors.append(f"时间锚点倒退: 第{ch:03d}章 {sd} < 上章 {prev_date}")
        if sd:
            prev_date = sd
        prev_end = end_v

    print(f"=== Novel Forge 数值总账校验报告 ({lpath.name}) ===")
    print(f"校验章数：{len(chapters)} 章 | 最新期末结余：{prev_end} {unit}")
    if errors:
        print(f"发现 {len(errors)} 处异常：")
        for e in errors:
            print("  [FAIL]", e)
        return 1
    print("结论：全部逐章算术、跨章连续性与时间序校验通过（0 项失败）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
