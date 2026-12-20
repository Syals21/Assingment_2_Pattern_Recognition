"""Build final.ipynb from the section notebooks (issue #5).

Usage (from the repo root):
    python tools/build_final.py
    jupyter nbconvert --to notebook --execute --inplace final.ipynb

What it does:
- Title cell, then a Setup cell that contains common.py inline, so the submitted
  notebook runs on its own without the repo.
- Copies the cells of every section notebook in the order of the brief, without
  each notebook's own title and setup cells, and turns "## ..." headings into "### ...".
- A notebook that still contains a TODO cell is NOT copied; a "pending" note is
  inserted instead. Re-run this script after each issue is merged.
- References, member contributions, and a runtime cell at the end.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NB_DIR = ROOT / "notebooks"
OUT = ROOT / "final.ipynb"

# (section heading from the brief, notebook file, issue numbers, owner, cell filter)
PARTS = [
    ("# Part A – Case Study & Data Preparation (20 marks)", None),
    ("## A1. Case Study & Dataset Description (10 marks)", ("A_data_preparation", "#2", "wan4qil", "A1")),
    ("## A2. Feature Representation & Preprocessing (10 marks)", ("A_data_preparation", "#3", "wan4qil", "A2")),
    ("# Part B – Ensemble Techniques (40 marks)", None),
    ("## B1. Bootstrapping (10 marks)", ("B1_bootstrapping", "#4", "wan4qil", None)),
    ("## B2. Bagging (15 marks)", ("B2_bagging", "#6", "izzuanghazali05-svg", None)),
    ("## B3. Hybrid Systems (15 marks)", ("B3_hybrid", "#7, #8", "izzuanghazali05-svg", None)),
    ("# Part C – Clustering Techniques (40 marks)", None),
    ("## C1. K-Means & K-Means++ (10 marks)", ("C1_kmeans", "#10", "Syals21", None)),
    ("## C2. Self-Organizing Map (10 marks)", ("C2_som", "#13", "Alyetok", None)),
    ("## C3. Hierarchical & Agglomerative Clustering (10 marks)", ("C3_hierarchical", "#11", "Syals21", None)),
    ("## C4. Fuzzy C-Means (10 marks)", ("C4_fcm", "#14", "Alyetok", None)),
    ("### C4 (continued). Comparison of all four clustering methods", ("C_comparison", "#15", "Alyetok", None)),
]

MEMBERS = [
    ("Member 1", "WAN AQIL AMSYAR BIN MOHD ZAILANI", "306489", "wan4qil",
     "Dataset choice and shared code (#1), A1 (#2), A2 (#3), B1 (#4), merging the final notebook (#5)"),
    ("Member 2", "IZZUAN ISKANDAR BIN MD GHAZALI", "306660", "izzuanghazali05-svg",
     "B2 (#6), B3 voting system (#7), B3 architecture diagram (#8), final check (#9)"),
    ("Member 3", "MUHAMMAD SYABIL BIN SAHUL HAMID", "308234", "Syals21",
     "C1 and choice of K (#10), C3 (#11), report assembly and conclusion (#12)"),
    ("Member 4", "ALI BIN NOOR AZIZI", "306552", "Alyetok",
     "C2 (#13), C4 Fuzzy C-Means (#14), C4 comparison of the four methods (#15)"),
]

REFERENCES = """## References

**Dataset**
- Alpaydin, E., & Kaynak, C. (1998). *Optical recognition of handwritten digits* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C50P49

**Methods**
- Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. In *Proceedings of the Eighteenth Annual ACM-SIAM Symposium on Discrete Algorithms* (pp. 1027–1035).
- Bezdek, J. C. (1981). *Pattern recognition with fuzzy objective function algorithms*. Plenum Press.
- Breiman, L. (1996). Bagging predictors. *Machine Learning, 24*(2), 123–140.
- Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall.
- Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*, 193–218.
- Kohonen, T. (1990). The self-organizing map. *Proceedings of the IEEE, 78*(9), 1464–1480.
- Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65.
- van der Maaten, L., & Hinton, G. (2008). Visualizing data using t-SNE. *Journal of Machine Learning Research, 9*, 2579–2605.
- Ward, J. H. (1963). Hierarchical grouping to optimize an objective function. *Journal of the American Statistical Association, 58*(301), 236–244.

**Software**
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95.
- McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 56–61).
- Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272.
- Vettigli, G. (2018). *MiniSom: Minimalistic and NumPy-based implementation of the self organizing map* [Computer software]. https://github.com/JustGlowing/minisom
- scikit-fuzzy developers. (n.d.). *scikit-fuzzy: Fuzzy logic toolkit for SciPy* [Computer software]. https://github.com/scikit-fuzzy/scikit-fuzzy"""

_id = 0


def new_id():
    global _id
    _id += 1
    return f"final-{_id:03d}"


def md(text):
    return {"cell_type": "markdown", "id": new_id(), "metadata": {}, "source": text}


def code(text):
    return {"cell_type": "code", "id": new_id(), "metadata": {}, "execution_count": None, "outputs": [], "source": text}


def src(cell):
    s = cell["source"]
    return "".join(s) if isinstance(s, list) else s


def load(name):
    return json.load(open(NB_DIR / f"{name}.ipynb", encoding="utf-8"))["cells"]


def is_done(cells):
    return not any("TODO" in src(c) for c in cells)


def setup_index(cells):
    return next(i for i, c in enumerate(cells) if c["cell_type"] == "code" and "from common import" in src(c))


def section_cells(cells, part):
    """Cells after the notebook's title/setup; for the A notebook keep only A1 or A2."""
    i = setup_index(cells)
    body = cells[i + 1:]
    # keep the setup cell's own code (constants etc.); only imports/path lines move to the shared setup
    rest = "\n".join(l for l in src(cells[i]).splitlines()
                     if not l.strip().startswith(("import ", "from ", "sys.path", "%"))).strip()
    if rest and part != "A2":
        body = [{"cell_type": "code", "source": rest}] + body
    if part is None:
        return body
    split = next(i for i, c in enumerate(body) if c["cell_type"] == "markdown" and src(c).startswith("## A2"))
    return body[:split] if part == "A1" else body[split:]


def adapt(cell, label):
    s = src(cell)
    if cell["cell_type"] == "markdown":
        s = re.sub(r"^## Summary[ \t]*$", f"### {label} summary", s, flags=re.M)
        s = re.sub(r"^(#{1,2}) ", lambda m: "#" * (len(m.group(1)) + 1) + " ", s, flags=re.M)
        return md(s)
    s = s.replace('"../', '"').replace("'../", "'")    # notebooks/ paths -> repo root paths
    return code(s)


def collect_imports(names):
    seen, lines = set(), []
    for name in names:
        for line in src(load(name)[setup_index(load(name))]).splitlines():
            line = line.strip()
            if (line.startswith("import ") or line.startswith("from ")) and "common" not in line \
                    and line not in ("import sys, os", "import sys", "import os") and line not in seen:
                seen.add(line)
                lines.append(line)
    return lines


def inline_common():
    text = (ROOT / "common.py").read_text(encoding="utf-8")
    text = text.split('if __name__ == "__main__":')[0].rstrip() + "\n"
    text = text.replace("ROOT = Path(__file__).resolve().parent",
                        "ROOT = Path.cwd()  # final.ipynb sits at the repo root; figures go to ./report/figures")
    return "# ---- Contents of common.py (pasted inline so this notebook runs on its own) ----\n" + text


def main():
    cells = [md(
        "# STTHK 3013 Pattern Recognition & Analysis: Group Assignment 2 (A261)\n\n"
        "**Ensemble learning (Topic 7) and clustering (Topic 8) on handwritten digits**  \n"
        "**Instructor:** Mohamad Raziff Ramli, PhD  \n"
        "**Submission:** 20 December 2026\n\n"
        "| Member | Name | Matric No. | GitHub |\n|---|---|---|---|\n"
        + "".join(f"| {m} | {n} | {mat} | {g} |\n" for m, n, mat, g, _ in MEMBERS)
        + "\n**Dataset:** UCI Optical Recognition of Handwritten Digits (Alpaydin & Kaynak, 1998), "
        "loaded with `sklearn.datasets.load_digits`; digits **0, 1, 4 and 7** (720 samples, 64 pixel features). "
        "Source: https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits"
    )]

    done = [nb for _, spec in PARTS if spec for nb in [spec[0]] if is_done(load(nb))]
    imports = collect_imports(dict.fromkeys(done))
    cells.append(md("## Setup\n\nImports and the shared setup from `common.py` (dataset, split, scaling, helpers), "
                    "pasted inline so this notebook runs on its own. Every section below uses these names."))
    cells.append(code("import time\n_NOTEBOOK_START = time.time()\n\n" + "\n".join(imports) + "\n%matplotlib inline"))
    cells.append(code(inline_common()))
    cells.append(code(
        'print(f"Classes {CLASSES}: X_train {X_train.shape}, X_test {X_test.shape}, X_clust {X_clust.shape}, CHOSEN_K = {CHOSEN_K}")'))

    status = []
    for heading, spec in PARTS:
        cells.append(md(heading))
        if spec is None:
            continue
        name, issues, owner, part = spec
        nb = load(name)
        label = "Part A" if part == "A2" else re.sub(r"\s*\(\d+ marks\)$", "", heading.lstrip("# "))
        if is_done(nb):
            cells += [adapt(c, label) for c in section_cells(nb, part)]
            status.append((label, issues, owner, "merged"))
        else:
            cells.append(md(f"> ⏳ **Pending:** this section comes from `notebooks/{name}.ipynb` "
                            f"(issue {issues}, owner {owner}). It will be merged here when that issue is closed."))
            status.append((label, issues, owner, "pending"))

    cells.append(md(REFERENCES))
    cells.append(md(
        "## Member contributions\n\n| Member | Name | Matric No. | GitHub | Responsibilities (GitHub issues) |\n|---|---|---|---|---|\n"
        + "".join(f"| {m} | {n} | {mat} | {g} | {r} |\n" for m, n, mat, g, r in MEMBERS)
    ))
    cells.append(code('print(f"Total runtime of this notebook: {time.time() - _NOTEBOOK_START:.1f} s")'))

    nb = {
        "cells": cells,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5,
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
        f.write("\n")
    for label, issues, owner, st in status:
        print(f"{st:8} {label:55} {issues:8} {owner}")
    print(f"wrote {OUT.name} ({len(cells)} cells)")


if __name__ == "__main__":
    main()
