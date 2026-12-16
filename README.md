# STTHK 3013 Pattern Recognition & Analysis: Group Assignment 2

Ensemble learning (Topic 7) and clustering (Topic 8) on one labelled public dataset.
**Submission:** 20 Dec 2026, before 11:59 pm, via UUM Learning Portal (`final.ipynb` + `report/final_report.pdf`).

## Dataset
- **Name:** _TBD (decided in issue #1)_
- **Source / link:** _TBD_
- **Classes used:** _TBD_ and the reason
- **Citation:** _TBD_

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
| Member 1 | #1 Setup, #2 A1, #3 A2, #4 B1, #5 Merge final notebook |
| Member 2 | #6 B2 Bagging, #7 B3 Voting, #8 Architecture diagram, #9 Final check |
| Member 3 | #10 C1 K-Means, #11 C3 Hierarchical, #12 Report assembly |
| Member 4 | #13 C2 SOM, #14 C4 FCM, #15 Clustering comparison |
