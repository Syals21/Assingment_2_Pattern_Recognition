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

TODO (issue #1): implement everything below.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "report" / "figures"
RESULTS_DIR = ROOT / "results"

RANDOM_STATE = 42
CHOSEN_K = 3          # placeholder until issue #10 chooses K
CLASSES = None        # TODO (#1): e.g. [0, 1, 4, 7]

# TODO (#1): load data, keep CLASSES, remove duplicates
# TODO (#1): X_train_raw, X_test_raw, y_train, y_test = train_test_split(..., test_size=0.2, stratify=y, random_state=RANDOM_STATE)
# TODO (#1): X_train, X_test = StandardScaler fitted on X_train_raw only
# TODO (#1): X_clust, y_clust
# TODO (#1): class_names, feature_names


def evaluate(model, X, y):
    """TODO (#1): return dict(accuracy, precision_macro, recall_macro, f1_macro)."""
    raise NotImplementedError


def pca_2d(X):
    """TODO (#1): return 2-D PCA projection of X (PCA fitted once on X_clust)."""
    raise NotImplementedError


def save_fig(name):
    """TODO (#1): save current matplotlib figure to FIG_DIR / f"{name}.png" at dpi 150."""
    raise NotImplementedError


if __name__ == "__main__":
    # TODO (#1): print shapes and class counts as a self-test
    print("common.py not implemented yet (see issue #1)")
