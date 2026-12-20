# C1. K-Means & K-Means++

<!-- Issue #10. Owner: Syals21 (Member 3) -->

## Method

**K-Means** partitions the data into K clusters by repeating two steps until the assignments stop changing: (1) assign each sample to its nearest centroid (Euclidean distance), and (2) move each centroid to the mean of the samples assigned to it. This minimises the **within-cluster sum of squares (WCSS)**, Σₖ Σ_{x∈Cₖ} ‖x − μₖ‖², but only reaches a *local* minimum, so the result depends on the starting centroids.

We compared two ways of choosing them. **Random initialisation** picks K samples uniformly at random. **K-Means++** (Arthur & Vassilvitskii, 2007) picks the first centroid at random and each next one with probability proportional to D(x)², the squared distance to the nearest centroid already chosen, so the starting centroids are spread out. Both were run on the clustering matrix `X_clust` (720 images of the digits 0, 1, 4 and 7, 64 standardised pixel features, **no labels**) for K = 2, 3, 4 and 5 and seeds 0–9, giving 80 runs. We used `n_init=1`, so each run reflects a single initialisation. The quality of each run was measured by WCSS and the **silhouette score** (Rousseeuw, 1987), s = (b − a) / max(a, b), where *a* is a sample's mean distance to its own cluster and *b* its mean distance to the nearest other cluster (range −1 to 1, higher is better).

## Random vs K-Means++ initialisation

| K | Mean WCSS (random) | Mean WCSS (K-Means++) | WCSS std (random) | WCSS std (K-Means++) | Silhouette (random) | Silhouette (K-Means++) |
|---|---|---|---|---|---|---|
| 2 | 37,350 | 37,143 | 853 | 748 | 0.169 ± 0.074 | 0.155 ± 0.055 |
| 3 | 33,371 | 32,930 | 724 | 333 | 0.165 ± 0.013 | 0.173 ± 0.002 |
| 4 | 30,573 | 29,969 | 1,349 | 420 | 0.182 ± 0.032 | 0.194 ± 0.009 |
| 5 | 28,381 | 27,577 | 1,228 | 440 | 0.192 ± 0.036 | 0.212 ± 0.009 |

*Table: mean (± std) over 10 seeds; full table in `results/C1_kmeans_table.csv`.*

At every K, K-Means++ reached a **lower mean WCSS** with a **smaller spread** across seeds, much smaller from K = 3 upwards (at K = 4, a standard deviation of 420 against 1,349). Its worst run at K = 4 (WCSS 30,679) was far better than the worst random run (33,253), and its silhouette was 4–6 times more stable from K = 3 upwards (`report/figures/C1_init_comparison.png`). For K = 2–4, 6 of 10 K-Means++ runs ended within 1 % of the best WCSS found, against 4–5 for random starts. Random starts sometimes place two centroids inside the same digit group and leave another group without one; K-Means++'s D² seeding makes that unlikely. Both methods converged in about 9–16 iterations, so the smarter seeding costs almost nothing here. We therefore used K-Means++ with 10 restarts (`n_init=10`) for the final model.

## Choice of K

WCSS always decreases as K grows, so it cannot choose K by itself. The **elbow curve** (`report/figures/C1_elbow.png`) has no single sharp corner, but the gains shrink: WCSS falls by 11.3 % from K = 2 to 3, 9.0 % from 3 to 4 and only 8.0 % from 4 to 5, so the curve flattens after **K = 4**. The **silhouette** (`report/figures/C1_silhouette.png`) rises modestly with K (0.16 → 0.21), which is typical for 64-dimensional pixel data. Its clearest step is from K = 3 to K = 4, where K-Means++ is also very stable. K = 5 scores slightly higher (0.219 vs 0.202 for the final models), but the fifth cluster only **splits the digit 1** into two writing styles: an upright vertical stroke (125 images) and a right-shifted "1" with a flag stroke at the top (57 images). Finally, the case study uses **four** digit classes. Combining the elbow, the silhouette and this domain knowledge, we chose **K = 4**, and set it as `CHOSEN_K` in `common.py` for C2, C3 and C4.

## Interpretation

The final K-Means++ model (K = 4, WCSS 29,576, silhouette 0.202) gives four clusters of 172–187 images that occupy distinct regions of the PCA projection (`report/figures/C1_clusters_pca.png`). Its centroids, drawn as 8×8 images, look like blurred versions of **0, 1, 4 and 7** (`report/figures/C1_centroids.png`), although no label was used. Comparing the clusters with the true digits *after* clustering, **706 of 720 images (98.1 %)** fall in the cluster of their own digit, and the adjusted Rand index is **0.949**. Most of the 14 mistakes are 4s grouped with 7s (8 images) or with 1s (3 images), since these digits share long strokes on the right side; the closed loop of the 0 makes it almost perfectly separable. K-Means therefore recovers the digit structure very well on this dataset, with K-Means++ seeding making the result reliable across runs.
