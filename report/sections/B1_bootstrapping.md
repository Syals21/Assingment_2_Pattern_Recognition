# B1. Bootstrapping

<!-- Issue #4. Owner: wan4qil (Member 1) -->

## Method

**Bootstrapping** (Efron & Tibshirani, 1993) creates a new training set by drawing *n* records from the original training set **with replacement**, where *n* is the size of the original set. Each drawn record is put back, so it can be selected again. We generated three bootstrap samples from the 576 training records with `numpy.random.default_rng(seed).choice(576, size=576, replace=True)`, using seeds 42, 43 and 44 so that the samples differ but can be reproduced. Only the training set is resampled; the test set is never used.

## Results

| Sample | Total draws | Unique records | Repeated records (>1×) | Duplicate draws | OOB records | OOB % |
|---|---|---|---|---|---|---|
| 1 | 576 | 362 | 157 | 214 | 214 | 37.15 |
| 2 | 576 | 357 | 151 | 219 | 219 | 38.02 |
| 3 | 576 | 368 | 151 | 208 | 208 | 36.11 |

Each sample makes 576 draws but contains only about **63 % unique records**. About 150 records are drawn more than once (*repeated records*), and their extra copies make up the *duplicate draws*. One record, training row 80, was drawn five times in Sample 1. The draw counts follow the expected Poisson(1) pattern: about 37 % of records are drawn once, 18 % twice and 8 % three or more times (`report/figures/B1_draw_frequency.png`). Bootstrapping therefore both **removes** and **reweights** records.

## Out-of-bag samples

The **out-of-bag (OOB)** records are those never drawn into a sample: 36.1–38.0 % here, with a mean of 37.1 %. This matches theory. The probability that a given record is missed in all *n* draws is (1 − 1/n)ⁿ, which equals 0.368 for n = 576 and tends to 1/e ≈ 0.368 for large *n*. Each sample therefore holds about 63.2 % of the records. Because a learner never sees its OOB records, they act as a **free validation set**: each tree trained on one of our samples was tested on its own OOB records and reached 92.8–95.3 % accuracy without touching the test set. Bagging uses the same idea in `oob_score`, which combines each record's predictions from the trees for which it was out of bag.

## Learner diversity

Resampling creates **diversity** because each learner sees a different version of the data, with some records repeated and others missing. Any two of our samples share only about 47 % of their unique records (Jaccard similarity). Decision trees are **unstable** learners: small changes in the training data change their splits. Our three trees, identical except for their training data, used the same root split but grew 18–20 leaves and **disagreed on 6.2 % of the test samples**, mostly digits 1, 4 and 7. Their errors usually fell on different samples, with two trees correct and one wrong. Averaging or voting over many such trees therefore cancels individual mistakes and reduces variance, which is the principle behind bagging in B2.
