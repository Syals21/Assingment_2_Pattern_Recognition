# Conclusion

<!-- Issue #12. Owner: Syals21 (Member 3) -->

This project applied ensemble learning and clustering to one dataset: 720 images of the handwritten digits 0, 1, 4 and 7, each described by 64 pixel features.

**Ensemble learning (Part B).** Bagging improved clearly on a single Decision Tree. With 30 trees, test accuracy rose from 94.4 % to 96.5 % and the number of errors fell from 8 to 5 out of 144. The voting system of a Decision Tree, KNN and Logistic Regression reached 99.3 %, also well above the single tree. It did not beat its best member: KNN alone classified all 144 test images correctly. Combining models helps most when they are all accurate and make different errors. Here KNN and Logistic Regression behaved almost identically, so there was little left to correct. Soft voting had the best cross-validation score on the training set (macro F1 0.9965), and the gap to KNN is a single test image, so the test set is too small to rank the two with confidence.

**Clustering (Part C).** The digits form natural groups that can be found without labels. K-Means++ with K = 4 was the most suitable method: it placed 98.1 % of the images with their own digit (ARI 0.949). The SOM came close (ARI 0.942) and showed how writing styles relate, but its result depends on the random seed. Hierarchical clustering worked only with Ward linkage and joined most ones with the fours at K = 4. Fuzzy C-Means was the only method to show how uncertain each assignment is, although with m = 2 it had to be run on two PCA components instead of all 64 features.

**Overall.** The two parts find different hard cases. In K-Means++ clustering, most mistakes are 4s grouped with 7s or 1s, while in classification most of the few remaining errors involve the digit 1. The main limitations are the small test set, the use of four digits instead of ten, and the different input used for Fuzzy C-Means. Future work could repeat the comparison on all ten digits and on images of higher resolution.
