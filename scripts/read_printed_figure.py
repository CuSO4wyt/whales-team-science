"""Digitize printed colored curves in Fig. 2. This supplies comparison values, not new estimates."""
import argparse, csv
from pathlib import Path
import numpy as np
import pypdfium2 as pdf

# PDF points in page 3 of the published print PDF, with y measured from page top.
# x1 and x10 are the first and last labeled team positions; y0/y1 span the y-axis.
PANELS = {
    "2a": ("articles",145.84,212.38,134.35,67.82,20,100,20,32),
    "2b": ("patents",267.43,333.96,134.74,68.21,64,80,4,20),
    "2c": ("software",386.92,453.46,134.35,67.82,20,80,1,9),
    "2d": ("articles",145.90,212.43,228.90,162.25,0,2,0,2),
    "2e": ("patents",267.60,334.13,229.03,162.33,0,2,0,2),
    "2f": ("software",386.80,453.34,228.63,162.10,0,3,0,3),
    "4a": ("articles",152.02,224.01,142.80,70.80,7.5,9.5,40,80),
    "4b": ("patents",268.37,340.36,143.00,70.58,9,11,20,44),
    "4c": ("software",382.63,454.62,143.25,70.83,.2,1,4,12),
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output",type=Path,default=Path("data/published-curves.csv"))
    args=parser.parse_args()
    doc=pdf.PdfDocument(args.pdf)
    scale=8
    rows=[]
    for panel,(domain,x1,x10,y0,y1,dl,dh,cl,ch) in PANELS.items():
        im=np.asarray(doc[int(panel[0])//2+1].render(scale=scale).to_pil().convert("RGB"))
        # Remove the small legend swatches inside the three lower plots.
        # Otherwise a vertical scan at size 2 intersects a key and the actual curve.
        if panel in {"2d","2e","2f"}:
            im=im.copy()
            for left,right,levels in [(148.5,153.6,(166.08,173.00)),
                                      (270.75,275.9,(166.55,173.47)),
                                      (390.75,395.9,(168.05,174.97))]:
                for center in levels:
                    im[round((center-.55)*scale):round((center+.55)*scale)+1,
                       round(left*scale):round(right*scale)+1] = 255
        for size in range(2 if panel=="4c" else 1,11):
            x=x1+(x10-x1)*(size-1)/9
            # The black vertical borders cover the lines at the outermost pixel.
            x+=.40 if size==1 else (-.40 if size==10 else 0.)
            y_start=int((y1+0.6)*scale)
            y_stop=int((y0-0.4)*scale)
            r,g,b=im[y_start:y_stop,round(x*scale),:].astype(float).T
            for metric,mask,low,high in [
                ("disruption", (g-r>40)&(g-b>20),dl,dh),
                ("impact", (r-g>55)&(b-g>12),cl,ch),
            ]:
                hits=np.flatnonzero(mask)
                if not len(hits):
                    # At an exact crossing the top curve can cover the lower one.
                    adjacent=[]
                    for shift in (-.7,.7,-1.2,1.2,-1.8,1.8):
                        rr,gg,bb=im[y_start:y_stop,round((x+shift)*scale),:].astype(float).T
                        found=np.flatnonzero(((gg-rr>40)&(gg-bb>20)) if metric=="disruption" else ((rr-gg>55)&(bb-gg>12)))
                        if len(found):adjacent.append(np.median(found))
                    if not adjacent:raise ValueError(f"Missing stroke: {panel} size {size} {metric}")
                    hits=adjacent
                y=(np.median(hits)+y_start+.5)/scale
                value=low+(y0-y)/(y0-y1)*(high-low)
                label=metric if panel.startswith("2") else {"disruption":"reference_age","impact":"reference_popularity"}[metric]
                rows.append((panel,domain,size,label,round(value,2)))
    with args.output.open("w",newline="") as f:
        w=csv.writer(f);w.writerow(("panel","domain","team_size","metric","approximate"));w.writerows(rows)
    print(f"{len(rows)} approximate curve positions from published Figs. 2 and 4")
if __name__=="__main__":main()
