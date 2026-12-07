"""Create a paginated vector report and four standalone figures from the tabular results."""
import argparse, csv, json, math
from pathlib import Path
import numpy as np
import pypdfium2
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

INK="#162B34"; MUTED="#4E626B"; GREEN="#096F64"; RUST="#A24E32"; LIGHT="#D9E2E2"; GREY="#72828B"; BLUE="#3C6491"
W,H=A4
COL=HexColor

def txt(c,x,y,s,size=10,font="Helvetica",color=INK):
    c.setFillColor(COL(color)); c.setFont(font,size); c.drawString(x,y,str(s))
def para(c,x,top,s,width=W-92,size=10.6,leading=15):
    p=Paragraph(s,ParagraphStyle("copy",fontName="Helvetica",fontSize=size,leading=leading,textColor=COL(INK)))
    _,h=p.wrap(width,1000);p.drawOn(c,x,top-h);return top-h
def line(c,x1,y1,x2,y2,col=LIGHT,weight=.7):
    c.setStrokeColor(COL(col));c.setLineWidth(weight);c.line(x1,y1,x2,y2)
def legend(c,x,y,items):
    for name,color,dash in items:
        c.setDash([3,2] if dash else []);line(c,x,y+3,x+18,y+3,color,1.5);c.setDash()
        txt(c,x+23,y,name,8.5,color=MUTED);x+=c.stringWidth(name,"Helvetica",8.5)+39
def chart(c,x,y,w,h,title,series,ticks,baseline=None,show_xlabel=True,group="Authors per article"):
    """Each series carries y values and optional 95% lower/upper bounds; x encodes team size."""
    txt(c,x,y+h+15,title,11.4,"Helvetica-Bold")
    l=x+32;r=x+w-6;b=y+25;t=y+h
    x_at=lambda i:l+(r-l)*i/9
    y_at=lambda v:b+(t-b)*(v-ticks[0])/(ticks[-1]-ticks[0])
    for tick in ticks:
        yy=y_at(tick);line(c,l,yy,r,yy,GREY if tick==baseline else LIGHT,.95 if tick==baseline else .55)
        c.setFillColor(COL(MUTED));c.setFont("Helvetica",8.5);c.drawRightString(l-6,yy-3,f"{tick:g}")
    for i in range(10):
        xx=x_at(i)
        if i in (0,1,3,5,7,9):
            c.setFillColor(COL(MUTED));c.setFont("Helvetica",8);c.drawCentredString(xx,b-12,str(i+1))
    if show_xlabel:
        c.setFillColor(COL(MUTED));c.setFont("Helvetica",8.5);c.drawCentredString((l+r)/2,b-25,group)
    for values,color,dash,lo,hi in series:
        if lo is not None:
            c.setStrokeColor(COL(color));c.setLineWidth(.8)
            for i,(a,z) in enumerate(zip(lo,hi)):
                xx=x_at(i); c.line(xx,y_at(a),xx,y_at(z))
        c.setDash([3,2] if dash else [])
        for i in range(9):line(c,x_at(i),y_at(values[i]),x_at(i+1),y_at(values[i+1]),color,1.25 if dash else 1.8)
        c.setDash()
        if not dash:
            c.setFillColor(COL(color))
            for i,v in enumerate(values):c.circle(x_at(i),y_at(v),2.45,fill=1,stroke=0)
def ticks_for(*arrays,step):
    values=np.concatenate([np.asarray(a) for a in arrays])
    lo=math.floor(values.min()/step)*step
    hi=math.ceil(values.max()/step)*step
    return np.arange(lo, max(hi,lo+step)+.001,step)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("outputs"))
    p.add_argument("--data",type=Path,default=Path("data"))
    a=p.parse_args();out=a.out;out.mkdir(exist_ok=True,parents=True)
    def load_csv(f):return list(csv.DictReader(f.open()))
    full=load_csv(a.data/"population-summary.csv")
    sample=load_csv(out/"sample-summary.csv")
    pub=load_csv(a.data/"publisher-values.csv"); manifest=json.loads((a.data/"manifest.json").read_text())
    ref=json.loads((a.data/"population-reference.json").read_text())
    def measured(name,tab=full,stratum="all"):
        return sorted([r for r in tab if r["estimate_name"]==name and r["stratum"]==stratum],key=lambda r:int(r["team_size"]))
    def vals(name,tab=full,stratum="all",col="estimate"):return np.array([float(r[col]) for r in measured(name,tab,stratum)])
    def series(name,color,stratum="all"):return tuple([vals(name,stratum=stratum),color,False]+[vals(name,stratum=stratum,col=k) for k in ("ci_low","ci_high")])
    def printed(panel,metric):
        return np.array([float(r["published"]) for r in pub
                         if r["panel"] == panel and r["metric"] == metric and int(r["team_size"]) <= 10])
    audit = load_csv(a.data/"figure2f-scale-audit.csv")
    strata = load_csv(out/"figure3a-comparison.csv")
    boot = load_csv(out/"sample-tail-bootstrap.csv")
    notebook = load_csv(a.data/"notebook-comparison.csv")
    def original(panel, metric, band="all"):
        rows = sorted((r for r in notebook if r["panel"] == panel and r["metric"] == metric
                       and r["stratum"] == band.rstrip("%")), key=lambda r: int(r["team_size"]))
        return np.array([float(r["estimate"]) for r in rows])
    bands = list(dict.fromkeys(r["stratum"] for r in strata))
    def approx(panel,metric):return (printed(panel,metric),GREY,True,None,None)
    N=ref["n"];S=manifest["sample_n"]
    dis=vals("percentile_of_mean_D");cites=vals("median_citations");dt=vals("top_D_ratio");ct=vals("top_citation_ratio")
    person=lambda x: f"{x:.0f}" if x%1==0 else f"{x:.1f}"
    figures=out/"figures";figures.mkdir(exist_ok=True)
    def inclusive_tail(metric, color):
        ratios = original("2d", metric)
        counts = np.array([int(r["n"]) for r in measured("top_D_ratio")])
        proportions = ratios * .05
        radius = 1.96*np.sqrt(proportions*(1-proportions)/counts)/.05
        return ratios, color, False, ratios-radius, ratios+radius
    def figures1(c,x,y,w,h):
        cw=(w-20)/2
        chart(c,x,y,cw,h,"Mean disruption, percentile", [series("percentile_of_mean_D",GREEN),approx("2a","disruption")],ticks_for(dis,printed("2a","disruption"),step=20))
        chart(c,x+cw+20,y,cw,h,"Citations per article", [series("mean_citations",RUST), approx("2a","impact"), series("median_citations",BLUE)],ticks_for(cites,printed("2a","impact"),step=5))
    def figures2(c,x,y,w,h):
        cw=(w-20)/2
        chart(c,x,y,cw,h,"Top 5% by disruption", [inclusive_tail("top_D_ratio_inclusive",GREEN),approx("2d","disruption")],np.arange(0,2.51,.5),1)
        chart(c,x+cw+20,y,cw,h,"Top 5% by citations", [inclusive_tail("top_citation_ratio_inclusive",RUST),approx("2d","impact")],np.arange(0,max(2.5,np.ceil(max(ct)*2)/2)+.001,.5),1)
    def figures3(c,x,y,w,h):
        gap = 13
        cw = (w-2*gap)/3
        ch = (h-37)/2
        for i,band in enumerate(bands):
            rows = sorted((r for r in strata if r["stratum"]==band), key=lambda r:int(r["team_size"]))
            observed = original("3a", "D_percentile_full", band)
            published = np.array([float(r["published"]) for r in rows])
            yy = y + (ch+37 if i<3 else 0)
            chart(c,x+(i%3)*(cw+gap),yy,cw,ch,band,
                  [(observed,GREEN,False,None,None),(published,GREY,True,None,None)],[0,50,100],
                  show_xlabel=False)
    def figures4(c,x,y,w,h):
        cw=(w-24)/3
        for i,(panel,title) in enumerate([("2d","Articles"),("2e","Patents"),("2f","Software")]):
            ds=printed(panel,"disruption");cs=printed(panel,"impact")
            if panel=="2f":
                ds=np.array([float(r["pdf_disruption"]) for r in audit])
            chart(c,x+i*(cw+12),y,cw,h,title,[(ds,GREEN,True,None,None),(cs,RUST,True,None,None)],np.arange(0,3.01,1),1,group="Team size")
    names=[("article-impact",figures1),("extreme-outcomes",figures2),("citation-strata",figures3),("published-cross-domain",figures4)]
    for name,draw in names:
        page_height = 304 if name=="citation-strata" else 248
        dest=figures/(name+".pdf");c=canvas.Canvas(str(dest),pagesize=(555,page_height),invariant=1)
        draw(c,12,44,530,page_height-113)
        if name=="citation-strata":
            txt(c,226,30,"Authors per article",9,color=MUTED)
        legend(c,30,9,([("Recalculated",INK,False),("Median citations",BLUE,False),("Publisher source data",GREY,True)] if name=="article-impact" else [("Recalculated",INK,False),("Publisher source data",GREY,True)] if name=="extreme-outcomes" else [("Extreme disruption",GREEN,True),("High impact",RUST,True)] if name=="published-cross-domain" else [("Recalculated",GREEN,False),("Publisher source data",GREY,True)]))
        c.showPage();c.save()
        d=pypdfium2.PdfDocument(dest);d[0].render(scale=2).to_pil().save(figures/(name+".png"));d.close()
    c=canvas.Canvas(str(out/"report.pdf"),pagesize=A4,invariant=1)
    c.setTitle("Team size, disruption and citation impact");c.setAuthor("WHALES replication")
    def head(page,section,title):
        txt(c,46,H-45,"SCIENCE OF SCIENCE  /  REPLICATION STUDY",9,"Helvetica-Bold",GREEN)
        c.setFont("Helvetica",9);c.setFillColor(COL(MUTED));c.drawRightString(W-46,H-45,section)
        line(c,46,H-58,W-46,H-58);txt(c,46,H-97,title,23,"Helvetica-Bold")
        line(c,46,45,W-46,45);txt(c,46,29,"Wu, Wang & Evans (Nature, 2019)  /  Article-level reproduction",8,color=MUTED)
        c.drawRightString(W-46,29,str(page))
    def sub(y,t):txt(c,46,y,t,13,"Helvetica-Bold")
    def note(y,t):return para(c,46,y,t,size=9,leading=13)
    head(1,"01  /  Typical outcomes","Team size, disruption and citation impact")
    y=para(c,46,H-120,f"Do large teams attract more citations while small teams produce more disruptive papers? We recalculated the article panels of Figure 2 using {N:,} eligible records from the authors' public release. The dashed lines show the values in the journal's source workbook.")
    figures1(c,45,H-375,W-90,145)
    legend(c,62,H-396,[("Mean D",GREEN,False),("Mean citations",RUST,False),("Median citations",BLUE,False),("Publisher source data",GREY,True)])
    note(H-412,"Figure 1. Articles published from 1954 to 2014. The left axis gives the pooled percentile of each team's mean disruption score. The right panel shows the arithmetic mean and median of citations against the workbook series. Vertical intervals are approximate 95% intervals conditional on the released records and rank reference. Many are smaller than the symbols.")
    sub(H-493,"What changed between one and ten authors?")
    para(c,46,H-509,f"The percentile of mean disruption moved from <b>{dis[0]:.1f}</b> for solo papers to <b>{dis[-1]:.1f}</b> for ten-author papers. Median citations moved from <b>{person(cites[0])}</b> to <b>{person(cites[-1])}</b>. The Fig. 2a workbook gives {printed('2a','impact')[0]:.2f} and {printed('2a','impact')[-1]:.2f}. The corresponding means in the release are {vals('mean_citations')[0]:.1f} and {vals('mean_citations')[-1]:.1f}. Across all ten groups, the plotted curve is closer to the means (average gap {np.abs(vals('mean_citations')-printed('2a','impact')).mean():.2f} citations) than to the medians ({np.abs(cites-printed('2a','impact')).mean():.2f}). The authors’ public notebook plots the mean. The published caption calls it a median.")
    sub(H-621,"What does disruption measure?")
    para(c,46,H-638,"A later paper may cite the focal article alone (i), cite both it and its references (j), or cite only its references (k). The score D = (i - j) / (i + j + k) rises when later work cites the focal article without also citing its predecessors. It describes citation behavior. The release supplies D directly. It omits the citation edges needed to reconstruct the index.")
    c.showPage()
    head(2,"02  /  Extreme outcomes","Which teams reach the upper tail?")
    para(c,46,H-120,"Figure 2d counts articles at or above the population’s 95th percentile. A ratio of 1 means that 5% of a team-size group meets the cutoff. A ratio of 2 means that 10% qualifies. Including ties can put more than 5% of all articles above or at the cutoff.")
    figures2(c,45,H-373,W-90,150)
    legend(c,78,H-394,[("Recalculated",INK,False),("Publisher source data",GREY,True)])
    note(H-414,f"Figure 2. Ratios use {N:,} eligible papers and a common 5% baseline across all team sizes. Following the authors’ notebook, all ties at the cutoff count toward the tail. Intervals condition on these empirical thresholds. The horizontal line marks the 5% baseline.")
    sub(H-491,"How close is the reproduction?")
    direct_d = original("2d","top_D_ratio_inclusive")
    direct_c = original("2d","top_citation_ratio_inclusive")
    para(c,46,H-509,f"Using the authors’ inclusive cutoff, the disruption ratios were <b>{direct_d[0]:.3f} and {direct_d[-1]:.3f}</b> at one and ten authors. The workbook gives {printed('2d','disruption')[0]:.3f} and {printed('2d','disruption')[-1]:.3f}. For citations the corresponding ratios were {direct_c[0]:.3f} and {direct_c[-1]:.3f} (workbook {printed('2d','impact')[0]:.3f} and {printed('2d','impact')[-1]:.3f}). Giving tied articles fractional weight so exactly 5% qualify yields disruption ratios of {dt[0]:.3f} and {dt[-1]:.3f}.")
    sub(H-617,"Do the endpoint estimates hold in a smaller sample?")
    sample_d = {int(r["team_size"]):r for r in boot if r["estimate_name"]=="top_D_ratio"}
    def bootstrap_text(size):
        row = sample_d[size]
        return f"{float(row['estimate']):.2f} (95% interval {float(row['ci_low']):.2f} to {float(row['ci_high']):.2f})"
    para(c,46,H-633,f"With fractional cutoff weights, the {S:,}-article sample gives {bootstrap_text(1)} for solo papers and {bootstrap_text(10)} for ten authors. We resampled articles within team size 1,000 times (seed 2019), holding the sample tail cutoff and tie weights fixed.")
    c.showPage()
    head(3,"03  /  Scope and sensitivity","How sensitive is the pattern?")
    para(c,46,H-119,"Does the small-team pattern persist among papers with similar citation counts? We used the six citation-count ranges in the authors’ Figure 3a notebook. Each panel compares our article-level estimate with the journal's workbook at ten team sizes.")
    figures3(c,45,H-441,W-90,237)
    txt(c,254,H-449,"Authors per article",9,color=MUTED)
    legend(c,100,H-470,[("Recalculated",GREEN,False),("Publisher source data",GREY,True)])
    note(H-486,"Figure 3. Panels show citation percentile bands. All vertical axes give the pooled percentile of the group's mean D, from 0 to 100. Dashed lines reproduce sheet a of the Figure 3 workbook. Curves use the full article population.")
    sub(H-557,"How close are the 60 points?")
    estimates = np.concatenate([original("3a","D_percentile_full",b) for b in bands])
    seeded = np.concatenate([original("3a","D_percentile_seeded",b) for b in bands])
    ordered = [r for b in bands for r in sorted((r for r in strata if r["stratum"]==b),key=lambda r:int(r["team_size"]))]
    published_3a = np.array([float(r["published"]) for r in ordered])
    delta = estimates-published_3a
    ix=int(np.argmax(np.abs(delta)))
    worst=ordered[ix]
    para(c,46,H-574,f"The mean absolute difference was <b>{np.abs(delta).mean():.2f} percentile points</b>. {int((np.abs(delta)<=1).sum())} of 60 estimates were within one point. The largest gap was at {worst['team_size']} authors in the {worst['stratum']} band ({estimates[ix]:.2f} recalculated, {published_3a[ix]:.2f} published). The two largest gaps occur near D = 0, where many papers tie.")
    sub(H-660,"Does the choice of reference change the result?")
    para(c,46,H-677,f"The notebook ranks each group against 10,000 randomly drawn disruption scores. Its original seed is unknown. Our fixed draw (seed 2019) gives a mean absolute gap of {np.abs(seeded-published_3a).mean():.2f} points. Using the full reference and deriving the bands from citation midranks gives {np.mean([abs(float(r['midrank_minus_published'])) for r in strata]):.2f}. All three calculations show lower disruption for ten-author teams than for solo authors in each band.")
    c.showPage()
    head(4,"04  /  Published evidence","The wider pattern in the published figures")
    para(c,46,H-119,"The source workbooks compare articles, patents and software. We checked these published values against the figure. Article-level evidence for the first domain appears on pages 1-3. The other two domains use published aggregates.")
    figures4(c,45,H-327,W-90,126)
    legend(c,78,H-350,[("Extreme disruption",GREEN,True),("High impact",RUST,True)])
    note(H-370,"Figure 4. Published Figure 2d-f. Extreme disruption is the top 5% for articles and patents and D = 1 for software. All citation curves use the workbook. The green software curve shows the vector coordinates in the printed PDF.")
    sub(H-446,"Why do the two versions of the software curve differ?")
    first,last=audit[0],audit[-1]
    para(c,46,H-461,f"At one and ten contributors, the Excel disruption ratios are <b>{float(first['workbook_disruption']):.4f} and {float(last['workbook_disruption']):.4f}</b>. In print they are <b>{float(first['pdf_disruption']):.4f} and {float(last['pdf_disruption']):.4f}</b>. Dividing the Excel values by <b>14</b> reproduces all ten plotted points (maximum absolute difference below 0.000021). The citation series matches without rescaling.")
    para(c,46,H-545,"The caption says 69% of software projects reached D = 1. Changing a 5% reference to 70% would produce a factor of 14. Using 69% would produce 13.8. The workbook contains values without a denominator formula. The public notebook covers article figures only. The historical reason for using 14 remains unknown.")
    sub(H-623,"How far back do teams look?")
    note(H-639,"Figure 4a-c source workbooks. Entries show the two endpoint values for each domain.")
    xvals=[47,153,252,388]
    for xx,headtext in zip(xvals,["Domain","Team sizes","Mean age (years)","Median popularity"]): txt(c,xx,H-670,headtext,9,"Helvetica-Bold")
    line(c,47,H-678,W-48,H-678)
    for k,(panel,domain,teams) in enumerate([("4a","Articles","1 and 10"),("4b","Patents","1 and 10"),("4c","Software","2 and 10")]):
        age=printed(panel,"reference_age");pop=printed(panel,"reference_popularity");yy=H-699-k*19
        for xx,value in zip(xvals,[domain,teams,f"{age[0]:.2f} to {age[-1]:.2f}",f"{pop[0]:g} to {pop[-1]:g}"]):txt(c,xx,yy,value,9.4)
    c.showPage()
    head(5,"05  /  Evidence and methods","Data, estimators and verification")
    sub(H-137,"Archive and sample")
    counts=manifest["counts"]
    para(c,46,H-153,f"The authors' Harvard Dataverse release (v4.0, file 10296408) supplies a year, article identifier, team size, citations, D and title for each row. We read {counts['read']:,} rows and retained {N:,} with a year from 1954 to 2014, positive integer team size, at least one citation and valid D in [-1, 1]. Zero D is retained. Each source row is a work. Figures show {ref['shown_n']:,} papers with 1 to 10 authors. Larger teams still contribute to the reference distribution. The released citation totals and scores are used as supplied.")
    sub(H-285,"Definitions and uncertainty")
    para(c,46,H-302,f"The authors’ notebook ranks each group’s mean D against a random draw of 10,000 article scores. We report the full-population rank and repeat the notebook procedure with seed 2019. Figure 3a uses the authors’ six integer citation ranges. The Figure 2d population cutoffs are D = {ref['d_tail_cut']:.5g} and {ref['c_tail_cut']:.0f} citations. The notebook includes cutoff ties and divides by 0.05. We also compute fractional weights to test sensitivity to this convention.")
    para(c,46,H-422,"Our conditional 95% intervals use standard errors for group means and tail shares and a sign-test approximation for median citations. The original Figure 2a code used 50 bootstrap draws of one tenth of each group. Our Figure 2d sample check uses 1,000 full-size within-group draws. These intervals do not account for clustering by author.")
    sub(H-520,"Follow a plotted point")
    para(c,46,H-538,"In <b>data/notebook-comparison.csv</b>, select panel 2d, team_size 1, metric top_D_ratio_inclusive. Its estimate and sample size produce the first green point and its conditional interval on page 2. <b>make reproduce</b> recomputes the bundled sample and rebuilds the report. <b>make full</b> reconstructs the population and sample from the checksum-verified original ZIP.")
    sub(H-643,"Sources")
    y=note(H-659,'Wu, L., Wang, D. &amp; Evans, J. A. (2019). <i>Large teams develop and small teams disrupt science and technology.</i> Nature 566, 378-382. <link href="https://doi.org/10.1038/s41586-019-0941-9" color="#096F64">doi:10.1038/s41586-019-0941-9</link>')
    y=note(y-9,'Wu, L., Wang, D. &amp; Evans, J. A. <i>Replication Data</i>, Harvard Dataverse, version 4.0 (CC0). <link href="https://doi.org/10.7910/DVN/JPWNNK" color="#096F64">doi:10.7910/DVN/JPWNNK</link>')
    y=note(y-8, 'Nature Source Data, Figures 2-4. <link href="https://www.nature.com/articles/s41586-019-0941-9#Sec23" color="#096F64">Publisher workbooks</link>. The <link href="https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb" color="#096F64">authors’ article notebook</link> gives the means, thresholds and citation ranges used here.')
    note(y-7, "The released article records do not contain the information needed to estimate author fixed effects or citation timing. Patent and software results here use published aggregates.")
    c.showPage();c.save()
    print(out/"report.pdf")

if __name__=="__main__":main()
