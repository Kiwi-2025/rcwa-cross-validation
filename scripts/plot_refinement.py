"""Show how p-polarized reflectance depends on truncation and material operator."""
import csv
from render_bars import plt, OUT, COLORS
from matplotlib.patches import Patch


def main():
    with (OUT/"refinement.csv").open() as f:
        rows=list(csv.DictReader(f))
    fig, axes=plt.subplots(1,2,figsize=(14,5.6))
    fig.subplots_adjust(left=.06,right=.98,bottom=.2,top=.72,wspace=.16)
    fig.text(.04,.91,"Rayleigh follow-up   /   p-polarized reflectance",weight="bold",fontsize=19)
    modes = [("meent","meent",""),("meent_direct","meent","//"),("grcwa","grcwa",""),
             ("grcwa_li","grcwa","//"),("lumerical","lumerical","")]
    handles=[Patch(facecolor=COLORS[key],edgecolor="white",hatch=hatch)
             for _,key,hatch in modes]
    fig.legend(handles,["meent","meent direct DFS","grcwa","grcwa Li","Lumerical"],
               ncol=5,loc="upper left",bbox_to_anchor=(.035,.886),frameon=False)
    for ax,cid in zip(axes,["B02","B05"]):
        sub=[r for r in rows if r["case"]==cid]
        for i,h in enumerate([16,32,48]):
            for j,(name,key,hatch) in enumerate(modes):
                x=i+(j-2)*.165
                v=100*float(next(r["Rp"] for r in sub if r["solver"]==name and int(r["order"])==h))
                ax.bar(x,v,width=.16,color=COLORS[key],edgecolor="white",hatch=hatch)
                ax.text(x,v+(.18 if cid=="B02" else 1.2),f"{v:.2f}",fontsize=8,ha="center",rotation=90)
        ax.set_title(f"{cid}   /   {sub[0]['nm']} nm",loc="left",weight="bold")
        ax.set_xticks(range(3),["Order 16","Order 32","Order 48"])
        ax.set_ylim(0,13 if cid=="B02" else 115)
        ax.set_ylabel("Reflectance (%)")
        ax.grid(axis="y",color="#e3e8ef")
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
    fig.text(.04,.05,"CPU modes only   /   Independent scales. Both wavelengths lie outside the original scan bands. Grid fixed at 512.",color="#516178")
    fig.savefig(OUT/"refinement.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    main()
