# C4. Comparison of Clustering Approaches

<!-- Issue #15. Owner: Alyetok (Member 4) -->

## Quantitative comparison

All four methods were run at K = 4 on the 720 digit images. WCSS and silhouette were measured on the same 64-feature matrix `X_clust` for every method; the adjusted Rand index (ARI; Hubert & Arabie, 1985) compares the clusters with the true digits after clustering and was not used to cluster (`report/figures/C4b_metrics.png`).

| Method | Clustered on | WCSS | Silhouette | ARI | Cluster sizes |
|---|---|---|---|---|---|
| K-Means++ | 64 pixels | **29,576** | **0.202** | **0.949** | 187, 172, 177, 184 |
| SOM + K-Means | 64 pixels | 29,826 | 0.196 | 0.942 | 167, 188, 183, 182 |
| Hierarchical (Ward) | 64 pixels | 30,021 | 0.190 | 0.674 | 176, 189, 27, 328 |
| Fuzzy C-Means (m = 2) | 2 PCA components | 30,249 | 0.189 | 0.772 | 191, 175, 175, 179 |

K-Means++ ranks first on all three measures and the SOM is a close second. The silhouette scores differ by only 0.014 and are all low, so the ARI is the clearest difference. WCSS also favours K-Means, which minimises it directly. Ward's clusters are uneven (328 and 27 images, against about 180 for each digit), as shown in `report/figures/C4b_cluster_sizes.png`.

**Stability.** The K-Means++ result is the best of 10 starts; one start gives a mean ARI of only 0.72. The SOM result is one run, and over 10 seeds its ARI ranged from 0.54 to 0.96 (mean 0.78). Ward is deterministic, and FCM gave the same result for every seed.

**FCM is not strictly like-for-like.** With m = 2 on all 64 features, FCM collapses to a membership of 0.25 everywhere, so it was run on the 2-D PCA projection (27.1 % of the variance). This explains most of its lower scores: on all 64 pixels with m = 1.2, which is not the required setting, FCM reaches WCSS 29,646, silhouette 0.201 and ARI 0.897.

## Strengths, limitations and suitability

| Method | Strengths | Limitations | Suitability here |
|---|---|---|---|
| K-Means++ | Best on every measure; fast; simple; centroids look like 0, 1, 4 and 7 | K fixed in advance; hard labels only; needs restarts; assumes compact groups | High |
| SOM | Nearly as accurate; U-matrix and hit map show how patterns relate | Many settings; depends on the seed; needs a second step to form clusters | Medium to high |
| Hierarchical (Ward) | No K needed in advance; deterministic; the dendrogram shows structure | Only Ward works (others give one huge cluster); merges cannot be undone; lowest ARI | Low to medium |
| Fuzzy C-Means | Membership for every cluster flags uncertain images | Collapses at m = 2 on 64 features; sensitive to m; used a different input | Medium |

**K-Means++** suits this data because the digits form four compact groups of almost equal size and K is known. Its weaknesses, the fixed K and spherical groups, do not hurt here. The **SOM** gives a similar partition and a useful picture, but its result changes with the seed and it needs more tuning. **Hierarchical clustering** works only with Ward linkage, because a few extreme images make single, complete and average linkage put over 99 % of the images in one cluster. Ward's greedy merges join most ones with the fours at K = 4 (ARI 0.674), although K = 5 separates them (ARI 0.891). **FCM** is the only method that reports uncertainty: 47 images have no membership of 0.5 or more, and images with a highest membership of at least 0.7 match their digit 95.6 % of the time, against 74.4 % below 0.7.

## Most suitable method

**K-Means++ with restarts** is the most suitable single method for this case study: it ranks first on WCSS, silhouette and ARI, places 98.1 % of the images with their own digit, and is the simplest to run and explain. The other three are better used as complements: the SOM to see how handwriting styles relate, hierarchical clustering to inspect the tree, and FCM to flag ambiguous images such as sample 255. This conclusion rests on one dataset of 720 images and one K; with non-spherical groups, an unknown K or a need for soft memberships, the ranking could differ.
