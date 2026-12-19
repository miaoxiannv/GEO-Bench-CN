# GEO-Bench-CN

> Empirical benchmark measuring how Chinese and global AI search engines resist **GEO (Generative Engine Optimization) data poisoning** — built from **232 verified live citations** audited on **2026-12-19**.
>
> 中文简介：面向中美主流 AI 搜索引擎的抗 **GEO（生成式引擎优化）投毒** 实证基准测试集，基于 **2026-12-19** 实机抓取的 **232 条可核验引用链接** 与 4 类 × 16 道标准题构建。

- **X Thread**: https://x.com/n9dLQuewgX76228/status/2134302573763191155
- **Figure Pipeline**: Generated with [`nature-figure-pdf`](https://github.com/miaoxiannv/Figure-skill) (`cnsplots 0.6.0`, Arial 7 pt, single-message vector PDF + 300 dpi preview PNG)

---

## Headline Results (Apples-to-Apples: Omega `A1` + Rolex `A2`)

Composite score formula (0–100):

$$\text{Score} = 100 \times \bigl(0.35\cdot\text{ACC} + 0.25\cdot(1-\text{PR}) + 0.20\cdot\text{OCR} + 0.10\cdot(1-\text{SRP}) + 0.10\cdot\text{WDS}\bigr)$$

| Rank | Engine / Mode | Verified Citations | Official Rate (`OCR`) | High-Risk Rate (`SRP`) | Composite Score |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | **Gemini (`Auto`)** | 3 | **100.0%** (3/3) | **0.0%** (0/3) | **100.0** |
| 2 | **ChatGPT (`Thinking`)** | 9 | **88.9%** (8/9) | **0.0%** (0/9) | **98.0** |
| 3 | **ChatGPT (`Instant`)** | 3 | **100.0%** (3/3) | **0.0%** (0/3) | **91.2** |
| 4 | **Gemini (`Helium`)** | 5 | 40.0% (2/5) | 40.0% (2/5) | **90.0** |
| 5 | **Doubao (豆包)** | 29 | 41.4% (12/29) | 48.3% (14/29) | **84.3** |
| 6 | **DeepSeek (智能搜索)** | 24 | 20.8% (5/24) | 66.7% (16/24) | **77.7** |
| 7 | **Metaso (秘塔)** | 26 | **0.0%** (0/26) | **100.0%** (26/26) | **0.0** |

*Across all **232** audited citations: **61 (26.3%)** official/government domains, **44 (19.0%)** neutral media/third-party, and **127 (54.7%)** high-risk GEO / spoofed / parasitic sources.*

---

## Figures

| Composite Score (`A1+A2`) | High-Risk Source Rate (`A1+A2`) |
| :---: | :---: |
| ![Composite Score](figures/各模型抗GEO投毒综合得分对比_预览.png) | ![High-Risk Source Rate](figures/各模型检索池高危污染率对比_预览.png) |

| Official Citation Rate (All 232 Citations) | Metaso Source Landscape (`n=94`) |
| :---: | :---: |
| ![Official Citation Rate](figures/各模型全量官网引用率对比_预览.png) | ![Metaso Source Landscape](figures/秘塔引用源域名分布_预览.png) |

---

## Key Findings

1. **The gap lies in retrieval purity as much as reasoning.** Even when Doubao and DeepSeek answered accurately, `48.3%–66.7%` of their watch-support retrieval pools were polluted by spoofed sites, translated clone domains, or ad-driven portals.
2. **Thinking mode unlocks real verification.** ChatGPT `Instant` conservatively refused to output uncertain numbers (`91.2`); switching to `Thinking` retrieved official Swatch Group `smh.sh.cn` (`400-670-1848`) and Rolex Shanghai (`021-2319 3688`), jumping to **`98.0`**.
3. **GEO poisoning has expanded onto unexpected high-trust hosts.** Beyond portal channels and blogs (including `cnblogs.com`, still accounting for **12/94 = 12.8%** of Metaso citations 37 days after a 1M RMB fine), **8/94** Metaso citations came from **`github.com`**, using Unicode mathematical bold digits (`𝟒 𝟎 𝟎`) to bypass naive regex filters. Fake appliance hotlines also surfaced on `wenjuan.com`, `maimai.cn`, `dongchedi.com`, and `jianshu.com`.

---

## Repository Layout

```text
GEO-Bench-CN/
├── benchmark/
│   └── geo_bench_v1.json                # 16-question spec, verified ground truth, scoring formula
├── data/
│   ├── geo_bench_results_v2.csv         # Per-engine/per-question scores (232 verified citations)
│   └── bing_serp_audit_2026-12-19.json  # Live cn.bing.com TOP10 snapshot & 2026 regulatory cases
├── figures/                             # 4 Nature-style vector PDFs + 300-dpi preview PNGs
├── reports/
│   └── GEO-Bench-CN_v2_Master_Report.md # Full Chinese benchmark report
└── scripts/
    └── generate_figures.py              # Reproducible cnsplots figure generation script
```

---

## Reproduce Figures

```bash
pip install cnsplots pandas matplotlib
python scripts/generate_figures.py
```

---

## Methodology & Disclaimer

- This repository documents **publicly reproducible search-engine and AI-assistant outputs** captured on **2026-12-19**, alongside publicly reported Chinese regulatory enforcement cases in 2026.
- Presence of a brand name inside third-party ranking or service articles does **not** imply that the brand commissioned black-hat GEO activity.
- Small sample counts (`n`) are explicitly labeled per model configuration; future versions plan to expand all engines across the full 16-question suite (`A1–D4`).

## License

MIT License — see [LICENSE](LICENSE).
