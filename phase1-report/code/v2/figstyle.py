"""Shared figure style: B Nazanin only, Persian digits, restrained palette, helpers for boxes and arrows."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from pathlib import Path

for f in ("/root/.fonts/BNazanin-Regular.ttf", "/root/.fonts/BNazanin-Bold.ttf"):
    if Path(f).exists():
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "B Nazanin", "font.size": 11, "axes.unicode_minus": False,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#444", "axes.linewidth": 0.8,
    "svg.fonttype": "none", "figure.dpi": 100, "savefig.dpi": 220, "savefig.bbox": "tight", "savefig.pad_inches": 0.06,
})
OUT = Path(__file__).resolve().parent.parent.parent / "report" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

NAVY, STEEL, SKY, PALE = "#1B2A41", "#3E6A9E", "#9DB9D8", "#E6ECF4"
AMBER, RED, GREEN, GREY, LGREY = "#C07A1E", "#A4403A", "#3F7F6B", "#6B7280", "#D5D9DF"
W = 6.4  # inches = text width

_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(x, nd=None):
    if isinstance(x, (int, float)) and nd is not None:
        s = f"{x:.{nd}f}"
    else:
        s = str(x)
    return s.replace(".", "٫").translate(_FA)


def fa_fmt(nd=0, pct=False):
    def f(v, _pos=None):
        s = fa(v, nd)
        return s + ("٪" if pct else "")
    return f


def new(w=W, h=3.2):
    fig, ax = plt.subplots(figsize=(w, h))
    return fig, ax


def canvas(w=W, h=3.6, xlim=(0, 100), ylim=(0, 100)):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=PALE, ec=NAVY, tc="#111", size=10.5, bold=False, lw=1.0, r=1.2, ha="center", va="center", z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z)
    ax.add_patch(p)
    tx = x + w / 2 if ha == "center" else (x + w - 1.2 if ha == "right" else x + 1.2)
    ax.text(tx, y + h / 2, text, ha=ha, va=va, fontsize=size, color=tc, fontweight="bold" if bold else "normal", zorder=z + 1,
            linespacing=1.25)
    return p


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=1.3, style="-|>", rad=0.0, ms=11, z=1, ls="-"):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=ms, lw=lw, color=color,
                        connectionstyle=f"arc3,rad={rad}", zorder=z, linestyle=ls, shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


def save(fig, name):
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print("saved", name)


def rtl_h(ax):
    """Horizontal bar chart in RTL reading order: bars grow leftwards, labels on the right."""
    ax.invert_xaxis()
    ax.yaxis.tick_right()
    ax.spines["right"].set_visible(True)
    ax.spines["left"].set_visible(False)
