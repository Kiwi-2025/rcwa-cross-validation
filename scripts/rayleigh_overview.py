"""Mean absolute differences at fixed truncation across each case's forward sweep."""
from collections import defaultdict
import csv
import numpy as np
from render_bars import plt, OUT, current, COLORS


def main():
    groups = defaultdict(list)
    for row in current():
        groups[row["case"]].append(row)
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor="white")
    fig.subplots_adjust(left=.06, right=.97, bottom=.16, top=.72, wspace=.14)
    fig.text(.04,.9,"Rayleigh sweep   /   CPU solver comparison",fontsize=21,weight="bold",color="#15243a")
    fig.text(.04,.835,"Mean absolute difference from Lumerical in percentage points    ·    352 forward points    ·    s + p",
             fontsize=13,color="#516178")
    summary = []
    for ax, family in zip(axes,"BC"):
        ax.set_facecolor("white")
        cases = [c for c in groups if c.startswith(family)]
        for i,solver in enumerate(("meent","grcwa","torcwa","spectra")):
            color = COLORS[solver]
            if solver not in groups[cases[0]][0]["values"]:
                for pos in np.arange(6)+(i-1.5)*.21:
                    ax.text(pos,.035,"N/A",transform=ax.get_xaxis_transform(),rotation=90,
                            fontsize=8,ha="center",color=color)
                continue
            means = []
            for cid in cases:
                errors = [abs(row["values"][solver][k][j]-row["values"]["lumerical"][k][j])*100
                          for row in groups[cid] for k in "RT" for j in [0,1]]
                means.append(np.mean(errors))
                summary.append([cid,solver,len(groups[cid]),np.mean(errors),max(errors)])
            bars = ax.bar(np.arange(6)+(i-1.5)*.21,means,.2,color=color,edgecolor="white",lw=.7,label=solver)
            ax.bar_label(bars,labels=[f"{m:.3g}" for m in means],padding=5,color="#15243a",fontsize=9,rotation=90)
        ax.set_title("1D gratings" if family=="B" else "2D structures",color="#15243a",loc="left",weight="bold",pad=12,fontsize=15)
        ax.set_xticks(range(6),cases)
        ax.spines[:].set_visible(False)
        ax.tick_params(colors="white",length=0,pad=7)
        ax.axhline(0,color="#15243a")
        ax.set_ylim(0,ax.get_ylim()[1]*1.24)
        ax.grid(axis="y",color="#e3e8ef")
        ax.set_axisbelow(True)
    axes[1].legend(loc="lower right",bbox_to_anchor=(1,1),ncol=2,frameon=False,labelcolor="#15243a",fontsize=12)
    fig.text(.04,.045,"N/A slots: torcwa and SPECTRA-RCWA pending.    Separate scales   /   Fixed orders, equal R and T weights, including out-of-band points.",
             fontsize=11,color="#516178")
    fig.savefig(OUT/"overview.png",dpi=150)
    with (OUT/"overview.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["case","solver","points","mean_abs_pp","max_abs_pp"])
        w.writerows(summary)


if __name__=="__main__":
    main()
