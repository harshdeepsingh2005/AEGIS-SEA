"""Shared publication plotting style aligned with IEEEtran two-column manuscripts."""

from pathlib import Path
import matplotlib.pyplot as plt

# Ocean Dusk + Okabe-Ito colorblind-safe palette
PALETTE = {
    "comb": "#E76F51",     # Burnt Sienna (Combined PCA / Early Fusion)
    "late": "#2A9D8F",     # Teal (Late-Fusion PCA / Defense D)
    "iso": "#264653",      # Deep Slate (Isolation Forest)
    "blue": "#0072B2",     # Okabe-Ito Blue
    "gold": "#E9C46A",     # Sand Gold
    "amber": "#F4A261",    # Warm Amber
    "purple": "#CC79A7",   # Okabe-Ito Reddish Purple
    "neutral": "#6C757D",  # Slate Gray
}


def apply_pub_style():
    """Apply clean serif typography, open axes, and subtle gridlines."""
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "Nimbus Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 9,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.5,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.alpha": 0.15,
        "grid.linewidth": 0.6,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })


def savefig_pub(fig, path: Path, dpi: int = 300):
    """Save figure as 300-DPI PNG and vector PDF."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

