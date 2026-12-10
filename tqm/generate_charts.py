from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "docs" / "tqm"
OUT.mkdir(parents=True, exist_ok=True)


def pareto():
    df = pd.read_csv(BASE / "defect_log.csv")
    counts = df["category"].value_counts()
    cum = counts.cumsum() / counts.sum() * 100
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(counts.index, counts.values, color="#4C78A8")
    ax.set_ylabel("Defect count")
    ax.tick_params(axis="x", rotation=20)
    ax2 = ax.twinx()
    ax2.plot(counts.index, cum.values, color="#E15759", marker="o")
    ax2.axhline(80, color="gray", linestyle="--")
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Cumulative %")
    ax.set_title("Pareto Chart - Defects by Category (80/20)")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    fig.tight_layout()
    fig.savefig(OUT / "pareto.png", dpi=150)
    plt.close(fig)


def checksheet():
    df = pd.read_csv(BASE / "defect_log.csv")
    pd.crosstab(df["module"], df["category"], margins=True).to_csv(OUT / "checksheet.csv")


def fmea():
    df = pd.read_csv(BASE / "fmea.csv")
    df["RPN"] = df["severity"] * df["occurrence"] * df["detection"]
    df = df.sort_values("RPN", ascending=False)
    df.to_csv(OUT / "fmea_with_rpn.csv", index=False)
    d = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.barh(d["failure_mode"], d["RPN"],
            color=["#E15759" if r >= 100 else "#4C78A8" for r in d["RPN"]])
    ax.axvline(100, color="gray", linestyle="--")
    ax.set_xlabel("RPN = Severity x Occurrence x Detection (red = act first, 100 or more)")
    ax.set_title("FMEA - Risk Priority Numbers")
    fig.tight_layout()
    fig.savefig(OUT / "fmea_rpn.png", dpi=150)
    plt.close(fig)


def fishbone():
    causes = {
       "People": [
    "Member ID entered wrongly",
    "Import CSV button missed",
    "Unclear error messages",
],
"Process": [
    "Issue/return not checked each time",
    "No per-row feedback during CSV import",
    "No validation before add",
],
"Software Code": [
    "File named _init_.py",
    "Non-atomic copy count update",
    "Unhandled exception on report load",
],
"Infrastructure": [
    "Commands run in wrong folder/shell",
    "Git remote not set",
    "Pip install failed offline",
],
    }
    spots = [(2.5, 5.3, 1), (6.5, 5.3, 1), (2.5, 0.7, -1), (6.5, 0.7, -1)]
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.annotate("", xy=(9.6, 3), xytext=(0.3, 3), arrowprops=dict(arrowstyle="-|>", lw=3))
    ax.text(9.7, 3, "Defects &\nSlow Performance", va="center", fontsize=11, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.4", fc="#fde68a"))
    for (name, items), (x, y, d) in zip(causes.items(), spots):
        ax.plot([x, x + 1.8], [y, 3], color="#1f2937", lw=2)
        ax.text(x, y + 0.25 * d, name, ha="center", fontsize=11, fontweight="bold",
                bbox=dict(boxstyle="round", fc="#bfdbfe"))
        for i, c in enumerate(items):
            t = (i + 1) / (len(items) + 1)
            px, py = x + 1.8 * t, y + (3 - y) * t
            ax.plot([px - 0.5, px], [py, py], color="#6b7280", lw=1)
            ax.text(px - 0.55, py, c, ha="right", va="center", fontsize=8.5)
    ax.set_title("Fishbone (Ishikawa) Diagram - Root Causes", fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "fishbone.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    pareto()
    checksheet()
    fmea()
    fishbone()
    print("Charts and tables saved in docs/tqm")