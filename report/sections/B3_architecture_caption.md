# B3. Architecture Diagram Caption

<!-- Issue #8. Owner: Izzuan (Member 2) -->

## Caption

Figure: Architecture of the hybrid voting system. A handwritten digit image is represented by 64 pixel features and scaled with a StandardScaler fitted on the training data only. The scaled features go to three different base classifiers trained on the same training set: a Decision Tree, K-Nearest Neighbours (k = 3) and Logistic Regression. Each classifier outputs class probabilities, which the soft voting combiner averages with equal weights, and the class with the highest average becomes the final prediction. The value of k, the voting type and the weights were chosen with 5-fold cross-validation on the training set only.