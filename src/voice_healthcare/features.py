"""Feature pipeline for the intent classifier (TF-IDF baseline)."""
from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline


def build_text_pipeline() -> Pipeline:
    return Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=20_000,
                    sublinear_tf=True,
                    lowercase=True,
                    strip_accents="unicode",
                ),
            )
        ]
    )
