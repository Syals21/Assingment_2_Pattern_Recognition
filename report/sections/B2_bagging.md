# B2. Bagging

<!-- Issue #6. Owner: Izzuan (Member 2) -->

## Method

Bagging (bootstrap aggregating; Breiman, 1996) trains many learners on bootstrap samples of the training set, as shown in B1, and combines their predictions by majority vote. We compared a single Decision Tree with bagging using 10 and 30 Decision Trees. All models were trained on the same 576 training images with `random_state = 42`, and the bagging models used `oob_score=True`. The test set was only used for the final evaluation.

## Model selection

The best bagging model was chosen with 5-fold stratified cross-validation on the training set, scored with macro F1. The single tree scored 0.9379 ± 0.0274, bagging with 10 trees scored 0.9809 ± 0.0085 and bagging with 30 trees scored 0.9844 ± 0.0066. Bagging with 30 trees was selected because it had the highest mean and the lowest spread. The OOB scores agreed with this choice, at 0.9479 for 10 trees and 0.9740 for 30 trees. The 10-tree score is slightly too low, because 5 of the 576 training images were never out of bag and so have no OOB vote.

## Results

| Model | Test accuracy | Precision (macro) | Recall (macro) | F1 (macro) |
|---|---|---|---|---|
| Decision Tree | 0.9444 | 0.9459 | 0.9444 | 0.9446 |
| Bagging (10 trees) | 0.9653 | 0.9654 | 0.9653 | 0.9651 |
| Bagging (30 trees) | 0.9653 | 0.9656 | 0.9653 | 0.9652 |

Bagging beat the single tree on every metric by about two percentage points. The 10-tree and 30-tree models were almost tied on the test set, so the extra trees gave very little gain here, although cross-validation still favoured 30 trees.

## Confusion matrices

The single tree made 8 errors out of 144 test images, while bagging with 30 trees made 5 (`report/figures/B2_confusion_matrices.png`). Bagging fixed all the mistakes on digit 7 (36 out of 36 correct), where the tree had predicted three of the 7s as 1 or 4. Most of the remaining errors involve digit 1, for example two 1s predicted as 0 and one predicted as 4. A slanted 1 with a tail can look like other digits, which makes it the hardest class.

## Variance and stability

A fully grown tree has low bias but high variance, because small changes in the data can change its splits a lot. Averaging many trees trained on different bootstrap samples reduces this variance. We repeated training with 10 random seeds (`report/figures/B2_stability_boxplot.png`). The mean test accuracy was 0.9424 for the single tree, 0.9611 for 10 trees and 0.9639 for 30 trees, with standard deviations of 0.0034, 0.0059 and 0.0029. Bagging with 30 trees was both the most accurate and the most stable, and 10 trees varied slightly more than the single tree, so a small ensemble is not automatically steadier. The single tree's low spread should be read carefully. Changing the seed only changes how ties between equal splits are broken, so it hides how sensitive a tree is to its training data. That sensitivity appeared in B1, where trees trained on different samples disagreed on 6.2% of the test images.

To measure it directly, we trained each model on 20 training sets resampled from the training data. The model's own seed stayed fixed, so only the data changed.

| Model | Mean test accuracy | Std of accuracy | Predictions that change |
|---|---|---|---|
| Decision Tree | 0.9229 | 0.0174 | 10.2 % |
| Bagging (10 trees) | 0.9535 | 0.0130 | 4.4 % |
| Bagging (30 trees) | 0.9583 | 0.0135 | 3.7 % |

Between two resampled training sets, the single tree changed its prediction for 10.2 % of the test images on average, against 4.4 % with 10 trees and 3.7 % with 30 trees. This is the variance reduction that bagging is designed to give. Going from 10 to 30 trees added little, and the standard deviation of accuracy did not fall further. The accuracies are lower than in the main results because each resampled set leaves out about 37 % of the training images.

## Computational cost

We timed each model on one CPU core and took the median of 20 runs.

[[B2_COST_TABLE]]

Training time grows almost in proportion to the number of trees: about 10 times the single tree's time for 10 trees and roughly 25 to 30 times for 30 trees. Prediction is also slower, because every tree has to vote. The trees are independent, so they can be trained in parallel with `n_jobs=-1`, but on this small dataset starting the parallel workers takes a large part of the time. Even 30 trees train in about a tenth of a second, so the better accuracy and stability cost very little here.
