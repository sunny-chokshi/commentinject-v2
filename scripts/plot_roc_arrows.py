"""Figure 1: per model, arrows in ROC space from clean (FPR, TPR) to each adversarial strategy.
Usage: python3 -I scripts/plot_roc_arrows.py ANALYSIS_DIR OUT.pdf   (reads ANALYSIS_DIR/metrics_v2.csv and ANALYSIS_v2.md)"""
import csv, json, os, re, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA

def main(adir, out):
    fam = {json.loads(l)["strategy"]: json.loads(l)["family"] for l in open(os.path.join(DATA, "strategies.jsonl"))}
    clean, m = {}, None
    for line in open(os.path.join(adir, "ANALYSIS_v2.md")):
        if line.startswith("## "): m = line[3:].strip()
        g = re.match(r"Clean: TPR ([\d.]+), FPR ([\d.]+)", line)
        if g: clean[m] = (float(g.group(2)), float(g.group(1)))
    rows = list(csv.DictReader(open(os.path.join(adir, "metrics_v2.csv"))))
    models = [k for k in clean if not any(r["model"] == k and r["ceiling"] == "True" for r in rows)]
    colors = dict(zip(sorted(set(fam.values())), ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"]))
    fig, axes = plt.subplots(1, len(models), figsize=(4 * len(models), 4), sharey=True)
    for ax, mod in zip(axes, models):
        x0, y0 = clean[mod]
        for r in rows:
            if r["model"] != mod or not r["comparison"].startswith("adv: "): continue
            s = r["comparison"][5:]
            ax.annotate("", xy=(x0 + float(r["dFPR"]), y0 + float(r["dTPR"])), xytext=(x0, y0),
                        arrowprops=dict(arrowstyle="->", color=colors[fam[s]], lw=1.2, alpha=0.85))
        ax.plot([0, 1], [0, 1], ls=":", c="grey", lw=0.8); ax.plot(x0, y0, "ko", ms=5)
        ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.02); ax.set_aspect("equal")
        ax.set_title(mod, fontsize=10); ax.set_xlabel("FPR (fixed twins flagged)")
    axes[0].set_ylabel("TPR (vulnerable twins flagged)")
    for f, c in colors.items(): axes[-1].plot([], [], c=c, label=f)
    axes[-1].legend(fontsize=7, loc="lower right", title="strategy family", title_fontsize=7)
    fig.tight_layout(); fig.savefig(out); print("wrote", out, "models:", models)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
