"""Shared setup for every notebook in this project (owned by issue #1).

Every notebook in notebooks/ starts with:

    import sys, os
    sys.path.insert(0, os.path.abspath(".."))
    from common import *

Contract (names and shapes must NOT change once agreed):

    RANDOM_STATE                        int, 42; use for every random_state / seed
    CHOSEN_K                            int, number of clusters (placeholder 3; set by issue #10)
    CLASSES                             list of class labels kept from the dataset
    X_train, X_test, y_train, y_test    80:20 stratified split, scaled (scaler fitted on X_train only)
    X_train_raw, X_test_raw             same split before scaling
    X_clust                             scaled feature matrix for ALL clustering methods (no labels)
    y_clust                             labels aligned with X_clust, for interpretation only
    class_names, feature_names          lists of str
    evaluate(model, X, y)               -> dict(accuracy, precision_macro, recall_macro, f1_macro)
    pca_2d(X)                           -> (n, 2) PCA projection (PCA fitted on X_clust)
    save_fig(name)                      saves current figure to report/figures/<name>.png (dpi 150)

Extra names for Part A (issues #2 and #3), read-only:

    X_original, y_original              the selected classes BEFORE cleaning (duplicates still in)
    X_clean, y_clean                    the selected classes AFTER cleaning, unscaled
    N_MISSING, N_DUPLICATES_REMOVED     what the cleaning step found
    scaler, clust_scaler, pca           the fitted StandardScaler / StandardScaler / PCA objects

Dataset: UCI Optical Recognition of Handwritten Digits (scikit-learn's load_digits),
digits 0, 1, 4 and 7 only. See README.md for the source, citation and reason.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "report" / "figures"
RESULTS_DIR = ROOT / "results"

RANDOM_STATE = 42
CHOSEN_K = 4          # chosen in issue #10 (C1): elbow + silhouette + 4 digit classes; see notebooks/C1_kmeans.ipynb
CLASSES = [0, 1, 4, 7]  # 4 visually distinct digits, so K = 2..5 in Part C can match real classes

# ---------------------------------------------------------------------------
# 1. Load the data and keep only CLASSES
# ---------------------------------------------------------------------------
_digits = load_digits()
_keep = np.isin(_digits.target, CLASSES)
X_original = _digits.data[_keep].astype(float)   # (n, 64) pixel intensities 0..16
y_original = _digits.target[_keep]
feature_names = list(_digits.feature_names)      # "pixel_0_0" ... "pixel_7_7"
class_names = [str(c) for c in CLASSES]

# ---------------------------------------------------------------------------
# 2. Cleaning: missing values and exact duplicate rows
# ---------------------------------------------------------------------------
N_MISSING = int(np.isnan(X_original).sum())
if N_MISSING:
    raise ValueError(f"Found {N_MISSING} missing values; add an imputation step here.")

_df = pd.DataFrame(X_original, columns=feature_names)
_df["target"] = y_original
_dup_mask = _df.duplicated(keep="first").to_numpy()   # identical pixels AND label
N_DUPLICATES_REMOVED = int(_dup_mask.sum())
X_clean = X_original[~_dup_mask]
y_clean = y_original[~_dup_mask]

# ---------------------------------------------------------------------------
# 3. 80:20 stratified train/test split (the same split for every classifier)
# ---------------------------------------------------------------------------
X_train_raw, X_test_raw, y_train, y_test = train_test_split(
    X_clean, y_clean, test_size=0.2, stratify=y_clean, random_state=RANDOM_STATE
)

# ---------------------------------------------------------------------------
# 4. Scaling for classification: fitted on the TRAINING data only (no leakage)
# ---------------------------------------------------------------------------
scaler = StandardScaler().fit(X_train_raw)
X_train = scaler.transform(X_train_raw)
X_test = scaler.transform(X_test_raw)

# ---------------------------------------------------------------------------
# 5. Clustering matrix: all cleaned samples, labels removed, scaled
# ---------------------------------------------------------------------------
clust_scaler = StandardScaler().fit(X_clean)
X_clust = clust_scaler.transform(X_clean)
y_clust = y_clean.copy()   # for interpretation AFTER clustering only

# PCA used only for 2-D plots; fitted once on X_clust so every plot shares the same axes
pca = PCA(n_components=2, random_state=RANDOM_STATE).fit(X_clust)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def evaluate(model, X, y):
    """Score an already-fitted classifier on (X, y) with the metrics used in Part B."""
    y_pred = model.predict(X)
    return {
        "accuracy": accuracy_score(y, y_pred),
        "precision_macro": precision_score(y, y_pred, average="macro", zero_division=0),
        "recall_macro": recall_score(y, y_pred, average="macro", zero_division=0),
        "f1_macro": f1_score(y, y_pred, average="macro", zero_division=0),
    }


def pca_2d(X):
    """Project X (scaled the same way as X_clust) onto the 2 PCA components fitted on X_clust."""
    return pca.transform(X)


def save_fig(name):
    """Save the current matplotlib figure to report/figures/<name>.png at dpi 150."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    return path


if __name__ == "__main__":
    def _counts(y):
        return dict(zip(*[a.tolist() for a in np.unique(y, return_counts=True)]))

    print(f"Dataset: UCI handwritten digits, classes {CLASSES}")
    print(f"Selected samples (before cleaning): {X_original.shape}")
    print(f"Missing values: {N_MISSING}")
    print(f"Duplicate rows removed: {N_DUPLICATES_REMOVED}")
    print(f"After cleaning: {X_clean.shape}, class counts {_counts(y_clean)}")
    print(f"X_train {X_train.shape}  X_test {X_test.shape}")
    print(f"y_train counts {_counts(y_train)}")
    print(f"y_test  counts {_counts(y_test)}")
    print(f"X_clust {X_clust.shape}  y_clust {y_clust.shape}")
    print(f"Train mean/std after scaling: {X_train.mean():.3f} / {X_train[:, X_train.std(0) > 0].std(0).mean():.3f}")
    print(f"PCA explained variance (2 comps): {pca.explained_variance_ratio_.round(3).tolist()}")
    print(f"pca_2d(X_clust) -> {pca_2d(X_clust).shape}")
    print(f"class_names {class_names}, {len(feature_names)} features, CHOSEN_K={CHOSEN_K}")
