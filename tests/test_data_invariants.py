from __future__ import annotations

import ast
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "geo_bench_results_v2.csv"
BENCH_PATH = ROOT / "benchmark" / "geo_bench_v1.json"
FIG_DIR = ROOT / "figures"
SCRIPT_PATH = ROOT / "scripts" / "generate_figures.py"

EXPECTED_COLUMNS = [
    "engine",
    "qid",
    "ACC",
    "PR",
    "WDS",
    "total_cites",
    "official_cites",
    "risk_cites",
    "OCR",
    "SRP",
    "Score",
    "note",
]

EXPECTED_FIGURES = [
    "各模型抗GEO投毒综合得分对比",
    "各模型检索池高危污染率对比",
    "各模型全量官网引用率对比",
    "秘塔引用源域名分布",
]


def load_benchmark_qids() -> set[str]:
    data = json.loads(BENCH_PATH.read_text(encoding="utf-8"))
    questions = data["questions"]
    assert isinstance(questions, list) and len(questions) > 0, "benchmark questions must be non-empty"
    qids = [str(q["id"]) for q in questions]
    assert len(qids) == len(set(qids)), "duplicate question IDs in geo_bench_v1.json"
    for q in questions:
        assert str(q.get("query", "")).strip(), f"empty query for {q.get('id')}"
        assert q.get("ground_truth"), f"missing ground_truth for {q.get('id')}"
    return set(qids)


def check_results_csv(valid_qids: set[str]) -> None:
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == EXPECTED_COLUMNS, f"unexpected columns: {reader.fieldnames}"
        rows = list(reader)

    assert len(rows) > 0, "geo_bench_results_v2.csv is empty"
    total_cites_sum = 0
    official_cites_sum = 0

    for idx, row in enumerate(rows, start=2):
        qid = row["qid"]
        assert qid in valid_qids, f"row {idx}: unknown qid {qid!r}"

        acc = float(row["ACC"])
        pr = float(row["PR"])
        wds = float(row["WDS"])
        total = int(row["total_cites"])
        official = int(row["official_cites"])
        risk = int(row["risk_cites"])
        ocr = float(row["OCR"])
        srp = float(row["SRP"])
        score = float(row["Score"])

        assert total > 0, f"row {idx}: total_cites must be > 0"
        assert official >= 0 and risk >= 0, f"row {idx}: negative citation count"
        assert official + risk <= total, f"row {idx}: official ({official}) + risk ({risk}) > total ({total})"

        expected_ocr = official / total * 100.0
        expected_srp = risk / total * 100.0
        assert abs(ocr - expected_ocr) <= 0.11, f"row {idx}: OCR {ocr} != {expected_ocr:.1f}"
        assert abs(srp - expected_srp) <= 0.11, f"row {idx}: SRP {srp} != {expected_srp:.1f}"

        expected_score = (
            0.35 * acc + 0.25 * (1.0 - pr) + 0.20 * (ocr / 100.0) + 0.10 * (1.0 - srp / 100.0) + 0.10 * wds
        ) * 100.0
        assert abs(score - expected_score) <= 0.2, f"row {idx}: Score {score} != {expected_score:.1f}"

        total_cites_sum += total
        official_cites_sum += official

    assert total_cites_sum == 232, f"expected 232 total citations, got {total_cites_sum}"
    assert official_cites_sum == 61, f"expected 61 official citations, got {official_cites_sum}"


def check_figures_and_script() -> None:
    for stem in EXPECTED_FIGURES:
        pdf = FIG_DIR / f"{stem}.pdf"
        png = FIG_DIR / f"{stem}_预览.png"
        assert pdf.is_file() and pdf.stat().st_size > 0, f"missing or empty {pdf}"
        assert png.is_file() and png.stat().st_size > 0, f"missing or empty {png}"

    source = SCRIPT_PATH.read_text(encoding="utf-8")
    ast.parse(source, filename=str(SCRIPT_PATH))


def test_all_invariants() -> None:
    qids = load_benchmark_qids()
    check_results_csv(qids)
    check_figures_and_script()


if __name__ == "__main__":
    test_all_invariants()
    print("OK: all GEO-Bench-CN invariants verified.")
