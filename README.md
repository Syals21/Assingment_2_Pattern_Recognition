# STTHK 3013 Pattern Recognition & Analysis: Group Assignment 2

Ensemble learning (Topic 7) and clustering (Topic 8) on one labelled public dataset.
**Submission:** 20 Dec 2026, before 11:59 pm, via UUM Learning Portal (`final.ipynb` + `report/final_report.pdf`).

## Dataset
- **Name:** UCI Optical Recognition of Handwritten Digits
- **Source / link:** UCI Machine Learning Repository, https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits (also on Kaggle). We load it with `sklearn.datasets.load_digits`, which ships the 1,797-image test portion of the UCI data: 8×8 images, 64 pixel features with values 0–16, 10 classes, no missing values.
- **Classes used:** digits **0, 1, 4 and 7** (720 samples, about 180 per class; split 576 train / 144 test).
  **Reason:** Part C tests only K = 2–5 clusters. With all 10 digits, no K in that range can match the true classes. Four visually distinct digits let K-Means, SOM, hierarchical clustering and FCM recover real classes, keep the plots readable, and keep SOM, hierarchical and FCM fast. The same subset is used for Part B, so both topics use one dataset.
- **Citation:** Alpaydin, E., & Kaynak, C. (1998). *Optical recognition of handwritten digits* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C50P49

`python common.py` prints the shapes and class counts as a self-test.

## Setup (once per member)
1. Install Python 3.11+ and VS Code (with the Python and Jupyter extensions), or Jupyter.
2. Clone this repo and open the folder.
3. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
4. Open a notebook in `notebooks/` and select the Python kernel.

## Folder structure
```
common.py                     shared data loading, split, scaling, helpers (issue #1)
requirements.txt
notebooks/
  A_data_preparation.ipynb    A1 + A2      (issues #2, #3)
  B1_bootstrapping.ipynb      B1           (issue #4)
  B2_bagging.ipynb            B2           (issue #6)
  B3_hybrid.ipynb             B3           (issue #7)
  C1_kmeans.ipynb             C1           (issue #10)
  C2_som.ipynb                C2           (issue #13)
  C3_hierarchical.ipynb       C3           (issue #11)
  C4_fcm.ipynb                C4           (issue #14)
  C_comparison.ipynb          C4 summary   (issue #15)
final.ipynb                   merged notebook for submission (issue #5)
tools/build_final.py          rebuilds final.ipynb from the notebooks (issue #5)
results/                      JSON/CSV results shared between issues
report/
  sections/                   report text, one markdown file per section
  figures/                    saved plots (PNG, dpi 150)
  final_report.pdf            final report (issue #12)
```

## Workflow
- Each task is a GitHub issue with full instructions. Work only on files your issue owns.
- Branch name: `issue-<number>-<short-name>` (e.g. `issue-6-bagging`).
- Before opening a pull request: **Restart kernel & Run All** must pass. Commit notebooks **with outputs**.
- Pull request description must include `Closes #<number>`; ask one teammate to review.

## Rules from the brief
- One dataset and the same 80:20 split for everything; scaler fitted on training data only.
- Never use the test set to choose models, hyperparameters or weights; use cross-validation on the training set.
- Clustering uses `X_clust` (no labels); `y_clust` only for interpretation afterwards.

## Task ownership
| Member | Issues |
|---|---|
| Member 1 | #1 SETUP, #2 A1, #3 A2, #4 B1, #5 FINAL-1 (merge notebook) |
| Member 2 | #6 B2, #7 B3a (voting), #8 B3b (diagram), #9 FINAL-2 (final check) |
| Member 3 | #10 C1 (K-Means, choose K), #11 C3, #12 FINAL-3 (report) |
| Member 4 | #13 C2, #14 C4a (FCM), #15 C4b (comparison) |
