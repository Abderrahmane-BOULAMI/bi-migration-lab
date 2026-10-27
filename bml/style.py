"""One visual language for figures, dashboard and banner: paper, ink and brass; legacy in grey, new stack in deep teal."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PAPER, PANEL, GRID = "#f6f4ef", "#ffffff", "#e6e1d6"
INK, MUTED = "#15191f", "#6b6f76"
LEGACY, NEW, BRASS = "#a3a6ad", "#1f4e5f", "#b08a4a"
MATCH, EXPLAINED, DEFECT = "#3d7a5c", "#c9a227", "#b5544b"
SERIES = [NEW, BRASS, "#4f8a8b", DEFECT, "#7a6f9b", LEGACY]


def apply() -> None:
    plt.rcParams.update({
        "figure.facecolor": PAPER, "axes.facecolor": PANEL, "savefig.facecolor": PAPER, "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
        "axes.titlecolor": INK, "grid.color": GRID, "axes.grid": True, "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False, "font.size": 9.5, "axes.titlesize": 10.5,
        "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False, "legend.fontsize": 8.5,
        "lines.linewidth": 2.0, "font.family": "DejaVu Sans",
    })


def title(fig, text: str, sub: str | None = None) -> None:
    h = fig.get_figheight()
    fig.suptitle(text, x=0.012, y=1 - 0.12 / h, ha="left", va="top", fontsize=13.5, fontweight="bold", color=INK)
    if sub:
        fig.text(0.012, 1 - 0.46 / h, sub, ha="left", va="top", fontsize=9, color=MUTED)


def rect(fig) -> tuple:
    return (0, 0, 1, 1 - 0.72 / fig.get_figheight())
