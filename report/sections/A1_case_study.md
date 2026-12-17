# A1. Case Study & Dataset Description

<!-- Issue #2. Owner: wan4qil (Member 1) -->

## Recognition problem

This project addresses **handwritten digit recognition**: given a small scanned image of a single handwritten digit, decide which digit it shows. It has direct practical value: postal services read handwritten postcodes to sort mail, banks read amounts on cheques, and offices digitise handwritten forms. The system must cope with large variation in writing style, stroke thickness and slant, while still separating digits that look alike, such as a 1 and a 7.

## Dataset source

We use the **Optical Recognition of Handwritten Digits** dataset created by E. Alpaydin and C. Kaynak at Boğaziçi University and published in the UCI Machine Learning Repository (Alpaydin & Kaynak, 1998). The digits were extracted from forms filled in by 43 people: 30 wrote the UCI training set and 13 different people wrote the test set. Each 32 × 32 bitmap was divided into non-overlapping 4 × 4 blocks, and the number of "on" pixels in each block was counted, giving an 8 × 8 image of integer values from 0 to 16. We load the data with `sklearn.datasets.load_digits` (Pedregosa et al., 2011), a copy of the UCI test set with 1,797 images of the ten digits. The dataset is licensed under CC BY 4.0.

**Class subset.** We use only the digits **0, 1, 4 and 7** in every part of the project. Part C of the brief tests only K = 2–5 clusters. With all ten digits, no value of K in that range could match the true classes. With four visually distinct digits, a clustering with K = 4 can be compared directly with the real labels, the plots stay readable, and SOM, hierarchical clustering and FCM run quickly.

## Samples, features and classes

After selecting the four digits, the dataset holds **720 samples** with **64 numeric features**. Each feature (`pixel_0_0` to `pixel_7_7`) is the ink intensity of one cell of the 8 × 8 image, an integer from 0 to 16. There are **no missing values and no exact duplicate rows**, so all 720 samples are kept. The four classes are almost perfectly **balanced**, with 178 (digit 0), 182 (digit 1), 181 (digit 4) and 179 (digit 7) samples, or 24.7–25.3 % each. The largest class is only 1.02 times the size of the smallest (`report/figures/A1_class_distribution.png`). Example images (`report/figures/A1_examples.png`) show that the digits are recognisable even at 8 × 8 resolution, but also that writing styles vary within each class, for example 1s drawn with a long flag and 7s drawn with a crossbar.

## How classification addresses the problem

Classification is **supervised**: a model learns from labelled examples how pixel patterns map to digits, then predicts the digit of new, unseen images. In Part B we train on 80 % of the samples and test on the remaining 20 %. We compare a single decision tree, bagging ensembles of 10 and 30 trees, and a hybrid voting system that combines different classifiers. The key question is whether combining several learners recognises digits more accurately and more reliably than one learner alone.

## How clustering addresses the problem

Clustering is **unsupervised**: K-Means, a self-organising map, hierarchical clustering and fuzzy C-means group the images **without seeing the labels**. This shows whether the digits form natural groups in pixel space, which digits are close to each other and easily confused, and which individual images are ambiguous (for example, samples with split fuzzy memberships). The labels are used only afterwards, to interpret the clusters.

Using both approaches on the same data is useful because the labels let us check whether the natural cluster structure actually matches the real digit classes. Where it does not match, this explains why some digits are harder to classify.

## References

Alpaydin, E., & Kaynak, C. (1998). *Optical recognition of handwritten digits* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C50P49

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
