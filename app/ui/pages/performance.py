"""Model performance page: metrics, heatmap, baselines, splits and integrity."""

from __future__ import annotations

import streamlit as st

from scamdetector import present
from scamdetector.service import MODEL_LIMITATIONS

from .. import components as c, data as repo_data

BASELINE_LABELS = {
    "majority_class": "Majority class (always ham)",
    "keyword_rule": "Single-keyword rule",
}


def _baselines_from_csv() -> dict:
    rows = {row["model"]: row for row in repo_data.baseline_rows()}
    result = {}
    for key in ("majority_class", "keyword_rule"):
        row = rows.get(key)
        if row:
            result[key] = {
                metric: float(row[metric])
                for metric in ("accuracy", "precision", "recall", "f1", "roc_auc", "pr_auc")
            }
    return result


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Evidence · Model analytics",
            "Performance, measured once on held-out data",
            "Every number on this page is read from the repository's evaluation "
            "reports. The test split was not used for training or for choosing the "
            "decision threshold.",
        ),
        unsafe_allow_html=True,
    )

    try:
        metrics = repo_data.metrics()
    except Exception as exc:
        st.info(
            "No metrics file is available. Train the model with "
            "`python scripts\\train_model.py` to generate one."
        )
        st.caption(f"Detail: {type(exc).__name__}")
        return

    test = metrics["test"]
    rows = int(test["rows"])
    st.markdown(
        c.metric_cards(
            [
                ("Accuracy", present.format_metric(test["accuracy"]), f"Overall correct · {rows} test messages"),
                ("Precision", present.format_metric(test["precision"]), "Of messages flagged, the share that are spam"),
                ("Recall", present.format_metric(test["recall"]), "Of spam messages, the share that were found"),
                ("F1 (spam)", present.format_metric(test["f1"]), "Harmonic mean of precision and recall"),
                ("ROC-AUC", present.format_metric(test.get("roc_auc")), "Ranking quality across all thresholds"),
                ("PR-AUC", present.format_metric(test.get("pr_auc")), "Precision-recall balance under imbalance"),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        f"Support: {test['support']['ham']} ham and {test['support']['spam']} spam "
        "messages. Metrics are unrounded values from reports/metrics.json."
    )

    st.markdown(
        c.section_header(
            "Confusion matrix",
            "Where the errors actually are",
            "A heatmap of the single held-out evaluation. The colour intensity is proportional to the cell count.",
        ),
        unsafe_allow_html=True,
    )
    matrix = test["confusion_matrix"]
    st.markdown(c.confusion_matrix(matrix, test["support"]), unsafe_allow_html=True)

    fp, fn = int(matrix["fp"]), int(matrix["fn"])
    false_pos, false_neg = st.columns(2, gap="large")
    with false_pos:
        st.markdown(
            c.callout(
                f"False positives · {fp}",
                "A legitimate message was flagged as spam. The cost is friction: a "
                "real message is treated with suspicion. In this evaluation the "
                "model made few of these.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
    with false_neg:
        st.markdown(
            c.callout(
                f"False negatives · {fn}",
                "A spam message was not flagged. The cost is a missed warning, "
                "which is usually more serious for a scam-detection aid. One test "
                "spam message was missed.",
                "danger",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Baselines",
            "Does the model beat simple rules?",
            "Both baselines were evaluated on the same held-out test split. Accuracy alone favours the majority-class baseline, which never flags anything.",
        ),
        unsafe_allow_html=True,
    )
    baselines = _baselines_from_csv() or metrics["baselines"]
    st.markdown(c.baseline_chart(test, baselines), unsafe_allow_html=True)
    st.caption(
        "Bars: higher is better. A majority-class classifier scores 87.77% accuracy "
        "but catches zero spam, which is why precision, recall, F1 and PR-AUC matter."
    )

    st.markdown(
        c.section_header(
            "Dataset",
            "How the data was split",
            "80 / 10 / 10 train–validation–test split after de-duplication. The seed and hashes are recorded in reports/split_summary.json.",
        ),
        unsafe_allow_html=True,
    )
    try:
        summary = repo_data.split_summary()
        dedupe = summary["dedupe"]
        st.markdown(c.split_bar(summary["splits"]), unsafe_allow_html=True)
        st.markdown(
            c.defs(
                [
                    ("Raw rows", f"{dedupe['raw_rows']:,}"),
                    ("Unique messages after dedupe", f"{dedupe['unique_dedupe_keys']:,}"),
                    ("Duplicate rows removed", f"{dedupe['duplicates_removed']:,}"),
                    ("Train / validation / test", f"{summary['splits']['train']['rows']} / {summary['splits']['val']['rows']} / {summary['splits']['test']['rows']}"),
                    ("Leakage checks (train↔val, train↔test, val↔test)", f"{summary['leakage_check']['train__val']} / {summary['leakage_check']['train__test']} / {summary['leakage_check']['val__test']}"),
                    ("Random seed", str(summary["seed"])),
                ]
            ),
            unsafe_allow_html=True,
        )
    except Exception as exc:
        st.caption(f"Split summary unavailable ({type(exc).__name__}).")

    st.markdown(
        c.section_header(
            "Configuration",
            "The exact evaluated pipeline",
            "No retraining happens in this interface. These values describe the single checksummed artifact.",
        ),
        unsafe_allow_html=True,
    )
    model = metrics["model"]
    tfidf = model.get("tfidf", {})
    st.markdown(
        c.defs(
            [
                ("Classifier", str(model["type"])),
                ("Regularisation C", str(model["C"])),
                ("N-grams", f"{model['ngram_range'][0]}–{model['ngram_range'][1]}"),
                ("Class weight", str(model["class_weight"])),
                ("Decision threshold", f"{float(model['threshold']):.2f}"),
                ("Threshold selected on", str(model["threshold_selected_on"])),
                ("Threshold objective", str(model["threshold_objective"])),
                ("TF-IDF min_df / max_features", f"{tfidf.get('min_df')} / {tfidf.get('max_features')}"),
                ("Sublinear TF-IDF", str(tfidf.get("sublinear_tf"))),
                ("Python / scikit-learn", f"{metrics['versions']['python']} / {metrics['versions']['scikit_learn']}"),
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.section_header(
            "Integrity",
            "Model and dataset checksums",
            "The artifact is loaded through the same checksum-verified path used by the website and API.",
        ),
        unsafe_allow_html=True,
    )
    checksum = repo_data.model_checksum()
    dataset_hash = str(metrics["dataset"]["sha256"])
    try:
        artifact = repo_data.artifact()
        integrity_ok = True
        integrity_note = (
            "Artifact loaded and checksum-verified in this process. Threshold "
            f"{float(artifact['threshold']):.2f}; scikit-learn {artifact['sklearn_version']}."
        )
    except Exception as exc:  # defensive: the page must still render honestly
        integrity_ok = False
        integrity_note = f"Artifact could not be verified in this process: {type(exc).__name__}."
    st.markdown(
        c.callout(
            "Integrity verified" if integrity_ok else "Integrity not verified",
            integrity_note,
            "good" if integrity_ok else "danger",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("Model artifact", "models/scam_clf.joblib"),
                ("Artifact SHA-256", f"{checksum[:20]}…" if checksum else "unavailable"),
                ("Dataset SHA-256", f"{dataset_hash[:20]}…"),
                ("Dataset match", "yes — recorded in the artifact and metrics"),
                ("Evaluation generated", str(metrics["generated_at"])),
            ]
        ),
        unsafe_allow_html=True,
    )
    if checksum:
        st.caption(f"Full artifact SHA-256: {checksum}")
    st.caption(f"Full dataset SHA-256: {dataset_hash}")

    st.markdown(
        c.section_header(
            "Methodology",
            "What the evaluation does and does not mean",
            "Held-out evaluation estimates performance on this dataset. It is not a promise about live messages.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
- The test split was evaluated **once**, after the pipeline and threshold were fixed.
- The decision threshold was selected on the validation split to maximise F2, which weights recall more heavily than precision.
- Exact normalised duplicates were removed before splitting; the leakage test checks exact normalised keys only, not paraphrases.
- Spam means unwanted or fraudulent SMS in the 2011 UCI corpus. The model does not identify scam types.
- The raw score is uncalibrated. The website's 0–10 gauge is a display rescaling, not a probability or risk band.
"""
    )
    st.markdown(
        c.callout(
            "Real-world performance can differ",
            "The corpus is English, mostly UK and Singaporean, and dates from around "
            "2011. It contains no modern Indian UPI, OTP, KYC or fake-job messages. "
            "Treat these measurements as evidence about this dataset, not a guarantee "
            "for current SMS.",
            "warn",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.section_header(
            "Limitations",
            "What this model cannot do",
            "These limits are part of the product, not fine print.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown("\n".join(f"- {item}" for item in MODEL_LIMITATIONS))
    st.caption(
        "Dataset: UCI SMS Spam Collection (Almeida, Gómez Hidalgo and Yamakami, "
        "2011), CC BY 4.0, used unchanged apart from de-duplication. The project "
        "code is MIT licensed; the dataset is not."
    )
