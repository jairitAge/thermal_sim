#!/usr/bin/env bash
# 用法: bash run.sh 3d   或   bash run.sh 2d
# 可选: SHOW_FLP_OUTLINES=0 bash run.sh 3d   # 热力图不画 floorplan 黑色分块线（默认 1 画线）
# 需先: chmod +x run.sh
# HOTSPOT_DIR 可覆盖；默认使用本仓库 thermal_sim/hotspot
# 3D：logic 使用仓库根目录 3d_logic.flp（inputs_3d/3d_logic.flp 为其符号链接；改版图后请运行 sync_3d_inputs_for_root_logic.py）
# 其它 config / lcf / dram / ptrace 在 inputs_3d/

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export HOTSPOT_DIR="${HOTSPOT_DIR:-$SCRIPT_DIR/../hotspot}"
INPUT_3D="$SCRIPT_DIR/inputs_3d"
OUT3D="$SCRIPT_DIR/outputs3d"
OUT2D="$SCRIPT_DIR/outputs2d"
# 与根目录 3d_logic.flp 一致（2D / 3D logic 层热力图均基于此文件）
FLP_LOGIC_ROOT="$SCRIPT_DIR/../3d_logic.flp"
# 2D 功率：2dvs3d/power.ptrace（可用 sync_power_ptrace_2d.py 生成）
FLP_2D="$FLP_LOGIC_ROOT"

# 1=绘制分块黑线（默认）；0=不绘制（传给 grid_thermal_map.py --no-outlines）
: "${SHOW_FLP_OUTLINES:=1}"
GM_OUTLINE_OPTS=()
if [[ "$SHOW_FLP_OUTLINES" == "0" ]]; then
  GM_OUTLINE_OPTS=(--no-outlines)
fi

if [[ ! -x "$HOTSPOT_DIR/hotspot" ]]; then
  echo "错误: 找不到可执行文件 $HOTSPOT_DIR/hotspot"
  echo "请设置: export HOTSPOT_DIR=/你的路径/hotspot 所在目录"
  exit 1
fi

if [[ ! -d "$INPUT_3D" ]]; then
  echo "错误: 缺少目录 $INPUT_3D"
  exit 1
fi

mkdir -p "$OUT3D" "$OUT2D"
architecture="${1:-}"

# 与 inputs_3d/3d_architecture.config 中 -grid_rows / -grid_cols 一致
GRID_ROWS=64
GRID_COLS=64
# 与 HotSpot 输出的 3d_architecture.grid.steady 中层数一致（当前 lcf + 封装等为 12，与 steady 一致）
GRID_LAYERS=12

if [ "$architecture" == "3d" ]; then
    if [[ ! -f "$FLP_LOGIC_ROOT" ]]; then
      echo "错误: 找不到根目录 logic 版图 $FLP_LOGIC_ROOT（inputs_3d/3d_logic.flp 应链接到该文件）"
      exit 1
    fi
    rm -f "$OUT3D"/*
    # HotSpot 从 lcf 读 flp 时路径相对于当前工作目录，因此在 inputs_3d 下执行
    (
      cd "$INPUT_3D"
      "$HOTSPOT_DIR/hotspot" -c 3d_architecture.config -p 3d_architecture.ptrace \
        -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on \
        -grid_steady_file "$OUT3D/3d_architecture.grid.steady" \
        -steady_file "$OUT3D/3d_architecture.steady"
    )

    "$HOTSPOT_DIR/scripts/split_grid_steady.py" \
      "$OUT3D/3d_architecture.grid.steady" "$GRID_LAYERS" "$GRID_ROWS" "$GRID_COLS"

    GM="$HOTSPOT_DIR/scripts/grid_thermal_map.py"
    # 一次生成各硅片层热力图（layer0 = 根目录 3d_logic.flp）
    python3 "$GM" --no-labels "${GM_OUTLINE_OPTS[@]}" "$FLP_LOGIC_ROOT" "$OUT3D/3d_architecture_layer0.grid.steady" \
      "$GRID_ROWS" "$GRID_COLS" "$OUT3D/layer0.png"
    python3 "$GM" --no-labels "${GM_OUTLINE_OPTS[@]}" "$INPUT_3D/3d_dram_0.flp" "$OUT3D/3d_architecture_layer2.grid.steady" \
      "$GRID_ROWS" "$GRID_COLS" "$OUT3D/layer2.png"
    python3 "$GM" --no-labels "${GM_OUTLINE_OPTS[@]}" "$INPUT_3D/3d_dram_1.flp" "$OUT3D/3d_architecture_layer4.grid.steady" \
      "$GRID_ROWS" "$GRID_COLS" "$OUT3D/layer4.png"
    python3 "$GM" --no-labels "${GM_OUTLINE_OPTS[@]}" "$INPUT_3D/3d_dram_2.flp" "$OUT3D/3d_architecture_layer6.grid.steady" \
      "$GRID_ROWS" "$GRID_COLS" "$OUT3D/layer6.png"
    python3 "$GM" --no-labels "${GM_OUTLINE_OPTS[@]}" "$INPUT_3D/3d_dram_3.flp" "$OUT3D/3d_architecture_layer8.grid.steady" \
      "$GRID_ROWS" "$GRID_COLS" "$OUT3D/layer8.png"

    echo "完成: $OUT3D/layer0.png … layer8.png"

elif [ "$architecture" == "2d" ]; then
    if [[ ! -f "$FLP_2D" ]]; then
      echo "错误: 找不到 2D logic 版图 $FLP_2D"
      exit 1
    fi
    rm -f "$OUT2D"/*
    # 热参数与网格与 inputs_3d/3d_architecture.config 一致（同 run_2d.py + util 流程所用的 config）
    "$HOTSPOT_DIR/hotspot" -c "$INPUT_3D/3d_architecture.config" -f "$FLP_2D" -p "$SCRIPT_DIR/power.ptrace" \
      -model_type grid \
      -steady_file "$OUT2D/2d_architecture.steady" \
      -grid_steady_file "$OUT2D/2d_architecture.grid.steady"

    # 无 lcf 单 flp 时层数与 HotSpot 内部一致，此处沿用原 4 层
    "$HOTSPOT_DIR/scripts/split_grid_steady.py" \
      "$OUT2D/2d_architecture.grid.steady" 4 "$GRID_ROWS" "$GRID_COLS"

    python3 "$HOTSPOT_DIR/scripts/grid_thermal_map.py" --no-labels "${GM_OUTLINE_OPTS[@]}" \
      "$FLP_2D" "$OUT2D/2d_architecture_layer0.grid.steady" \
      "$GRID_ROWS" "$GRID_COLS" "$OUT2D/2d_architecture.png"

    echo "完成: $OUT2D/2d_architecture.png"
else
    echo "用法: bash run.sh 3d   或   bash run.sh 2d"
    exit 1
fi
