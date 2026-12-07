"""Compare record-level estimates to the article figures in the publisher's source workbook."""
import argparse,csv
from pathlib import Path
import numpy as np

def endpoint_report(summary,printed):
    with summary.open() as f:data=list(csv.DictReader(f))
    with printed.open() as f:figure=list(csv.DictReader(f))
    for panel,name,metric in [
        ("2a","percentile_of_mean_D","disruption"),("2a","median_citations","impact"),
        ("2a","mean_citations","impact"),("2d","top_D_ratio","disruption"),
        ("2d","top_citation_ratio","impact")]:
        group=sorted([r for r in data if r["estimate_name"]==name and r["stratum"]=="all"],key=lambda r:int(r["team_size"]))
        center=sorted([r for r in figure if r["panel"]==panel and r["metric"]==metric],key=lambda r:int(r["team_size"]))
        estimate=np.array([float(r["estimate"]) for r in group])
        reference=np.array([float(r["published"] if "published" in r else r["approximate"]) for r in center])
        print(f"{name}: team 1 {estimate[0]:.3f} (n={int(group[0]['n']):,}), team 10 {estimate[-1]:.3f} (n={int(group[-1]['n']):,}); mean absolute distance to published curve {np.abs(estimate-reference).mean():.3f}")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("summary",nargs="?",type=Path,default=Path("data/population-summary.csv"))
    p.add_argument("--printed",type=Path,default=Path("data/publisher-values.csv"))
    args=p.parse_args();endpoint_report(args.summary,args.printed)
