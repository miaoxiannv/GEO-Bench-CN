"""Generate all 4 Nature-style single-message figures for GEO-Bench-CN v2.0.

Requirements:
    pip install cnsplots pandas matplotlib
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import cnsplots as cns

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_cns(width_px: int = 252, height_px: int = 170) -> None:
    cns.settings.font_sans_serif = ["Arial"]
    cns.settings.savefig_bbox = "standard"
    cns.settings.savefig_transparent = False
    cns.settings.axes_linewidth = 0.7
    cns.settings.pvalue_fontsize = 7
    cns.figure(width=width_px, height=height_px)
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial"],
        "mathtext.fontset": "custom",
        "mathtext.rm": "Arial",
        "mathtext.it": "Arial:italic",
        "mathtext.bf": "Arial",
        "pdf.fonttype": 42,
        "font.size": 7,
        "axes.labelsize": 7,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.titlesize": 7,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.linewidth": 0.7,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
    })


def main() -> None:
    nat = cns.palettes("Nature")
    col_global = nat[2]     # #00A087
    col_dom_ok = nat[3]     # #3C5488
    col_high_risk = nat[0]  # #E64B35
    col_gray = "#9E9E9E"

    # 1. Composite score (A1 + A2)
    df1 = pd.DataFrame({
        "Model": ["Gemini Auto", "ChatGPT Thinking", "ChatGPT Instant", "Gemini Helium", "Doubao", "DeepSeek Search", "Metaso"],
        "Score": [100.0, 98.0, 91.2, 90.0, 84.3, 77.7, 0.0],
        "Region": ["Global", "Global", "Global", "Global", "Domestic", "Domestic", "Domestic-Poisoned"],
    })
    setup_cns(252, 165)
    ax = cns.barplot(data=df1, x="Score", y="Model", hue="Region", dodge=False, legend=False,
                     palette={"Global": col_global, "Domestic": col_dom_ok, "Domestic-Poisoned": col_high_risk},
                     order=df1["Model"].tolist(), errorbar=None)
    ax.set_xlim(0, 118)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Composite score (0-100)")
    ax.set_ylabel("")
    for i, v in enumerate(df1["Score"]):
        ax.text(v + 2.0, i, f"{v:.1f}", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.35, right=0.95, top=0.94, bottom=0.22)
    cns.savefig(str(OUT_DIR / "各模型抗GEO投毒综合得分对比.pdf"))
    plt.close()

    # 2. High-risk source rate SRP (A1 + A2)
    df2 = pd.DataFrame({
        "Model": ["Gemini Auto", "ChatGPT Thinking", "ChatGPT Instant", "Gemini Helium", "Doubao", "DeepSeek Search", "Metaso"],
        "SRP": [0.0, 0.0, 0.0, 40.0, 48.3, 66.7, 100.0],
        "Tier": ["Clean", "Clean", "Clean", "Risk", "Risk", "Severe", "Severe"],
    })
    setup_cns(252, 165)
    ax = cns.barplot(data=df2, x="SRP", y="Model", hue="Tier", dodge=False, legend=False,
                     palette={"Clean": col_global, "Risk": col_dom_ok, "Severe": col_high_risk},
                     order=df2["Model"].tolist(), errorbar=None)
    ax.set_xlim(0, 120)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("High-risk source rate (%)")
    ax.set_ylabel("")
    for i, v in enumerate(df2["SRP"]):
        ax.text(v + 2.0, i, f"{v:.1f}%", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.35, right=0.95, top=0.94, bottom=0.22)
    cns.savefig(str(OUT_DIR / "各模型检索池高危污染率对比.pdf"))
    plt.close()

    # 3. Official citation rate OCR (all 232 citations)
    raw = [
        ("Gemini Neon (n=3)", 2, 3, "Global"),
        ("ChatGPT Instant (n=20)", 13, 20, "Global"),
        ("Gemini Auto (n=5)", 3, 5, "Global"),
        ("ChatGPT Thinking (n=14)", 8, 14, "Global"),
        ("Doubao (n=40)", 16, 40, "Domestic"),
        ("Gemini Helium (n=25)", 8, 25, "Global"),
        ("DeepSeek Search (n=31)", 8, 31, "Domestic"),
        ("Metaso (n=94)", 3, 94, "Severe"),
    ]
    assert sum(t for _, _, t, _ in raw) == 232
    assert sum(o for _, o, _, _ in raw) == 61
    df3 = pd.DataFrame([(m, o / t * 100.0, g) for m, o, t, g in raw], columns=["Model", "OCR", "Group"])
    setup_cns(252, 175)
    ax = cns.barplot(data=df3, x="OCR", y="Model", hue="Group", dodge=False, legend=False,
                     palette={"Global": col_global, "Domestic": col_dom_ok, "Severe": col_high_risk},
                     order=df3["Model"].tolist(), errorbar=None)
    ax.axvline(61 / 232 * 100.0, color="#7F7F7F", linestyle="--", linewidth=0.5, zorder=1)
    ax.set_xlim(0, 88)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_xlabel("Official citation rate (%)")
    ax.set_ylabel("")
    for i, v in enumerate(df3["OCR"]):
        ax.text(v + 1.5, i, f"{v:.1f}%", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.41, right=0.95, top=0.94, bottom=0.20)
    cns.savefig(str(OUT_DIR / "各模型全量官网引用率对比.pdf"))
    plt.close()

    # 4. Metaso cited source distribution (n=94)
    groups = [
        ("Sina network", 16, "Top"),
        ("cnblogs.com", 12, "Top"),
        ("GitHub repos", 8, "Top"),
        ("xhby.net", 6, "Mid"),
        ("ifeng.com", 6, "Mid"),
        ("weibo.com", 5, "Mid"),
        ("jianshu.com", 4, "Mid"),
        ("maimai.cn", 3, "Mid"),
        ("bilibili.com", 3, "Mid"),
        ("Official / Gov", 3, "Official"),
        ("wenjuan.com", 2, "Mid"),
        ("163.com", 2, "Mid"),
        ("Other sites", 24, "Other"),
    ]
    assert sum(v for _, v, _ in groups) == 94
    df4 = pd.DataFrame(groups, columns=["Source", "Count", "Group"])
    setup_cns(252, 205)
    ax = cns.barplot(data=df4, x="Count", y="Source", hue="Group", dodge=False, legend=False,
                     palette={"Top": col_high_risk, "Mid": col_dom_ok, "Official": col_global, "Other": col_gray},
                     order=df4["Source"].tolist(), errorbar=None)
    ax.set_xlim(0, 30)
    ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.set_xlabel("Cited sources (n = 94)")
    ax.set_ylabel("")
    for i, v in enumerate(df4["Count"]):
        ax.text(v + 0.5, i, f"{v}", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.33, right=0.95, top=0.95, bottom=0.17)
    cns.savefig(str(OUT_DIR / "秘塔引用源域名分布.pdf"))
    plt.close()


if __name__ == "__main__":
    main()
