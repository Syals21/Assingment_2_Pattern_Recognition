# C3. Hierarchical & Agglomerative Clustering

<!-- Issue #11. Owner: Syals21 (Member 3) -->

## Method

**Agglomerative clustering** starts with every image as its own cluster and repeatedly merges the two closest clusters until one remains. The merges form a tree, the **dendrogram**, in which the height of each link is the distance at which two clusters joined. Cutting the tree at a chosen height gives a flat clustering. We used Euclidean distance on the same matrix as the other methods, `X_clust` (720 images, 64 standardised pixels, **no labels**), and compared four linkages.

## Effect of linkage

The linkage defines the distance between two clusters: the closest pair of points (**single**), the farthest pair (**complete**), the mean of all pairs (**average**) or the increase in within-cluster variance (**Ward**; Ward, 1963).

| Linkage | Cluster sizes (K = 4) | Silhouette | Cophenetic corr. | WCSS | ARI vs digits |
|---|---|---|---|---|---|
| Single | 717, 1, 1, 1 | 0.542 | 0.859 | 39,068 | 0.000 |
| Complete | 716, 2, 1, 1 | 0.644 | 0.796 | 38,603 | 0.000 |
| Average | 717, 1, 1, 1 | 0.663 | 0.915 | 38,644 | 0.000 |
| **Ward** | **328, 189, 176, 27** | **0.190** | **0.377** | **30,021** | **0.674** |

Single, complete and average linkage put over 99 % of the images in one cluster. In theory, single linkage tends to **chain** clusters through close pairs (`report/figures/C3_dendrogram_single.png`), while complete linkage gives compact clusters but is sensitive to outliers. Here outliers dominate all three. Four images have ink in pixels that are blank in almost every other image, and standardisation turns those pixels into values of about 19–27 standard deviations (`report/figures/C3_outliers.png`). These images lie so far from the rest that they are merged last. Ward instead merges the clusters that add the least variance, which favours larger, compact groups.

The high silhouettes of the first three linkages are therefore misleading: they reward isolating a few extreme images. We rejected any result with a cluster smaller than 1 % of the data, and only **Ward** remained.

## Choosing the cut

We cut each tree into **K = 4** clusters, as chosen in C1, so that all clustering methods are compared at the same K. For Ward this is a height of about 72.9 (`report/figures/C3_dendrogram_ward.png`). The largest vertical gap does not agree: it suggests K = 2 for Ward (gap 13.5, against 6.7 at K = 4). We kept K = 4 because of the C1 analysis and the four digits in the case study.

At this cut, Ward isolates the digits 0 (176 of 178 images) and 7 (178 of 179), but one large cluster mixes 155 ones with 172 fours. The smallest cluster contains 27 ones written with a wide base (`report/figures/C3_ward_means.png`). One step lower, at K = 5, the mixed cluster splits into ones and fours and the ARI rises from 0.674 to 0.891.

## Limitation

Merges are **greedy and cannot be undone**. Once two clusters are joined, no later step can separate them or move an image to a better cluster, so early merges and outliers shape every level above. Our results show this: the unusual ones formed their own branch, which used up one of the four clusters and left the other ones joined to the fours. K-Means, in contrast, reassigns every image at each iteration. The method also stores all pairwise distances, so memory grows with n²; this was no problem for 720 images but would be for a large dataset.

## Comparison with K-Means

At K = 4, K-Means++ (C1) fits this dataset better: WCSS 29,576 against 30,021, silhouette 0.202 against 0.190, and ARI 0.949 against 0.674. It places 98.1 % of the images with their own digit, against 76.8 % for Ward. Hierarchical clustering still adds insight that K-Means does not: it needs no K in advance, gives the same result on every run, and its tree shows how the groups relate, with ones and fours joining before either joins the sevens or zeros (`report/figures/C3_clusters_pca.png` shows the groups in 2-D).
