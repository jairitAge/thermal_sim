#!/usr/bin/env python3
"""
将 split 后的 *layer*.grid.steady 画成论文/幻灯片风格热力图。

默认使用与 HotSpot 一致的完整栅格（如 128×128），不块平均；只有需要极简示意时才加 --blocks 8。

示例（全分辨率，推荐）:
  python plot_heatmap_publication.py \\
    --grid-steady .../3d_architecture_layer0.grid.steady \\
    -o logic_full.png --title "3D-Stacked Architecture Heatmap"

粗粒度 8×8（仅作缩略示意）:
  ... -o logic_8x8.png --blocks 8

带 floorplan 线框与单元名的图请直接用 hotspot/scripts/grid_thermal_map.py（生成 layer0.png）。

师兄示例风格（黄-橙-红-黑、默认 bilinear 柔和；要清晰方块加 --sharp-blocks）:
  python plot_heatmap_publication.py --example-style \\
    --grid-steady .../3d_architecture_layer0.grid.steady -o logic_example.png

或在代码里: plot_reference_style_heatmap(path, out_png)

说明（为何和师兄 8×8 示意图不完全一致）:
  当前 steady 逻辑层是 n_core_x×n_core_y=4×3 共 12 个 core，每核多块(pe/buffer/mc)，
  与「8×8 阵列」不是同一几何；128×128 热栅格是仿真划分的均匀网格，块平均成 8×8 只是显示桶，
  桶边界与 core 边界不对齐。要看与 flp 对齐的块状结构请用 hotspot 的 layer0.png（带 floorplan）。
"""
from __future__ import annotations

import argparse
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Colormap, LinearSegmentedColormap
from matplotlib.patches import Rectangle
from mpl_toolkits.axes_grid1 import make_axes_locatable


def cmap_yellow_orange_black(N: int = 256) -> LinearSegmentedColormap:
    """
    师兄示意图风格：浅黄(低温) → 橙 → 红 → 深褐 → 黑(高温)，无紫/无蓝。
    """
    return LinearSegmentedColormap.from_list(
        "yellow_orange_black",
        [
            "#fffef0",
            "#fff3bf",
            "#fee08b",
            "#fdae61",
            "#f46d43",
            "#d73027",
            "#a50f15",
            "#4d0a0a",
            "#000000",
        ],
        N=N,
    )


def load_layer_steady(path: str) -> np.ndarray:
    vals = []
    with open(path, encoding="utf-8", errors="replace") as fp:
        for line in fp:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                vals.append(float(parts[1]))
    return np.array(vals, dtype=np.float64)


def block_mean_grid(flat: np.ndarray, rows: int, cols: int, out_r: int, out_c: int) -> np.ndarray:
    if flat.size != rows * cols:
        raise ValueError(f"期望 {rows}×{cols}={rows*cols} 个温度点，实际 {flat.size}")
    if rows % out_r or cols % out_c:
        raise ValueError(f"{rows}×{cols} 无法整除为 {out_r}×{out_c} 块平均")
    br, bc = rows // out_r, cols // out_c
    a = flat.reshape(rows, cols)
    return a.reshape(out_r, br, out_c, bc).mean(axis=(1, 3))


def annotate_extrema(ax, data: np.ndarray, box_kw, text_kw):
    hi = np.unravel_index(np.argmax(data), data.shape)
    lo = np.unravel_index(np.argmin(data), data.shape)
    r, c = hi
    r2, c2 = lo
    fine = min(data.shape) <= 16
    lw = 1.5 if min(data.shape) > 32 else 2.0
    for (rr, cc), color in [((r, c), "white"), ((r2, c2), "cyan")]:
        ax.add_patch(
            Rectangle(
                (cc - 0.5, rr - 0.5),
                1.0,
                1.0,
                fill=False,
                edgecolor=color,
                linewidth=lw,
                **box_kw,
            )
        )
        if fine:
            ax.text(
                cc,
                rr,
                f"{data[rr, cc]:.1f}K",
                ha="center",
                va="center",
                color=color,
                fontsize=9,
                fontweight="bold",
                **text_kw,
            )
    if not fine:
        ax.text(
            0.02,
            0.98,
            f"Max: {data[r, c]:.2f} K\nMin: {data[r2, c2]:.2f} K",
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=9,
            color="0.95",
            bbox={"facecolor": "0.15", "alpha": 0.75, "pad": 4},
            **text_kw,
        )


def _draw_tile_boundaries(ax, nrows: int, ncols: int) -> None:
    """在 imshow 整数格边界画细线，便于看出一块一块（数据坐标）。"""
    for i in range(nrows + 1):
        ax.axhline(i - 0.5, color="0.25", linewidth=0.45, zorder=5)
    for j in range(ncols + 1):
        ax.axvline(j - 0.5, color="0.25", linewidth=0.45, zorder=5)


def plot_reference_style_heatmap(
    grid_steady_path: str,
    output_path: str,
    *,
    grid_rows: int = 128,
    grid_cols: int = 128,
    coarse_blocks: int = 8,
    title: str = "3D-Stacked Architecture Heatmap",
    cmap: Colormap | str | None = None,
    vmin: float | None = None,
    vmax: float | None = None,
    annotate: bool = False,
    interpolation: str | None = None,
    show_tile_edges: bool = False,
    dpi: int = 220,
    figsize: tuple[float, float] = (6.0, 5.2),
) -> None:
    """
    与 grid_thermal_map 使用同一数据源（单层 *.grid.steady），逻辑仍是：读温度 →（可选）块平均 → imshow。

    默认 bilinear 插值、不画格线（与常见「上一版」柔和示意图一致）。
    若需清晰方块边界：设 interpolation='nearest' 且 show_tile_edges=True（CLI: --sharp-blocks）。
    """
    flat = load_layer_steady(grid_steady_path)
    if coarse_blocks not in (grid_rows, grid_cols) and grid_rows % coarse_blocks == 0:
        data = block_mean_grid(flat, grid_rows, grid_cols, coarse_blocks, coarse_blocks)
    else:
        data = flat.reshape(grid_rows, grid_cols)

    full_cells = grid_rows * grid_cols
    is_downsampled = data.size < full_cells
    if interpolation is None:
        interp = "bilinear"
    else:
        interp = interpolation

    if cmap is None:
        cmap_use = cmap_yellow_orange_black()
    elif isinstance(cmap, str):
        cmap_use = plt.get_cmap(cmap)
    else:
        cmap_use = cmap

    fig, ax = plt.subplots(figsize=figsize)
    im = ax.imshow(
        data,
        cmap=cmap_use,
        origin="lower",
        aspect="equal",
        vmin=vmin,
        vmax=vmax,
        interpolation=interp,
    )

    if show_tile_edges and is_downsampled and data.shape[0] <= 64:
        _draw_tile_boundaries(ax, data.shape[0], data.shape[1])

    ax.tick_params(which="both", bottom=False, left=False, labelbottom=False, labelleft=False)
    ax.set_title(title, fontsize=12, fontweight="bold")
    for spine in ax.spines.values():
        spine.set_edgecolor("black")
        spine.set_linewidth(0.8)

    if annotate:
        annotate_extrema(ax, data, box_kw={}, text_kw={})

    divider = make_axes_locatable(ax)
    cax = divider.append_axes("right", size="4.5%", pad=0.12)
    plt.colorbar(im, cax=cax, label="Temperature (K)")

    plt.tight_layout()
    plt.savefig(output_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"已保存: {output_path}")


def plot_one(
    ax,
    data: np.ndarray,
    title: str,
    vmin: float | None,
    vmax: float | None,
    annotate: bool,
    cbar_ax,
):
    im = ax.imshow(
        data,
        cmap="inferno",
        origin="lower",
        aspect="equal",
        vmin=vmin,
        vmax=vmax,
    )
    if max(data.shape) <= 32:
        ax.set_xticks(np.arange(-0.5, data.shape[1], 1), minor=True)
        ax.set_yticks(np.arange(-0.5, data.shape[0], 1), minor=True)
        ax.grid(which="minor", color="0.85", linestyle="-", linewidth=0.4)
    ax.tick_params(which="both", bottom=False, left=False, labelbottom=False, labelleft=False)
    ax.set_title(title, fontsize=11)
    if annotate:
        annotate_extrema(ax, data, box_kw={}, text_kw={})
    plt.colorbar(im, cax=cbar_ax, label="Temperature (K)")
    return im


def main():
    p = argparse.ArgumentParser(description="栅格 steady 热力图（默认同仿真分辨率；--blocks 可块平均）")
    p.add_argument(
        "--grid-steady",
        help="单个 split 后的层文件，如 3d_architecture_layer0.grid.steady",
    )
    p.add_argument("--left", help="并排图左侧 grid.steady")
    p.add_argument("--right", help="并排图右侧 grid.steady（2D 等）")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--grid-rows", type=int, default=128)
    p.add_argument("--grid-cols", type=int, default=128)
    p.add_argument(
        "--blocks",
        type=int,
        default=128,
        help="块平均后每边块数；与 --grid-rows 相同（默认 128）表示不下采样。缩略图可设 8、16 等",
    )
    p.add_argument("--title", default="Thermal heatmap", help="单图标题")
    p.add_argument("--title-left", default="3D-Stacked Architecture Heatmap")
    p.add_argument("--title-right", default="2D Architecture Heatmap")
    p.add_argument("--no-annotate", action="store_true", help="不标注最高/最低温格子")
    p.add_argument("--share-scale", action="store_true", help="并排时共用一个色标范围")
    p.add_argument(
        "--example-style",
        action="store_true",
        help="示例风格：黄-橙-红-黑色条；默认 bilinear 柔和，见 --example-blocks",
    )
    p.add_argument(
        "--sharp-blocks",
        action="store_true",
        help="--example-style 下用 nearest+块分界线（清晰方块，非柔和示意图）",
    )
    p.add_argument(
        "--no-tile-edges",
        action="store_true",
        help="与 --sharp-blocks 同用时仍不画块间细线",
    )
    p.add_argument(
        "--example-blocks",
        type=int,
        default=8,
        help="仅与 --example-style 配合：块平均后每边块数（默认 8，即 128 栅格→8×8）",
    )
    p.add_argument("--vmin", type=float, default=None, help="色标下限 (K)，可选")
    p.add_argument("--vmax", type=float, default=None, help="色标上限 (K)，可选")
    p.add_argument(
        "--annotate-extrema",
        action="store_true",
        help="--example-style 下画出最高/最低温框与文字（默认关闭，更贴近参考图底图）",
    )
    args = p.parse_args()

    if args.example_style:
        if args.left or args.right:
            p.error("--example-style 仅支持单图模式，请只用 --grid-steady")
        if not args.grid_steady:
            p.error("--example-style 需要 --grid-steady")
        ex_title = (
            "3D-Stacked Architecture Heatmap"
            if args.title == "Thermal heatmap"
            else args.title
        )
        plot_reference_style_heatmap(
            args.grid_steady,
            args.output,
            grid_rows=args.grid_rows,
            grid_cols=args.grid_cols,
            coarse_blocks=args.example_blocks,
            title=ex_title,
            vmin=args.vmin,
            vmax=args.vmax,
            cmap=None,
            annotate=args.annotate_extrema,
            interpolation="nearest" if args.sharp_blocks else None,
            show_tile_edges=args.sharp_blocks and not args.no_tile_edges,
        )
        return

    if args.left or args.right:
        if not (args.left and args.right):
            p.error("并排模式需同时提供 --left 与 --right")
        paths = [(args.left, args.title_left), (args.right, args.title_right)]
    elif args.grid_steady:
        paths = [(args.grid_steady, args.title)]
    else:
        p.error("请提供 --grid-steady，或同时提供 --left 与 --right")

    panels = []
    for path, title in paths:
        flat = load_layer_steady(path)
        if args.blocks not in (args.grid_rows, args.grid_cols) and args.grid_rows % args.blocks == 0:
            data = block_mean_grid(flat, args.grid_rows, args.grid_cols, args.blocks, args.blocks)
        else:
            data = flat.reshape(args.grid_rows, args.grid_cols)
        panels.append((data, title))

    n = len(panels)
    max_dim = max(max(d.shape[0], d.shape[1]) for d, _ in panels)
    if max_dim >= 96:
        fw, fh = 10.0 * n, 8.5
    else:
        fw, fh = 5.5 * n, 4.5
    fig, axes = plt.subplots(1, n, figsize=(fw, fh), squeeze=False)
    axes = axes[0]

    if args.share_scale and n == 2:
        vmin = min(p[0].min() for p in panels)
        vmax = max(p[0].max() for p in panels)
    else:
        vmin = vmax = None

    for (data, title), ax in zip(panels, axes):
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="5%", pad=0.08)
        plot_one(
            ax,
            data,
            title,
            vmin if args.share_scale and n == 2 else None,
            vmax if args.share_scale and n == 2 else None,
            not args.no_annotate,
            cax,
        )

    plt.tight_layout()
    dpi = 240 if max_dim >= 96 else 200
    plt.savefig(args.output, dpi=dpi, bbox_inches="tight")
    print(f"已保存: {args.output}")


if __name__ == "__main__":
    main()
