#!/usr/bin/env python3
"""
根据仓库根目录 3d_logic.flp 重写 2dvs3d/power.ptrace，功率与 run_2d.py __main__ 中参数一致。
在修改 thermal_sim/3d_logic.flp 后于 2dvs3d 下执行: python3 sync_power_ptrace_2d.py
"""
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
FLP = REPO_ROOT / "3d_logic.flp"
OUT = SCRIPT_DIR / "power.ptrace"


def main() -> None:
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
    for line in FLP.read_text().splitlines():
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
        raise SystemExit(f"未知块名（需 pe/buffer/comm）: {name}")

    powers = [power_for(n) for n in names]
    OUT.write_text(" ".join(names) + "\n" + " ".join(str(p) for p in powers) + "\n")
    print(f"已写入 {OUT}（{len(names)} 个单元）")


if __name__ == "__main__":
    main()
