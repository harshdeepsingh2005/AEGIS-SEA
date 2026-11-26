"""Generate vector system architecture schematic for AEGIS-SEA Papers 1, 2, and 3."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from .plot_style import PALETTE, apply_pub_style, savefig_pub


def _box(ax, x, y, w, h, title, subtitle, edge, face="#FFFFFF"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        linewidth=1.2, edgecolor=edge, facecolor=face,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h * 0.62, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1A1A1A")
    ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center", fontsize=7.0, color="#444444")


def _arrow(ax, x1, y1, x2, y2, color="#444444", style="-|>"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=10, linewidth=1.1, color=color,
    )
    ax.add_patch(arr)


def make_architecture_figure(out_dir=Path("reports/figures")):
    apply_pub_style()
    fig, ax = plt.subplots(figsize=(10.5, 4.1), constrained_layout=True)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Column 1: Raw Modalities
    _box(ax, 0.02, 0.62, 0.19, 0.24, "SRTM15+ Bathymetry", "15 arc-sec grid\n(z, slope, TPI)", PALETTE["blue"], "#F2F7FB")
    _box(ax, 0.02, 0.16, 0.19, 0.24, "Scripps Free-Air Gravity", "1 arc-min grid\n(g, |grad g|)", PALETTE["purple"], "#FBF3F8")

    # Column 2: UTM & Spatial CV
    _box(ax, 0.26, 0.38, 0.19, 0.28, "Equal-Area UTM Grid", "1 km resolution (6 regions)\n32,400 interior cells/region", PALETTE["iso"], "#F3F6F7")

    # Column 3: Two Fusion Architectures
    _box(ax, 0.50, 0.62, 0.21, 0.24, "Early Fusion (Baseline)", "Combined 5-feature PCA\n(or 5-feature MLP AE)", PALETTE["comb"], "#FDF4F1")
    _box(ax, 0.50, 0.16, 0.21, 0.24, "Late Fusion (Defense D)", "Separate 3-feat + 2-feat\nPCA + median-MAD z-sum", PALETTE["late"], "#F1FAF8")

    # Column 4: Downstream Benchmarks (Papers 1, 2, 3)
    _box(ax, 0.76, 0.68, 0.22, 0.21, "Paper 1: Spatial CV & Transfer", "5-block CV, dropout, 2x/4x,\nANS <-> NER transfer", PALETTE["blue"], "#F2F7FB")
    _box(ax, 0.76, 0.40, 0.22, 0.21, "Paper 2: Adversarial Eval.", "TM-1/2/4/5 (80 conditions),\nDefense C & D trade-offs", PALETTE["comb"], "#FDF4F1")
    _box(ax, 0.76, 0.12, 0.22, 0.21, "Paper 3: Seafloor Clusters", "8-conn. top-1% extraction,\n6x6 transfer across 6 regimes", PALETTE["late"], "#F1FAF8")

    # Arrows
    _arrow(ax, 0.21, 0.74, 0.26, 0.56, PALETTE["blue"])
    _arrow(ax, 0.21, 0.28, 0.26, 0.48, PALETTE["purple"])

    _arrow(ax, 0.45, 0.56, 0.50, 0.74, PALETTE["comb"])
    _arrow(ax, 0.45, 0.48, 0.50, 0.28, PALETTE["late"])

    _arrow(ax, 0.71, 0.74, 0.76, 0.78, PALETTE["blue"])
    _arrow(ax, 0.71, 0.70, 0.76, 0.52, PALETTE["comb"])
    _arrow(ax, 0.71, 0.32, 0.76, 0.48, PALETTE["late"])
    _arrow(ax, 0.71, 0.26, 0.76, 0.22, PALETTE["late"])

    ax.text(0.50, 0.95, "AEGIS-SEA Multimodal Pipeline: Early-Fusion Vulnerability vs. Late-Fusion Isolation",
            ha="center", va="center", fontsize=10, fontweight="bold", color="#1A1A1A")

    savefig_pub(fig, out_dir / "fig_architecture_pipeline.png")


if __name__ == "__main__":
    make_architecture_figure()
    print("Generated fig_architecture_pipeline.png and .pdf")

