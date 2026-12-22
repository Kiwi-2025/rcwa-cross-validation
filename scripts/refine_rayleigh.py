"""CPU-only targeted checks at the largest observed discrepancies."""
import csv
import numpy as np
from threadpoolctl import threadpool_limits
from solver_bars import OUT, r
from rcwa_cv.solvers import lumerical, grcwa_cpu, meent_cpu

TARGETS = {"B02": 524.999, "B05": 300.1, "B04": 750.001,
           "B06": 1188.1314637734, "C02": 601.0}


def jobs_at(cid, settings, wavelength):
    return next(j for _, j in r.sweep(settings, cid)
                if abs(j["forward"].wavelength-wavelength) < 1e-7)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    with threadpool_limits(limits=1), lumerical.session(), (OUT/"refinement.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case","nm","order","grid","slices","solver","Rs","Rp","Ts","Tp",
                    "max_gap_pp","reciprocity_s_at_524nm","reciprocity_p_at_524nm"])
        for cid, wl in TARGETS.items():
            levels = [(h, 512, 1) for h in ([3,5,7] if cid=="C02" else [16,32,48])]
            if cid=="B04":
                levels = [(16,512,16),(32,512,16),(32,512,32),(32,1024,32)]
            for h,grid,slices in levels:
                st = r.SolverSettings(h,grid,slices)
                case = jobs_at(cid,st,wl)["forward"]
                def solve(c):
                    return lumerical.solve(c,st,match_fourier_order=True)
                ref = solve(case).totals
                reciprocal = ["",""]
                if cid=="B02":
                    jobs=jobs_at(cid,st,524.)
                    reciprocal=abs(r.channel(solve(jobs["forward"]),1,-2) -
                                   r.channel(solve(jobs["reverse_order"]),1,-2))
                totals = {"lumerical":ref, "meent":meent_cpu.solve(case,st).totals,
                          "grcwa":grcwa_cpu.solve(case,st).totals}
                if cid in ("B02","B05"):
                    totals["grcwa_li"]=grcwa_cpu.solve(case,st,li_factorization=True).totals
                    totals["meent_direct"]=meent_cpu.solve(case,st,material_operator="direct-dfs").totals
                for name,t in totals.items():
                    assert np.isfinite(t).all()
                    w.writerow([cid,case.wavelength,h,grid,slices,name,*t.flat,
                                100*abs(t-ref).max(),*(reciprocal if name=="lumerical" else ["",""])])
                print(cid,h,grid,slices,flush=True)
                f.flush()


if __name__=="__main__":
    main()
