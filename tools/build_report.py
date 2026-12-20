"""Build report/final_report.pdf from report/sections/*.md and report/figures/*.png (issue #12).

Usage (from the repo root):
    python tools/build_report.py

Needs mistune and pypdf (pip install mistune pypdf) and Microsoft Edge or Google Chrome.
- A paragraph that mentions `report/figures/<name>.png` gets "Figure N" in the text and the figure below it.
- Tables are numbered in order; captions are in FIGURES and TABLES below.
- Members and references come from tools/build_final.py, so the report and final.ipynb stay the same.
"""
import csv
import html as html_lib
import json
import re
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

import mistune
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_final import MEMBERS, REFERENCES

ROOT = Path(__file__).resolve().parent.parent
SEC, FIG, OUT = ROOT / "report/sections", ROOT / "report/figures", ROOT / "report/final_report.pdf"
LOGO = ROOT / "report/assets/uum_logo.png"
REPO = "https://github.com/Syals21/Assingment_2_Pattern_Recognition"
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]

PARTS = [
    ("Part A: Case Study & Data Preparation", ["A1_case_study", "A2_preprocessing"]),
    ("Part B: Ensemble Techniques", ["B1_bootstrapping", "B2_bagging", "B3_hybrid"]),
    ("Part C: Clustering Techniques", ["C1_kmeans", "C2_som", "C3_hierarchical", "C4_fcm", "C_comparison"]),
]

FIGURES = {
    "A1_class_distribution": "Number of images per digit.",
    "A1_examples": "Three example images of each digit.",
    "A2_feature_vector": "One image and its 64-value feature vector.",
    "A2_pixel_std": "Standard deviation of each pixel over the 720 images.",
    "A2_scaling_before_after": "Feature values before and after standardisation.",
    "A2_pca_scatter": "PCA projection of the prepared data, coloured by true digit.",
    "A2_tsne": "t-SNE view of the prepared data, coloured by true digit.",
    "A2_mean_images": "Mean image of each digit.",
    "B1_draw_frequency": "How often each training record was drawn in the three bootstrap samples.",
    "B2_confusion_matrices": "Test-set confusion matrices of the single Decision Tree and the selected bagging model.",
    "B2_stability_boxplot": "Test accuracy over 10 random seeds.",
    "B3_architecture": None,  # taken from B3_architecture_caption.md
    "B3_model_comparison": "Test-set scores of the individual models and the voting ensembles.",
    "B3_confusion_ensemble": "Test-set confusion matrix of the soft voting ensemble.",
    "C1_init_comparison": "WCSS and silhouette over 10 seeds for random and K-Means++ initialisation.",
    "C1_elbow": "Elbow curve (mean WCSS ± std over 10 seeds).",
    "C1_silhouette": "Mean silhouette score ± std over 10 seeds.",
    "C1_clusters_pca": "K-Means++ clusters (K = 4) on the first two principal components.",
    "C1_centroids": "The four K-Means++ centroids drawn as 8 × 8 images.",
    "C2_bmu_example": "Best Matching Unit and one weight update for sample 0.",
    "C2_umatrix": "U-matrix of the 5 × 5 SOM.",
    "C2_hitmap": "Hit map: number of images per node.",
    "C2_label_overlay": "Digits mapped to each node (labels added after training).",
    "C2_node_clusters": "SOM nodes grouped into four clusters.",
    "C3_dendrogram_single": "Dendrogram for single linkage: single images join one large cluster last.",
    "C3_dendrogram_ward": "Dendrogram for Ward linkage with the cut at K = 4.",
    "C3_outliers": "The four images that single, complete and average linkage isolate.",
    "C3_ward_means": "Mean image of each Ward cluster.",
    "C3_clusters_pca": "Clusters at K = 4 for the four linkage methods (stars: clusters with fewer than 5 images).",
    "C4_ambiguous": "The most ambiguous image (sample 255) and its memberships.",
    "C4_memberships": "FCM clusters on the PCA plane and the distribution of the highest membership.",
    "C4b_metrics": "WCSS, silhouette and ARI of the four clustering methods.",
    "C4b_cluster_sizes": "Cluster sizes of the four clustering methods.",
}
TABLES = {
    "B1_bootstrapping": ["Composition of the three bootstrap samples."],
    "B2_bagging": ["Test-set results of the single tree and bagging.",
                   "Effect of changing the training data (20 resampled training sets).",
                   "Median training and prediction time on one CPU core (20 runs)."],
    "B3_hybrid": ["Test-set results of the individual models and the voting ensembles."],
    "C1_kmeans": ["Random and K-Means++ initialisation, mean over 10 seeds (silhouette: mean ± std)."],
    "C3_hierarchical": ["Comparison of the four linkage methods at K = 4."],
    "C4_fcm": ["Fuzzy memberships and hard assignments of six samples: four typical and two ambiguous."],
    "C_comparison": ["The four clustering methods at K = 4.", "Strengths, limitations and suitability of the four methods."],
}

ROLES = {
    "wan4qil": "Dataset choice and shared code (#1), A1 (#2), A2 (#3), B1 (#4), merging the final notebook (#5)",
    "izzuanghazali05-svg": "B2 (#6), B3 voting system (#7), B3 architecture diagram (#8), final check (#9)",
    "Syals21": "C1 and choice of K (#10), C3 (#11), report assembly and conclusion (#12)",
    "Alyetok": "C2 (#13), C4 Fuzzy C-Means (#14), C4 comparison of the four methods (#15)",
}

SOFTWARE = """All experiments were run in Python with NumPy (Harris et al., 2020), pandas (McKinney, 2010), scikit-learn (Pedregosa et al., 2011), SciPy (Virtanen et al., 2020), MiniSom (Vettigli, 2018), scikit-fuzzy (scikit-fuzzy developers, n.d.) and Matplotlib (Hunter, 2007). Every random step uses the fixed seed 42 unless the text states a range of seeds. All numbers and figures in this report come from the submitted notebook `final.ipynb`, which runs on its own from top to bottom.

Project repository: <{repo}>"""

# Key code for the appendix: (heading, file, first line contains, stop before the line that contains, or None for the whole cell)
CODE = [
    ("A2. Loading, cleaning, split and scaling", "common.py", "_digits = load_digits()", "# PCA used only for 2-D plots"),
    ("B2 and B3. Evaluation metrics", "common.py", "def evaluate(", "def pca_2d("),
    ("B1. Bootstrap samples", "B1_bootstrapping", "n = len(X_train)", "print(f\"Training set size"),
    ("B1. Unique, repeated and OOB records", "B1_bootstrapping", "rows = []\nfor i, idx in enumerate(boot_idx, start=1):", "boot_table = "),
    ("B2. Baseline tree and bagging", "B2_bagging", "models = {", "# With few trees"),
    ("B2. Model selection by cross-validation on the training set", "B2_bagging", "cv = StratifiedKFold(", None),
    ("B3. Base classifiers and choice of k", "B3_hybrid", "cv = StratifiedKFold(", None),
    ("B3. Hard, soft and weighted voting", "B3_hybrid", "estimators = [", None),
    ("C1. Random and K-Means++ initialisation", "C1_kmeans", "rows = []\nfor init in INITS:", "print(f\"{len(runs)} runs\")"),
    ("C1. Final K-Means++ model", "C1_kmeans", "kmeans = KMeans(n_clusters=CHOSEN_K", "fit_time ="),
    ("C2. Training the SOM and finding the BMUs", "C2_som", "ROWS, COLS = 5, 5", "print(f\"Weights"),
    ("C3. Building the trees", "C3_hierarchical", "Z, fit_time = {}, {}", "pd.DataFrame(["),
    ("C3. Cutting the trees", "C3_hierarchical", "labels = {m: fcluster(", "sizes ="),
    ("C4. Fuzzy C-Means with m = 2", "C4_fcm", "M, ERROR, MAXITER", "# Step 2"),
    ("C4. Final model and hard labels", "C4_fcm", "Z = pca_2d(X_clust)\nt0", "print(f\"Final model"),
    ("C4. Row-sum check", "C4_fcm", "row_sums = U.sum(axis=1)", None),
]

CSS = """
pre { font: 7.6pt/1.38 Consolas, monospace; background: #f6f8fa; border: 1px solid #d5dbe2; padding: 6px 8px; margin: 3px 0 10px; white-space: pre-wrap; overflow-wrap: anywhere; }
.codehead { font: 600 9pt 'Segoe UI', sans-serif; margin: 9px 0 2px; break-after: avoid; }
@page { size: A4; margin: 22mm 22mm 20mm 22mm; @bottom-center { content: counter(page); font: 9pt 'Segoe UI', sans-serif; color: #555; } }
@page cover { @bottom-center { content: none; } }
* { box-sizing: border-box; }
body { font: 10.5pt/1.5 Cambria, Georgia, serif; color: #1a1a1a; margin: 0; }
h1, h2, h3, th, .cover, figcaption, .tcap { font-family: 'Segoe UI', Arial, sans-serif; }
h1 { font-size: 19pt; color: #12355b; border-bottom: 2px solid #12355b; padding-bottom: 4px; margin: 0 0 14px; break-before: page; }
h2 { font-size: 14pt; color: #12355b; margin: 22px 0 8px; }
h3 { font-size: 11.5pt; color: #24527a; margin: 15px 0 4px; }
h1.flow { break-before: auto; margin-top: 30px; }
h1, h2, h3 { break-after: avoid; }
sub, sup { line-height: 0; }
p { margin: 0 0 8px; text-align: justify; orphans: 3; widows: 3; }
code { font: 9pt Consolas, monospace; background: #f2f4f7; padding: 0 2px; }
a { color: inherit; text-decoration: none; overflow-wrap: anywhere; }
table { border-collapse: collapse; width: 100%; margin: 0 0 14px; font-size: 9pt; line-height: 1.35; }
th { background: #12355b; color: #fff; text-align: left; font-weight: 600; font-size: 8.5pt; }
th, td { padding: 4px 6px; border: 1px solid #c9d1da; vertical-align: top; }
tbody tr:nth-child(even) { background: #f6f8fa; }
tr { break-inside: avoid; } .twrap { break-inside: avoid; }
.tcap { font-size: 9pt; font-weight: 600; margin: 8px 0 4px; text-align: left; break-after: avoid; }
.figs { display: flex; gap: 14px; justify-content: center; align-items: flex-end; margin: 10px 0 14px; break-inside: avoid; }
figure { margin: 0; text-align: center; flex: 0 1 auto; }
figure img { display: block; margin: 0 auto; max-width: 100%; }
figcaption { font-size: 8.5pt; line-height: 1.35; color: #333; margin-top: 5px; }
.cover { page: cover; height: 250mm; padding-top: 12mm; text-align: center; font: 700 12pt/1.9 Calibri, Carlito, Arial, sans-serif; color: #000; }
.cover img { width: 74mm; display: block; margin: 0 auto 13mm; }
.cover hr { width: 125mm; border: 0; border-top: 1.2px dashed #000; margin: 0 auto; }
.cover div { padding: 12mm 0; }
.cover table { width: 152mm; margin: 14mm auto 0; font: inherit; line-height: 1.4; }
.cover th, .cover td { text-align: center; border: 1px solid #000; padding: 8px 10px; background: #fff; }
.cover th { background: #ffc000; color: #000; font: inherit; }
.toc a { display: flex; align-items: baseline; gap: 6px; } .toc .dots { flex: 1; border-bottom: 1px dotted #999; }
.toc .l1 { font-weight: 700; margin-top: 9px; } .toc .l2 { margin-left: 16px; } .toc div { font-size: 11pt; line-height: 1.75; }
.refs p, .refs li { text-align: left; } .refs ul { list-style: none; padding: 0; } .refs li { padding-left: 22px; text-indent: -22px; margin-bottom: 6px; }
"""

render = mistune.create_markdown(escape=False, plugins=["table"])
fig_no, tab_no, toc = {}, 0, []


def math(s):
    """Write sub/superscripts as HTML, so they do not depend on special font glyphs."""
    s = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", s)
    s = s.replace("r_b", "r<sub>b</sub>").replace("u^m", "u<sup>m</sup>").replace("ⁿ", "<sup>n</sup>")
    return s.replace("ₖ", "<sub>k</sub>").replace("ⱼ", "<sub>j</sub>")


def png_size(path):
    b = path.read_bytes()[16:24]
    return int.from_bytes(b[:4], "big"), int.from_bytes(b[4:], "big")


def figure_html(names):
    """Place figures below the paragraph that mentions them; narrow ones share a row."""
    rows, row = [], []
    for name in names:
        w, h = png_size(FIG / f"{name}.png")
        wide = w / h > 1.65
        if row and (wide or len(row) == 2):
            rows.append(row); row = []
        row.append((name, w, h))
        if wide:
            rows.append(row); row = []
    if row:
        rows.append(row)
    html = ""
    for row in rows:
        cells = ""
        for name, w, h in row:
            max_h = 118 if name == "C3_clusters_pca" else 58 if name in ("A1_examples", "A1_class_distribution") else 68
            width = min(166 if len(row) == 1 else 79, w / 150 * 25.4, max_h * w / h)
            box = 166 if len(row) == 1 else 80
            cells += (f'<figure style="width:{box}mm"><img src="{(FIG / (name + ".png")).as_uri()}" style="width:{width:.1f}mm">'
                      f"<figcaption><b>Figure {fig_no[name]}.</b> {math(FIGURES[name])}</figcaption></figure>")
        html += f'<div class="figs">{cells}</div>'
    return html


def snippet(file, start, stop):
    """Copy code straight from the project, so the appendix always matches the submitted notebook."""
    if file.endswith(".py"):
        text = (ROOT / file).read_text(encoding="utf-8")
    else:
        cells = json.loads((ROOT / "notebooks" / f"{file}.ipynb").read_text(encoding="utf-8"))["cells"]
        hits = ["".join(c["source"]) for c in cells if c["cell_type"] == "code" and start in "".join(c["source"])]
        if len(hits) != 1:
            raise SystemExit(f"{file}: {len(hits)} cells contain {start!r}")
        text = hits[0]
    if start not in text or (stop and stop not in text.split(start, 1)[1]):
        raise SystemExit(f"{file}: code markers not found: {start!r} / {stop!r}")
    begin = text.rindex("\n", 0, text.index(start)) + 1 if "\n" in text[:text.index(start)] else 0
    text = text[begin:]
    if stop:
        text = text[:text.rindex("\n", 0, text.index(stop, len(start))) + 1]
    text = re.sub(r"\n# -{20,}", "", text)
    return textwrap.dedent(text).strip()


def cost_table():
    """Timing table for B2, read from the file that final.ipynb writes."""
    rows = list(csv.DictReader(open(ROOT / "results/B2_cost.csv", encoding="utf-8")))
    return "\n".join(["| Model | Fit time (ms) | Predict time (ms) | Fit time vs single tree |", "|---|---|---|---|"]
                     + [f"| {r['Model']} | {r['Fit time (ms)']} | {r['Predict time (ms)']} | {r['Fit time vs single tree']}× |" for r in rows])


def heading(level, text, hid):
    toc.append((level, text, hid))
    return f'<h{level} id="{hid}">{text}</h{level}>'


def section(name):
    global tab_no
    text = (SEC / f"{name}.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    if "TODO" in text:
        raise SystemExit(f"{name}.md still contains a TODO")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    if "[[B2_COST_TABLE]]" in text:
        text = text.replace("[[B2_COST_TABLE]]", cost_table())
    text = re.split(r"^## References\s*$", text, flags=re.M)[0]      # one reference list at the end
    title = re.search(r"^# (.+)$", text, flags=re.M).group(1)
    text = re.sub(r"^# .+$", "", text, count=1, flags=re.M)
    html = heading(2, title.replace("C4. Comparison", "C4 (continued). Comparison"), name)
    captions = iter(TABLES.get(name, []))
    for block in re.split(r"\n\s*\n", text.strip()):
        block = block.strip()
        if not block or re.fullmatch(r"\*Table:.*\*", block):          # replaced by the numbered caption
            continue
        new = []

        def cite(m):
            f = m.group(1)
            if f not in fig_no:
                fig_no[f] = len(fig_no) + 1
                new.append(f)
            return f"Figure {fig_no[f]}"
        block = re.sub(r"`report/figures/(\w+)\.png`", cite, block)
        if block.startswith("## "):
            html += f"<h3>{block[3:].strip()}</h3>"
        elif block.startswith("|"):
            tab_no += 1
            html += f'<div class="twrap"><div class="tcap">Table {tab_no}. {next(captions)}</div>{render(math(block))}</div>'
        else:
            html += render(math(block))
        html += figure_html(new)
    if next(captions, None):
        raise SystemExit(f"{name}: more table captions than tables")
    return html


def build_body():
    global tab_no
    cap = (SEC / "B3_architecture_caption.md").read_text(encoding="utf-8")
    FIGURES["B3_architecture"] = re.search(r"Figure: (.+)", cap).group(1).strip()
    html = ""
    for i, (title, names) in enumerate(PARTS):
        html += heading(1, title, f"part{i}") + "".join(section(n) for n in names)
    concl = (SEC / "Conclusion.md").read_text(encoding="utf-8")
    concl = re.sub(r"^# .+$", "", re.sub(r"<!--.*?-->", "", concl, flags=re.S), flags=re.M)
    html += heading(1, "Conclusion", "conclusion").replace("<h1", '<h1 class="flow"') + render(math(concl))
    html += heading(1, "References", "references") + f'<div class="refs">{render(REFERENCES.split(chr(10), 1)[1])}</div>'
    tab_no += 1
    rows = "".join(f"<tr><td>{n}</td><td>{mat}</td><td>{g}</td><td>{ROLES[g]}</td></tr>" for _, n, mat, g, _ in MEMBERS)
    html += heading(1, "Member Contributions", "members") + (
        "<p>The work was planned and tracked as 15 GitHub issues. The table lists the parts each member was "
        "responsible for.</p>"
        f'<div class="tcap">Table {tab_no}. Contribution of each member.</div><table><thead><tr><th>Name</th><th>Matric no.</th>'
        f"<th>GitHub</th><th>Responsibilities (GitHub issue)</th></tr></thead><tbody>{rows}</tbody></table>")
    html += heading(1, "Appendices", "appendices").replace("<h1", '<h1 class="flow"')
    html += heading(2, "Appendix A. Software and reproducibility", "appendix_a") + render(SOFTWARE.format(repo=REPO))
    html += heading(2, "Appendix B. Key code", "appendix_b") + (
        "<p>This appendix shows the main code for each part, copied from the submitted notebook. Plotting code and repeated "
        "steps are left out; the full code and its outputs are in <code>final.ipynb</code>. <code>X_clust</code> is the "
        "scaled 720 × 64 clustering matrix, <code>CHOSEN_K</code> is 4 and <code>RANDOM_STATE</code> is 42.</p>")
    for title, file, start, stop in CODE:
        html += f'<div class="codehead">{title}</div><pre>{html_lib.escape(snippet(file, start, stop))}</pre>'
    unused = set(FIGURES) - set(fig_no)
    if unused:
        raise SystemExit(f"Figures with a caption but no mention in the text: {unused}")
    return html


def page(body, numbers):
    rows = "".join(f"<tr><td>{n}</td><td>{mat}</td></tr>" for _, n, mat, _, _ in MEMBERS)
    cover = (f'<section class="cover"><img src="{LOGO.as_uri()}" alt="Universiti Utara Malaysia"><hr>'
             "<div>SCHOOL OF COMPUTING<br>COLLEGE OF ARTS AND SCIENCES<br>SESSION 2026/2027 (A261)<br>STTHK3013<br>"
             "PATTERN RECOGNITION &amp; ANALYSIS</div><hr>"
             "<div>GROUP ASSIGNMENT 2: HANDWRITTEN DIGIT RECOGNITION<br>WITH ENSEMBLE LEARNING AND CLUSTERING<br><br>"
             "DR. MOHAMAD RAZIFF RAMLI<br>SUBMISSION DATE: 20 DEC 2026</div><hr>"
             f"<table><thead><tr><th>NAME</th><th>MATRICS NUMBER</th></tr></thead><tbody>{rows}</tbody></table></section>")
    lines = "".join(f'<div class="l{lv}"><a href="#{hid}"><span>{t}</span><span class="dots"></span><span>{numbers.get(hid, "00")}</span></a></div>'
                    for lv, t, hid in toc)
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>STTHK 3013 Group Assignment 2 Report</title>'
            f"<style>{CSS}</style></head><body>{cover}<h1>Table of Contents</h1><div class=\"toc\">{lines}</div>{body}</body></html>")


def print_pdf(html, tmp):
    src, out = tmp / "report.html", tmp / "report.pdf"
    src.write_text(html, encoding="utf-8")
    out.unlink(missing_ok=True)
    exe = next(b for b in BROWSERS if Path(b).exists())
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                    f"--user-data-dir={tmp / 'profile'}", f"--print-to-pdf={out}", src.as_uri()],
                   check=True, capture_output=True, timeout=120)
    for _ in range(60):                                                  # the browser can return before the file is complete
        if out.exists() and out.read_bytes()[-1024:].rstrip().endswith(b"%%EOF"):
            return out
        time.sleep(0.5)
    raise SystemExit("The browser did not write the PDF")


def main():
    body = build_body()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        tmp = Path(t)
        reader = PdfReader(print_pdf(page(body, {}), tmp))               # pass 1: find the page of each heading
        dests = reader.named_destinations
        numbers = {hid: reader.get_destination_page_number(dests["/" + hid] if "/" + hid in dests else dests[hid]) + 1
                   for _, _, hid in toc}
        out = print_pdf(page(body, numbers), tmp)                        # pass 2: real page numbers
        OUT.write_bytes(out.read_bytes())
    print(f"wrote {OUT.relative_to(ROOT)}: {len(PdfReader(OUT).pages)} pages, {len(fig_no)} figures, {tab_no} tables")
    print(numbers)


if __name__ == "__main__":
    main()
