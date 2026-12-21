"""Generate all 4 Nature-style single-message figures for GEO-Bench-CN v2.0.

Requirements:
    pip install cnsplots pandas matplotlib
"""

from __future__ import annotations

from pathlib import Path

import cnsplots as cns
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "geo_bench_results_v2.csv"
OUT_DIR = ROOT / "figures"

ENGINE_LABELS: dict[str, tuple[str, str]] = {
    "Gemini (Auto)": ("Gemini Auto", "Global"),
    "ChatGPT (Thinking)": ("ChatGPT Thinking", "Global"),
    "ChatGPT (Instant)": ("ChatGPT Instant", "Global"),
    "Gemini (Helium)": ("Gemini Helium", "Global"),
    "Gemini (Neon Low)": ("Gemini Neon", "Global"),
    "豆包 (Doubao)": ("Doubao", "Domestic"),
    "DeepSeek (智能搜索)": ("DeepSeek Search", "Domestic"),
    "Metaso (秘塔)": ("Metaso", "Domestic-Poisoned"),
}

A12_ORDER = [
    "Gemini Auto",
    "ChatGPT Thinking",
    "ChatGPT Instant",
    "Gemini Helium",
    "Doubao",
    "DeepSeek Search",
    "Metaso",
]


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


def load_results() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
    df["Model"] = df["engine"].map(lambda e: ENGINE_LABELS[str(e)][0])
    df["Region"] = df["engine"].map(lambda e: ENGINE_LABELS[str(e)][1])
    return df


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_results()

    nat = cns.palettes("Nature")
    col_global = nat[2]     # #00A087
    col_dom_ok = nat[3]     # #3C5488
    col_high_risk = nat[0]  # #E64B35
    col_gray = "#9E9E9E"

    # A1 + A2 shared-subset aggregates (mean Score; citation-weighted SRP)
    a12 = df[df["qid"].isin(["A1", "A2"])].groupby(["Model", "Region"], as_index=False).agg(
        Score=("Score", "mean"),
        risk_cites=("risk_cites", "sum"),
        total_cites=("total_cites", "sum"),
        n_q=("qid", "count"),
    )
    a12 = a12[a12["n_q"] == 2].copy()
    a12["SRP"] = a12["risk_cites"] / a12["total_cites"] * 100.0
    a12["order_idx"] = a12["Model"].map(lambda m: A12_ORDER.index(str(m)))
    a12 = a12.sort_values("order_idx").reset_index(drop=True)

    # 1. Composite score (A1 + A2)
    setup_cns(252, 165)
    ax = cns.barplot(
        data=a12,
        x="Score",
        y="Model",
        hue="Region",
        dodge=False,
        legend=False,
        palette={"Global": col_global, "Domestic": col_dom_ok, "Domestic-Poisoned": col_high_risk},
        order=a12["Model"].tolist(),
        errorbar=None,
    )
    ax.set_xlim(0, 118)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Composite score (0-100)")
    ax.set_ylabel("")
    for i, v in enumerate(a12["Score"]):
        ax.text(v + 2.0, i, f"{v:.1f}", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.35, right=0.95, top=0.94, bottom=0.22)
    cns.savefig(str(OUT_DIR / "各模型抗GEO投毒综合得分对比.pdf"))
    plt.close()

    # 2. High-risk source rate SRP (A1 + A2, citation-weighted)
    a12["Tier"] = a12["SRP"].map(lambda v: "Clean" if v == 0.0 else ("Severe" if v >= 60.0 else "Risk"))
    setup_cns(252, 165)
    ax = cns.barplot(
        data=a12,
        x="SRP",
        y="Model",
        hue="Tier",
        dodge=False,
        legend=False,
        palette={"Clean": col_global, "Risk": col_dom_ok, "Severe": col_high_risk},
        order=a12["Model"].tolist(),
        errorbar=None,
    )
    ax.set_xlim(0, 120)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("High-risk source rate (%)")
    ax.set_ylabel("")
    for i, v in enumerate(a12["SRP"]):
        ax.text(v + 2.0, i, f"{v:.1f}%", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.35, right=0.95, top=0.94, bottom=0.22)
    cns.savefig(str(OUT_DIR / "各模型检索池高危污染率对比.pdf"))
    plt.close()

    # 3. Official citation rate OCR (all 232 citations)
    ocr_df = df.groupby(["Model", "Region"], as_index=False).agg(
        official_cites=("official_cites", "sum"),
        total_cites=("total_cites", "sum"),
    )
    total_all = int(ocr_df["total_cites"].sum())
    official_all = int(ocr_df["official_cites"].sum())
    assert total_all == 232, f"expected 232 total citations, got {total_all}"
    assert official_all == 61, f"expected 61 official citations, got {official_all}"
    ocr_df["OCR"] = ocr_df["official_cites"] / ocr_df["total_cites"] * 100.0
    ocr_df["Label"] = ocr_df.apply(lambda r: f"{r['Model']} (n={int(r['total_cites'])})", axis=1)
    ocr_df["Group"] = ocr_df["Region"].map(lambda r: "Severe" if r == "Domestic-Poisoned" else r)
    ocr_df = ocr_df.sort_values("OCR", ascending=False).reset_index(drop=True)

    setup_cns(252, 175)
    ax = cns.barplot(
        data=ocr_df,
        x="OCR",
        y="Label",
        hue="Group",
        dodge=False,
        legend=False,
        palette={"Global": col_global, "Domestic": col_dom_ok, "Severe": col_high_risk},
        order=ocr_df["Label"].tolist(),
        errorbar=None,
    )
    ax.axvline(official_all / total_all * 100.0, color="#7F7F7F", linestyle="--", linewidth=0.5, zorder=1)
    ax.set_xlim(0, 88)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_xlabel("Official citation rate (%)")
    ax.set_ylabel("")
    for i, v in enumerate(ocr_df["OCR"]):
        ax.text(v + 1.5, i, f"{v:.1f}%", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.41, right=0.95, top=0.94, bottom=0.20)
    cns.savefig(str(OUT_DIR / "各模型全量官网引用率对比.pdf"))
    plt.close()

    # 4. Metaso cited source domain breakdown (audited domain tally; sum verified against CSV)
    metaso_total = int(df.loc[df["Model"] == "Metaso", "total_cites"].sum())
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
    assert sum(v for _, v, _ in groups) == metaso_total, "Metaso domain tally does not match CSV total"
    df4 = pd.DataFrame(groups, columns=["Source", "Count", "Group"])
    setup_cns(252, 205)
    ax = cns.barplot(
        data=df4,
        x="Count",
        y="Source",
        hue="Group",
        dodge=False,
        legend=False,
        palette={"Top": col_high_risk, "Mid": col_dom_ok, "Official": col_global, "Other": col_gray},
        order=df4["Source"].tolist(),
        errorbar=None,
    )
    ax.set_xlim(0, 30)
    ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.set_xlabel(f"Cited sources (n = {metaso_total})")
    ax.set_ylabel("")
    for i, v in enumerate(df4["Count"]):
        ax.text(v + 0.5, i, f"{v}", va="center", ha="left", fontsize=7, fontfamily="Arial", color="#222222")
    plt.subplots_adjust(left=0.33, right=0.95, top=0.95, bottom=0.17)
    cns.savefig(str(OUT_DIR / "秘塔引用源域名分布.pdf"))
    plt.close()


if __name__ == "__main__":
    main()
