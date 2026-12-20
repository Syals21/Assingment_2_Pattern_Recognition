# C4. Fuzzy C-Means

<!-- Issue #14. Owner: Alyetok (Member 4) -->

## Method

**Fuzzy C-Means (FCM)** (Bezdek, 1981) is a soft version of K-Means. Each image receives a membership between 0 and 1 in every cluster, and its memberships add to 1. The algorithm repeats two steps until the memberships stop changing: move each centre to the weighted mean of all images (weights u^m), then update each membership from the image's relative distances to the centres. We used scikit-fuzzy with K = CHOSEN_K = 4.

## Fuzzifier m = 2

The fuzzifier m controls softness: values near 1 give almost hard clusters, larger values give more sharing. On the full 64-feature matrix, m = 2 **collapsed**: all four centres moved to practically the same point and every membership became 0.25 (FPC = 0.25). In high dimensions an image's distances to different centres are relatively similar, so the memberships stay even and the centres are pulled together.

To keep m = 2 as the brief requires, the final model clusters the **2-D PCA projection** of `X_clust` (the projection used for the cluster plots). This gives FPC = 0.706, but keeps only 27.1 % of the variance. A smaller m = 1.2 on all 64 features also avoids the collapse (ARI 0.897 against 0.772), but does not meet the m = 2 requirement. Unlike the other methods, FCM therefore does not use all 64 features.

## Membership values and row sums

| Sample | Cluster 0 | Cluster 1 | Cluster 2 | Cluster 3 |
|---|---|---|---|---|
| 648 | 0.9996 | 0.0002 | 0.0001 | 0.0001 |
| 673 | 0.0016 | 0.9937 | 0.0007 | 0.0040 |
| 373 | 0.0004 | 0.0003 | 0.9986 | 0.0007 |
| 50 | 0.0006 | 0.0024 | 0.0009 | 0.9962 |
| 255 | 0.2919 | 0.1740 | 0.2643 | 0.2698 |
| 642 | 0.3055 | 0.2468 | 0.1493 | 0.2984 |

All 720 rows sum to 1 (within rounding).

## Ambiguous sample: hard vs fuzzy

**Sample 255** (a 4) has no dominant cluster. A hard assignment puts it in cluster 0, which is mostly 7s, although cluster 3, mostly 4s, is only 0.02 behind (`report/figures/C4_ambiguous.png`). Overall, 271 images have a highest membership above 0.9 and 47 are below 0.5 (`report/figures/C4_memberships.png`). With hard labels, 90.4 % of images fall in their own digit's cluster (silhouette 0.189, ARI 0.772). The match is 95.6 % for images with membership of at least 0.7 and 74.4 % below it, so fuzzy membership is a useful measure of confidence that hard clustering does not provide.
