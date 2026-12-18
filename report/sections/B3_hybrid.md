# B3. Hybrid Systems

<!-- Issue #7. Owner: Izzuan (Member 2) -->

## Architecture

The hybrid system combines three different types of classifier (`report/figures/B3_architecture.png`). Each digit image is represented by 64 pixel features, scaled with a StandardScaler fitted on the training data only. The scaled features go to a Decision Tree, a K-Nearest Neighbours classifier and a Logistic Regression model, all trained on the same 576 training images. A voting step then combines their outputs into the final class. The three models were chosen because they learn in different ways: the tree uses axis-aligned splits, KNN compares local distances and Logistic Regression draws a linear boundary. The value of k for KNN was chosen from 3, 5, 7 and 9 with 5-fold cross-validation on the training set, and k = 3 had the best macro F1 (0.9913).

## Hard vs soft voting

Hard voting takes the class predicted by most of the three models. Soft voting averages the predicted class probabilities and picks the class with the highest average, so a confident model counts for more than an unsure one. We also tried weighted soft voting with weights [1, 1, 1], [1, 2, 2] and [1, 2, 3] for (Decision Tree, KNN, Logistic Regression). In cross-validation on the training set, hard voting scored 0.9930 macro F1 and soft voting scored 0.9965. The weights [1, 1, 1] and [1, 2, 2] tied at 0.9965, and [1, 2, 3] scored 0.9948. Soft voting was chosen as the final ensemble, with equal weights, and the choice used the training data only, not the test set.

## Results

| Model | Test accuracy | Precision (macro) | Recall (macro) | F1 (macro) |
|---|---|---|---|---|
| Decision Tree | 0.9444 | 0.9459 | 0.9444 | 0.9446 |
| KNN (k = 3) | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Logistic Regression | 0.9931 | 0.9932 | 0.9931 | 0.9931 |
| Hard voting | 0.9931 | 0.9932 | 0.9931 | 0.9931 |
| Soft voting | 0.9931 | 0.9932 | 0.9931 | 0.9931 |
| Weighted soft voting | 0.9931 | 0.9932 | 0.9931 | 0.9931 |

All three ensembles beat the Decision Tree clearly, but none of them beat KNN, which classified all 144 test images correctly (`report/figures/B3_model_comparison.png`). The final soft voting model made one error, a digit 1 predicted as 4 (`report/figures/B3_confusion_ensemble.png`).

## Does combining improve recognition?

In this case, combining did not improve on the best single model. It did improve on the weakest one, because the vote corrected seven mistakes that only the Decision Tree made. The reason is diversity. Combining models helps when each model is accurate and they make different errors. Here, KNN and Logistic Regression disagree on only 0.69% of the test images, so they behave almost the same way. The Decision Tree disagrees with each of them on 5.56%, so it is the only source of diversity, but it is also the weakest model. The oracle accuracy, where at least one model is correct, is 100%, and no image was wrong for all three. The one remaining error was an image that both the Decision Tree and Logistic Regression got wrong, and their two votes outvoted the correct KNN. The gap between KNN and the ensemble is a single image out of 144, so it may just be chance. Soft voting was still kept as the final model because it had the best cross-validation score, and the weights and hyperparameters were tuned with training cross-validation only. A voting system would probably help more on a harder problem, or with models that are equally strong but make different mistakes.