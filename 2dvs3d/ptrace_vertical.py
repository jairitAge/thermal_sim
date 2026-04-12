#!/usr/bin/env python3
"""
ptrace 横向 <-> 竖向互转，便于逐块对照修改。

横向（HotSpot 常用，2 行）:
  第 1 行: 所有单元名，空格分隔
  第 2 行: 与上一一对应的功率（稳态一行；若有多行则为多时刻瞬态）

竖向（每行一对，便于编辑）:
  单元名 <空白> 功率
  空行、以 # 开头的行会忽略

用法:
  python3 ptrace_vertical.py to-vertical  <输入.ptrace> <输出.txt>
  python3 ptrace_vertical.py to-horizontal <输入.txt>   <输出.ptrace>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def read_horizontal(path: Path) -> tuple[list[str], list[list[str]]]:
    lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
    if len(lines) < 2:
        sys.exit("横向 ptrace 至少需要 2 行（单元名 + 至少一行功率）")
    names = lines[0].split()
    n = len(names)
    power_rows: list[list[str]] = []
    for li, ln in enumerate(lines[1:], start=2):
        row = ln.split()
        if len(row) != n:
            sys.exit(
                f"第 {li} 行字段数 {len(row)} 与第 1 行单元数 {n} 不一致"
            )
        power_rows.append(row)
    return names, power_rows


def write_horizontal(path: Path, names: list[str], power_rows: list[list[str]]) -> None:
    out_lines = [" ".join(names)]
    out_lines.extend(" ".join(row) for row in power_rows)
    path.write_text("\n".join(out_lines) + "\n")


def write_vertical(path: Path, names: list[str], power_rows: list[list[str]]) -> None:
    """
    单列功率：每行 name + 空格 + p
    多行功率（瞬态）：每行 name + 多列 p0 p1 p2 ...
    """
    lines: list[str] = []
    num_t = len(power_rows)
    if num_t == 1:
        for name, p in zip(names, power_rows[0]):
            lines.append(f"{name} {p}")
    else:
        lines.append(
            "# " + "name " + " ".join(f"t{i}" for i in range(num_t))
        )
        for j, name in enumerate(names):
            row = [name] + [power_rows[t][j] for t in range(num_t)]
            lines.append(" ".join(row))
    path.write_text("\n".join(lines) + "\n")


def read_vertical(path: Path) -> tuple[list[str], list[list[str]]]:
    """竖向 -> names + power_rows（与 read_horizontal 输出结构一致）"""
    raw_lines: list[str] = []
    for ln in path.read_text().splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        raw_lines.append(s)

    if not raw_lines:
        sys.exit("竖向文件没有有效数据行")

    first = raw_lines[0].split()
    if len(first) == 2:
        # 每行: name p
        names: list[str] = []
        powers: list[str] = []
        for i, line in enumerate(raw_lines):
            parts = line.split()
            if len(parts) != 2:
                sys.exit(f"期望每行两列 (name power)，第 {i+1} 行: {line!r}")
            names.append(parts[0])
            powers.append(parts[1])
        return names, [powers]
    # 多列: name t0 t1 ...
    names = []
    unit_powers: list[list[str]] = []
    for i, line in enumerate(raw_lines):
        parts = line.split()
        if len(parts) < 2:
            sys.exit(f"每行至少 2 列: {line!r}")
        names.append(parts[0])
        unit_powers.append(parts[1:])
    num_t = len(unit_powers[0])
    for i, up in enumerate(unit_powers):
        if len(up) != num_t:
            sys.exit(f"第 {i+1} 行功率列数与其它行不一致")
    power_rows = [
        [unit_powers[j][t] for j in range(len(names))] for t in range(num_t)
    ]
    return names, power_rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="ptrace 横向/竖向互转")
    sub = p.add_subparsers(dest="cmd", required=True)

    pv = sub.add_parser("to-vertical", help="横向 -> 竖向")
    pv.add_argument("input", type=Path)
    pv.add_argument("output", type=Path)

    ph = sub.add_parser("to-horizontal", help="竖向 -> 横向")
    ph.add_argument("input", type=Path)
    ph.add_argument("output", type=Path)

    args = p.parse_args()

    if args.cmd == "to-vertical":
        names, power_rows = read_horizontal(args.input)
        write_vertical(args.output, names, power_rows)
        print(f"已写入 {args.output}（{len(names)} 个单元）")
    else:
        names, power_rows = read_vertical(args.input)
        write_horizontal(args.output, names, power_rows)
        print(
            f"已写入 {args.output}（{len(names)} 个单元，{len(power_rows)} 行功率）"
        )
