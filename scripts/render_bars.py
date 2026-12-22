"""Render matched R/T panels for representative points, with a common zero baseline."""
import matplotlib
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from solver_bars import COLORS, NAMES, OUT, archive, current


def render(row, pol, path):
    old = "cutoff_nm" not in row
    fig = plt.figure(figsize=(12.8, 5.75), facecolor="white")
    fig.add_artist(FancyBboxPatch((.005,.01), .99,.98, boxstyle="round,pad=0,rounding_size=.026",
                                  ec="#d5dce6", fc="none", transform=fig.transFigure))
    def label(x, y, txt, size, color="#15243a", **kw):
        fig.text(x,y,txt,fontsize=size,color=color,**kw)

    label(.035,.898, row["case"]+"   /   "+row["title"], 19, weight="bold")
    label(.965,.905, "PUBLISHED BENCHMARK" if old else "RAYLEIGH   /   CPU",
          11, "#2867D8", ha="right", weight="bold")
    label(.035,.83, row["label"]+"    ·    "+pol+" polarization", 13, "#516178")
    solvers=list(NAMES)
    for x,k,title in [(.063,"R","Reflectance"),(.563,"T","Transmittance")]:
        ax=fig.add_axes([x,.183,.400,.46], facecolor="none")
        values=[100*row["values"][s][k]["sp".index(pol)] for s in solvers if s in row["values"]]
        label(x,.708,title+"  /  "+k,16,weight="bold")
        label(x+.400,.71,f"Range  {max(values)-min(values):.5f} pp",12,ha="right")
        ax.set(ylim=(0,109),xlim=(-.55,len(solvers)-.45),yticks=[0,50,100])
        ax.set_yticklabels(["0","50","100%"],color="#516178",fontsize=9)
        ax.tick_params(length=0,pad=6)
        ax.spines[:].set_visible(False)
        ax.axhline(0,color="#ddd",lw=1.3)
        for y in (50,100):
            ax.axhline(y,color="#e3e8ef",lw=.7,zorder=0)
        for i,s in enumerate(solvers):
            if s not in row["values"]:
                ax.text(i,5,"Not run",ha="center",color="#65748a",fontsize=9)
                continue
            v=100*row["values"][s][k]["sp".index(pol)]
            ax.bar(i,v,color=COLORS[s],width=.82,
                   edgecolor="none")
            ax.text(i,v+2.1,f"{v:.4f}%",ha="center",color="#15243a",fontsize=10)
        ax.set_xticks(range(len(solvers)),[NAMES[s].replace("SPECTRA-RCWA","SPECTRA\nRCWA")
                                         for s in solvers],color="#15243a",fontsize=10)
    label(.035,.048,"Range in percentage points   ·   Available results only",10,"#516178")
    label(.965,.048,"Archived CPU + GPU results" if old else
          ("Fixed truncation   ·   "+("In original band" if row["in_band"] else "Outside original band")),
          10,"#516178",ha="right")
    fig.savefig(path,dpi=120,format="png")
    plt.close(fig)


def main():
    with ZipFile(OUT/"all_points.zip", "w", compression=ZIP_DEFLATED) as bundle:
        for source, rows in (("published",archive()),("rayleigh",current())):
            counts = {}
            for row in rows:
                cid = row["case"]
                idx = counts.get(cid,0)
                counts[cid] = idx+1
                for pol in "sp":
                    name = f"{source}/{cid}/{cid}_{idx:02}_{pol}.png"
                    from io import BytesIO
                    image = BytesIO()
                    render(row,pol,image)
                    bundle.writestr(name,image.getvalue())
                    if idx == (0 if source=="published" else 3):
                        path=OUT/source/f"{cid}_{pol}.png"
                        path.parent.mkdir(exist_ok=True,parents=True)
                        path.write_bytes(image.getvalue())


if __name__ == "__main__":
    main()
