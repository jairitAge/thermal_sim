#!/usr/bin/env python3
"""
将 inputs_3d 中 3D 叠层与仓库根目录 3d_logic.flp（24mm×30mm）对齐：
  - inputs_3d/3d_logic.flp -> 符号链接到 ../../3d_logic.flp
  - 更新 TIM、在 TSV/各 DRAM flp 底部增加填充块使外轮廓与 logic 一致
  - 重写 3d_architecture.ptrace：根 logic 块名/功率 + 原 DRAM 段 + 各层填充块 0 功率

在修改根目录 3d_logic.flp 或需刷新 ptrace 时运行：
  python3 sync_3d_inputs_for_root_logic.py
"""
from __future__ import annotations

import os
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
INPUTS_3D = SCRIPT_DIR / "inputs_3d"
ROOT_LOGIC = REPO_ROOT / "3d_logic.flp"
LINK_PATH = INPUTS_3D / "3d_logic.flp"
OLD_PTRACE = INPUTS_3D / "3d_architecture.ptrace"


def logic_names_and_powers() -> tuple[list[str], list[float]]:
    pe_x, pe_y = 64, 32
    utilization = 1.25
    mac_power = 320
    reg_power = 273.69 + 202.50 + 143.44
    buffer_power = 89.13
    compute_peak_power = utilization * pe_x * pe_y * (mac_power + reg_power) / 1e6
    buffer_peak_power = utilization * pe_x * pe_y * buffer_power / 1e6
    pe_power = compute_peak_power * 1
    sram_power = buffer_peak_power * 1 / 2

    names: list[str] = []
    for line in ROOT_LOGIC.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        names.append(line.split()[0])

    def power_for(name: str) -> float:
        if name.endswith("_pe"):
            return pe_power
        if "_buffer_" in name:
            return sram_power
        if name.endswith("_comm"):
            return 0.0
        raise SystemExit(f"未知 logic 块名: {name}")

    powers = [power_for(n) for n in names]
    return names, powers


def symlink_logic() -> None:
    if not ROOT_LOGIC.is_file():
        raise SystemExit(f"找不到根目录 logic: {ROOT_LOGIC}")
    if LINK_PATH.is_symlink() or LINK_PATH.exists():
        if LINK_PATH.is_symlink():
            LINK_PATH.unlink()
        else:
            LINK_PATH.unlink()
    target = os.path.relpath(ROOT_LOGIC, INPUTS_3D)
    LINK_PATH.symlink_to(target)
    print(f"已链接 {LINK_PATH} -> {target}")


def ensure_tim() -> None:
    p = INPUTS_3D / "3d_TIM.flp"
    p.write_text("TIM 0.024 0.03 0 0\n")
    print(f"已写入 {p}")


def ensure_pad_in_flp(path: Path, pad_name: str) -> None:
    text = path.read_text()
    if pad_name in text:
        print(f"跳过（已有 {pad_name}）: {path.name}")
        return
    # 底边填充：与 logic 同宽，高度 6mm，置于 y=24mm 处，使总高 30mm
    line = f"{pad_name} 0.024 0.006 0 0.024\n"
    path.write_text(text.rstrip() + "\n" + line)
    print(f"已增加填充块 {pad_name}: {path}")


def merge_ptrace(logic_names: list[str], logic_powers: list[float]) -> None:
    bak = INPUTS_3D / "3d_architecture.ptrace.steady204.bak"
    cur_lines = (
        OLD_PTRACE.read_text().strip().splitlines()
        if OLD_PTRACE.exists()
        else []
    )
    if len(cur_lines) >= 2:
        cur_names = cur_lines[0].split()
        if len(cur_names) == 436:
            cur_pow = cur_lines[1].split()
            new_line1 = logic_names + cur_names[288:]
            new_line2 = [str(p) for p in logic_powers] + cur_pow[288:]
            OLD_PTRACE.write_text(
                " ".join(new_line1) + "\n" + " ".join(new_line2) + "\n"
            )
            print(f"已更新 {OLD_PTRACE} 中前 288 个 logic 单元")
            return

    src_lines = None
    if bak.exists():
        src_lines = bak.read_text().strip().splitlines()
    elif len(cur_lines) >= 2 and len(cur_lines[0].split()) == 204:
        import shutil

        shutil.copy(OLD_PTRACE, bak)
        print(f"已备份 steady 版 ptrace -> {bak}")
        src_lines = cur_lines
    else:
        raise SystemExit(
            "缺少 204 单元的 steady 模板：请放入 "
            f"{bak}，或恢复 inputs_3d 中两行的 steady ptrace 后再运行"
        )

    old_lines = src_lines
    old_names = old_lines[0].split()
    old_powers = old_lines[1].split()
    if len(old_names) != len(old_powers):
        raise SystemExit("模板 ptrace 行列数不一致")
    # 原 steady：前 60 为 logic，其余为 DRAM（12 core × 3 × 4 layer）
    n_old_logic = 60
    dram_names = old_names[n_old_logic:]
    dram_powers = old_powers[n_old_logic:]
    if len(dram_names) != 144 or len(dram_powers) != 144:
        raise SystemExit(f"DRAM 段长度异常: {len(dram_names)}")

    # 每 36 块为一层 DRAM，其后接 fp_pad_dram{k}
    new_dram_names: list[str] = []
    new_dram_powers: list[str] = []
    for layer in range(4):
        start = layer * 36
        chunk_n = dram_names[start : start + 36]
        chunk_p = dram_powers[start : start + 36]
        new_dram_names.extend(chunk_n)
        new_dram_names.append(f"fp_pad_dram{layer}")
        new_dram_powers.extend(chunk_p)
        new_dram_powers.append("0.0")

    all_names = logic_names + new_dram_names
    all_powers = [str(p) for p in logic_powers] + new_dram_powers
    if len(all_names) != len(all_powers):
        raise SystemExit("合并后 ptrace 长度不一致")

    OLD_PTRACE.write_text(" ".join(all_names) + "\n" + " ".join(all_powers) + "\n")
    print(
        f"已写入 {OLD_PTRACE}（logic {len(logic_names)} + dram {len(new_dram_names)}）"
    )


def main() -> None:
    logic_names, logic_powers = logic_names_and_powers()
    if len(logic_names) != 288:
        print(f"警告: 根 3d_logic.flp 共 {len(logic_names)} 块，预期 288（6×12×4）")

    symlink_logic()
    ensure_tim()
    ensure_pad_in_flp(INPUTS_3D / "3d_TSV.flp", "fp_pad_tsv")
    for i in range(4):
        ensure_pad_in_flp(INPUTS_3D / f"3d_dram_{i}.flp", f"fp_pad_dram{i}")

    merge_ptrace(logic_names, logic_powers)
    print("完成。请运行: bash run.sh 3d")


if __name__ == "__main__":
    main()
