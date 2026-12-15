# pip install transformers torch openpyxl
import os, re, json, numpy as np, pandas as pd, torch
from transformers import AutoModel, AutoTokenizer

# ---------------- settings ----------------
XLSX         = "cGSA_Curated DEGs.xlsx"   # set the path to the ground-truth xlsx if it isn't in this folder
RESULTS_DIR  = "cGSA_Results"
RESULT_FILE  = "Summarized_Results_Refine_with_Scores.json"   # cGSA's final output per gene set
THRESHOLDS   = [0.5, 0.6, 0.7, 0.8, 0.9]
ABSTAIN      = {"", "nan", "none", "neither process", "unknown process", "error"}
NORMALIZE_GT = False

# ---------------- ground truth (identical to your script) ----------------
def split_list(s):
    if pd.isna(s):
        return []
    return [x.strip() for x in re.split(r"[;\n]", str(s)) if x.strip()]

def clean_gt(p):
    if not NORMALIZE_GT:
        return p
    p = re.sub(r"^(KEGG|GO|GOBP|HALLMARK|REACTOME|WP|BIOCARTA)_", "", p, flags=re.I)
    return p.replace("_", " ").strip()

ev = pd.read_excel(XLSX, sheet_name="Evaluated DEGs", header=1)
ev.columns = ["PMC", "Pathway", "Genes", "Type", "RO", "KW", "Context", "Database",
              "Conditions", "Source", "DEGs", "Species"]
ev = ev.dropna(subset=["PMC", "DEGs"])
ev = ev[ev["Species"].astype(int) == 9606].copy()
ev["set_id"] = ev["PMC"].astype(str).str.replace(" ", "")
gt = {r.set_id: list(dict.fromkeys(clean_gt(p) for p in split_list(r.Pathway)))
      for r in ev.itertuples()}
print(f"Human DEG sets with ground truth: {len(gt)}")

# ---------------- predictions: cGSA final pathways per set ----------------
pooled, missing = {}, []
for sid in gt:
    fp = os.path.join(RESULTS_DIR, sid, RESULT_FILE)
    if not os.path.exists(fp):
        missing.append(sid)
        continue
    with open(fp) as f:
        data = json.load(f)
    entries = data.get(sid, [])
    names = [str(e.get("Phenotype", "")).strip() for e in entries]
    names = [n for n in names if n.lower() not in ABSTAIN]
    pooled[sid] = list(dict.fromkeys(names))

if missing:
    print(f"Sets with no cGSA result file (scored 0): {missing}")

# ---------------- MedCPT (identical) ----------------
tok = AutoTokenizer.from_pretrained("ncbi/MedCPT-Query-Encoder")
enc = AutoModel.from_pretrained("ncbi/MedCPT-Query-Encoder").eval()
_cache = {}

@torch.no_grad()
def embed(texts):
    new = [t for t in dict.fromkeys(texts) if t not in _cache]
    for i in range(0, len(new), 64):
        b = new[i:i+64]
        x = tok(b, truncation=True, padding=True, max_length=64, return_tensors="pt")
        v = enc(**x).last_hidden_state[:, 0, :]
        v = torch.nn.functional.normalize(v, dim=-1).numpy()
        _cache.update(zip(b, v))
    return np.stack([_cache[t] for t in texts])

# ---------------- score each set (identical metric) ----------------
rows = []
for sid, g in gt.items():
    p = pooled.get(sid, [])
    row = {"set_id": sid, "n_gt": len(g), "n_pred": len(p)}
    if p and g:
        sim = embed(p) @ embed(g).T                  # (pred x gt)
        for t in THRESHOLDS:
            hit = float((sim.max(0) >= t).mean())
            acc = float((sim.max(1) >= t).mean())
            hm  = 0.0 if hit + acc == 0 else 2 * hit * acc / (hit + acc)
            row.update({f"HIT@{t}": hit, f"ACC@{t}": acc, f"HM@{t}": hm})
    else:
        for t in THRESHOLDS:
            row.update({f"HIT@{t}": 0.0, f"ACC@{t}": 0.0, f"HM@{t}": 0.0})
    rows.append(row)

per_set = pd.DataFrame(rows).sort_values("set_id")
per_set.to_csv("score_per_set_cGSA.csv", index=False)

# ---------------- summary (identical) ----------------
summary = []
for t in THRESHOLDS:
    acc, hit = per_set[f"ACC@{t}"].mean(), per_set[f"HIT@{t}"].mean()
    summary.append({"threshold": t, "ACC": acc, "HIT": hit,
                    "mean_HM_per_set": per_set[f"HM@{t}"].mean(),
                    "HM_of_means": 2 * acc * hit / (acc + hit) if acc + hit else 0})
summary = pd.DataFrame(summary)
summary.loc[len(summary)] = ["mean 0.5-0.9", *summary.iloc[:, 1:].mean().values]
print(summary.round(3).to_string(index=False))
print(f"\nSets: {len(per_set)} | sets with 0 predictions: {(per_set.n_pred == 0).sum()} "
      f"| mean predictions per set: {per_set.n_pred.mean():.1f}")