# LADDER

**LADDER** (Literature-Assisted Dual-annotation & Documentation & Evidence-based Reasoning) is a
gene-set annotation and validation pipeline for cancer genomics. Given a gene set, LADDER produces two
independent candidate process annotations (enrichment-driven and direct), each with an LLM-assigned
confidence score, then re-scores the better candidate against literature retrieved specifically for
that gene set, producing a final, literature-grounded annotation and confidence.

This repository contains the full analysis code behind LADDER: the core pipeline, benchmarking against
existing methods, the confidence study, ablations, error analysis, case studies and supplementary analyses.

**Manuscript:** *Grounding LLMs in Evidence: A Context-Specific Dual-Annotation and Validation Framework
for Gene Sets* (in preparation).

## Links

| Resource           | Website / Package                                              | GitHub Repository                                                        |
| ------------------ | -------------------------------------------------------------- | ------------------------------------------------------------------------ |
| **LADDER**         | [LADDER Website](https://ladder-gsea.streamlit.app/)            | [Website Repository](https://github.com/justinseby/LADDER-Streamlit-App) |
| **Python package** | [`ladder-gsea` on PyPI](https://pypi.org/project/ladder-gsea/) | [Package Repository](https://github.com/justinseby/ladder-gsea)          |

<table>
  <tr>
    <td align="center" width="50%">
      <strong>LADDER Website</strong><br><br>
      <object
  data="09_Figs/LADDER website.pdf"
  type="application/pdf"
  width="100%"
  height="400px">
  <a href="09_Figs/LADDER website.pdf">View PDF</a>
</object>
    </td>
    <td align="center" width="50%">
      <strong>ladder-gsea Python Package</strong><br><br>
      <img src="09_Figs/Python Package.png" width="100%" alt="ladder-gsea package" />
    </td>
  </tr>
</table>

---

## Repository structure

Each numbered folder is a self-contained analysis task. Tasks 2–6 build on the annotations produced in
Task 1. Main-paper analyses are in folders 01–07; supporting analyses are in 08.

| Task | Folder                                 | What it does |
| ---- | -------------------------------------- | ------------ |
| 1    | `01_ Ladder Annotation and Validation` | The core pipeline on AML gene sets: building the literature knowledge base, dual annotation (enrichment-driven + direct), and literature-grounded validation. The Breast Cancer and Lung Cancer runs are in `08_Supplementary_Codes/01_Annotation & Validation BC and LC`. |
| 2    | `02_LADDER Benchmarking SOTA`          | Benchmarks LADDER's AML annotations against two published methods (Hu et al. and GeneAgent), each run with and without disease context. Annotations are compared with MSigDB reference descriptions using biomedical embedding similarity (BioLORD, MedCPT) and ROUGE, with paired significance testing. |
| 3    | `03_Confidence Study`                  | Tests whether LADDER's confidence score is meaningful. Fits a Gaussian Mixture Model to confidence scores on curated AML, Breast Cancer and Lung Cancer MSigDB gene sets ("Original") to set Low/Medium/High thresholds, then checks them against Random (random genes) and Partial (50% shuffled) negative controls, with Fisher's exact tests. |
| 4    | `04_Ablation Analysis`                 | Ablations of the pipeline: the four pipeline stages, the prompt structure, masking of disease names in the similarity metric, and run-to-run stability. |
| 5    | `05_Error_Analysis`                    | Tests whether LADDER's confidence tracks how well-studied a gene set's genes are, using NCBI GeneRIF counts as a proxy for literature attention. |
| 6    | `06_Case Study`                        | Applies the full pipeline to two biological questions: TP53 mutation status across cancers (`TP53`) and drug response in ALL cell lines (`ALL Celline`). |
| 7    | `07_Sanity_test`                       | <!-- TODO: one line on what the sanity test checks --> |
| 8    | `08_Supplementary_Codes`               | Supporting analyses, listed below. |

**Supplementary analyses (`08_Supplementary_Codes`)**

| Folder                               | What it does |
| ------------------------------------ | ------------ |
| `01_Annotation & Validation BC and LC` | The core pipeline (Task 1) run on Breast Cancer and Lung Cancer gene sets. |
| `02_MismatchedContext`               | <!-- TODO: e.g. annotation when the disease context given to LADDER does not match the gene set --> |
| `03_DEGEmbedR`                       | <!-- TODO: one line --> |
| `04_cGSA`                            | Comparison of LADDER with cGSA. Includes a copy of the cGSA code (`cGSA-main`); see its own README for licence and citation. |

**Ablations (`04_Ablation Analysis`)**

| Folder                  | What it does |
| ----------------------- | ------------ |
| `01_FourStagesAblation` | Contribution of each of the four pipeline stages, including literature validation. |
| `02_PromptAblation`     | Effect of the scaffolded prompt structure. |
| `03_MaskedAnalysis`     | Checks for disease-name leakage in the similarity metric by masking disease names. |
| `05_StabilityAnalysis`  | Run-to-run stability of annotations and confidence scores. |

```
LADDER/
├── 01_ Ladder Annotation and Validation/   Core pipeline (AML)
├── 02_LADDER Benchmarking SOTA/            vs. Hu et al. and GeneAgent
├── 03_Confidence Study/                    Confidence thresholds and negative controls
├── 04_Ablation Analysis/                   Stages / Prompt / Masking / Stability
├── 05_Error_Analysis/                      GeneRIF literature-attention correlation
├── 06_Case Study/                          TP53 and ALL cell-line case studies
├── 07_Sanity_test/
└── 08_Supplementary_Codes/                 BC and LC runs, mismatched context, DEGEmbedR, cGSA
```

---

## Data not included

`05_Error_Analysis` uses the NCBI GeneRIF file `generifs_basic.gz`, which is too large for the
repository. Download it into `05_Error_Analysis/ncbi_generif_data/`:

```bash
curl -o "05_Error_Analysis/ncbi_generif_data/generifs_basic.gz" \
     https://ftp.ncbi.nlm.nih.gov/gene/GeneRIF/generifs_basic.gz
```

---

## How to reproduce

Every task is a set of Jupyter notebooks plus, for the figures, R code. The general setup is the same
across tasks.

### 1. Clone and set up Python

```bash
git clone https://github.com/justinseby/LADDER.git
cd LADDER
python3 -m venv venv
source venv/bin/activate
pip install pandas numpy scipy scikit-learn statsmodels torch transformers \
            gseapy rouge-score requests tqdm rapidfuzz openpyxl jupyter
```

Some tasks may need one or two extra packages; the notebooks import them at the top.

### 2. Set up R (for figures)

```r
install.packages(c("ggplot2", "dplyr", "tidyr", "patchwork", "ggdist", "scales"))
```

### 3. API keys

Keys are read from environment variables. Never write them into notebooks or scripts.

```bash
export DEEPSEEK_API_KEY="your_deepseek_key"      # LLM annotation + validation calls
export NCBI_EMAIL="your_email@example.com"       # PubMed / PMC literature retrieval
export NCBI_API_KEY="your_ncbi_key"              # optional, raises NCBI rate limits
```

---

## Citing this work

A manuscript describing LADDER is in preparation. Citation details will be added here once available.
