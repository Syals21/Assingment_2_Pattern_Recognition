# C2. Self-Organising Map

<!-- Issue #13. Owner: Alyetok (Member 4) -->

## SOM overview

A **Self-Organising Map (SOM)** (Kohonen, 1990) is a grid of nodes, each holding a weight vector with the same 64 features as an image. It learns without labels and places similar weight vectors close together on the grid, giving a two-dimensional view of the data. We trained a 5×5 map on `X_clust` (720 images) using MiniSom (Vettigli, 2018): weights initialised from the first two principal components, 10,000 single-sample updates, learning rate 0.5 and neighbourhood width σ = 1.5.

The map has a **quantisation error** (mean distance from an image to its closest node) of 4.564 and a **topographic error** (share of images whose two closest nodes are not adjacent) of 0.047. A 10×10 map fitted more closely (3.517) but had a higher topographic error (0.096) and 9 empty nodes, so we kept 5×5.

## Best Matching Unit (BMU)

For each input x, the **BMU** is the node with the smallest Euclidean distance to it: b = argminⱼ ‖x − wⱼ‖. For example, sample 0 has BMU (1, 3) at distance 2.931 (`report/figures/C2_bmu_example.png`).

## Neighbourhood weight update

The BMU and its neighbours move towards the input: wⱼ(t+1) = wⱼ(t) + α(t) · h(j, b, t) · (x − wⱼ(t)), where h = exp(−‖rⱼ − r_b‖² / (2σ(t)²)) and rⱼ is the node's grid position. In one worked step, the BMU's distance to the input fell from 2.931 to 1.466, a direct neighbour's from 4.441 to 2.663, and the farthest node's only from 12.324 to 12.211. Both α and σ shrink during training, so the map is first ordered broadly and then fine-tuned.

## U-matrix interpretation

The **U-matrix** (`report/figures/C2_umatrix.png`) shows each node's mean distance to its neighbours. Low values indicate similar patterns; high values indicate boundaries or unusual nodes. High values occur at (0, 2) and the centre (2, 2), where digit regions meet, and at corner (4, 0), which holds a differently shaped style of 1. The boundaries are not complete, so some groups touch.

## Hit map interpretation

The **hit map** (`report/figures/C2_hitmap.png`) counts images per node. All nodes are used. Nodes (0, 4) and (3, 3) hold 56 and 50 images (common styles), while (2, 2), (3, 0) and (1, 2) hold only 2 to 4 (uncommon or in-between shapes). Adding labels afterwards (`report/figures/C2_label_overlay.png`) shows 7 at the top left, 0 at the top right, 1 at the bottom left and 4 at the bottom right, with a node purity of 98.3 %.

## Clusters from the SOM

We grouped the 25 node weights into K = 4 clusters with K-Means and gave each image its BMU's cluster (`report/figures/C2_node_clusters.png`). This gives silhouette 0.196, WCSS 29,825.6 and ARI 0.942, close to K-Means++ on the images (0.202, 29,576.2, 0.949). However, the SOM result is sensitive to the random seed: over 10 seeds, ARI ranged from 0.542 to 0.963 (mean 0.783). The reported run uses the project's shared seed (42) and is near the good end of that range.
