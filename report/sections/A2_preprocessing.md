# A2. Feature Representation & Preprocessing

<!-- Issue #3. Owner: wan4qil (Member 1) -->

## Feature representation

The digits dataset is already numeric, so no feature extraction such as TF-IDF or MFCC is needed. Each 8 × 8 image is flattened row by row into a **64-dimensional vector of pixel intensities** (integers 0–16, where higher means more ink) (`report/figures/A2_feature_vector.png`). Every position has the same meaning in every image, so images can be compared feature by feature: with Euclidean distance in KNN, K-Means, SOM and FCM, or with threshold splits in decision trees. We keep the grey levels instead of binarising them, because they carry information about stroke thickness and position.

**Constant features.** Six border pixels are 0 in all 720 images, and a seventh (`pixel_2_0`) is constant in the training set (`report/figures/A2_pixel_std.png`). We **keep all 64 features**. Trees never split on a constant feature, and after standard scaling these columns become zeros that add nothing to Euclidean distances, so they do no harm. Keeping them also preserves the agreed 64-column shape in `common.py` and allows images to be reshaped to 8 × 8 for plotting.

## Missing values and duplicates

There are **no missing values** among the 46,080 feature values, because the UCI preprocessing program always produces a complete 8 × 8 grid. `common.py` still checks for missing values and raises an error if any appear. We counted exact duplicates **before** removal, both as identical pixels with the same label and as identical pixels with any label (to detect label conflicts). Both counts are **0**, so all 720 samples are kept. Removing duplicates matters because a duplicate in both the training and the test set would inflate test accuracy.

## Train/test split

All classifiers use the **same stratified 80:20 split** (`random_state = 42`): 576 training and 144 test samples. Stratification keeps each digit at about 25 % of both sets (exactly 36 per digit in the test set), so test metrics are not biased by an unlucky class mix, and every team member gets the same split.

## Scaling

We use `StandardScaler`, which transforms each pixel to mean 0 and standard deviation 1. Distance-based methods (KNN, K-Means, SOM, FCM) and Logistic Regression, which uses gradient-based training with a weight penalty, are sensitive to feature scale. Without scaling, high-variance central pixels (std ≈ 6) would dominate edge pixels (std ≈ 1.6). Trees are not affected by scaling. Standardisation was chosen over min–max scaling because all pixels already share the 0–16 range; the goal is to equalise their *spread* (`report/figures/A2_scaling_before_after.png`).

To avoid **data leakage**, the classification scaler is fitted on the **training set only** and then applied to the test set. The notebook confirms that `scaler.mean_` equals the training mean and that the scaler saw 576 samples. As a result, the scaled test set has a mean of 0.004 and a standard deviation of 0.977 rather than exactly 0 and 1, as expected for unseen data.

## Clustering feature matrix

All clustering methods start from the same matrix, **`X_clust` (720 × 64)**. K-Means, SOM and hierarchical clustering use all 64 features; FCM uses the 2-D PCA projection of this matrix, because with the required m = 2 it collapses on 64 features (see C4). `X_clust` contains every cleaned sample and **no labels**; the labels are kept separately in `y_clust` for interpretation after clustering. With no train/test split in clustering, `X_clust` is standardised on all 720 samples. No subset was needed, because 720 samples are small enough for hierarchical clustering, SOM and FCM.

## Visualisation

A **PCA** projection of `X_clust` (`report/figures/A2_pca_scatter.png`) explains 27.1 % of the variance with two components. It shows digit 0 as a clearly separate group, while 1, 4 and 7 partly overlap. A non-linear **t-SNE** view (van der Maaten & Hinton, 2008; `report/figures/A2_tsne.png`) separates all four digits, and digit 1 splits into sub-groups that probably reflect different writing styles. The **mean images** (`report/figures/A2_mean_images.png`) show each digit's typical shape. Together these plots suggest about four natural groups, and that confusions are most likely between 1, 4 and 7.
