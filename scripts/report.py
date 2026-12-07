"""Create a paginated vector report and three standalone figures from the tabular results."""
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
    pub=load_csv(a.data/"published-curves.csv"); manifest=json.loads((a.data/"manifest.json").read_text())
    ref=json.loads((a.data/"population-reference.json").read_text())
    def measured(name,tab=full,stratum="all"):
        return sorted([r for r in tab if r["estimate_name"]==name and r["stratum"]==stratum],key=lambda r:int(r["team_size"]))
    def vals(name,tab=full,stratum="all",col="estimate"):return np.array([float(r[col]) for r in measured(name,tab,stratum)])
    def series(name,color,stratum="all"):return tuple([vals(name,stratum=stratum),color,False]+[vals(name,stratum=stratum,col=k) for k in ("ci_low","ci_high")])
    def printed(panel,metric):return np.array([float(r["approximate"]) for r in pub if r["panel"]==panel and r["metric"]==metric])
    def approx(panel,metric):return (printed(panel,metric),GREY,True,None,None)
    N=ref["n"];S=manifest["sample_n"]
    dis=vals("percentile_of_mean_D");cites=vals("median_citations");dt=vals("top_D_ratio");ct=vals("top_citation_ratio")
    person=lambda x: f"{x:.0f}" if x%1==0 else f"{x:.1f}"
    figures=out/"figures";figures.mkdir(exist_ok=True)
    def figures1(c,x,y,w,h):
        cw=(w-20)/2
        chart(c,x,y,cw,h,"Mean disruption, percentile", [approx("2a","disruption"),series("percentile_of_mean_D",GREEN)],ticks_for(dis,printed("2a","disruption"),step=20))
        chart(c,x+cw+20,y,cw,h,"Median citations", [approx("2a","impact"),series("median_citations",RUST)],ticks_for(cites,printed("2a","impact"),step=5))
    def figures2(c,x,y,w,h):
        cw=(w-20)/2
        chart(c,x,y,cw,h,"Top 5% by disruption", [approx("2d","disruption"),series("top_D_ratio",GREEN)],np.arange(0,2.51,.5),1)
        chart(c,x+cw+20,y,cw,h,"Top 5% by citations", [approx("2d","impact"),series("top_citation_ratio",RUST)],np.arange(0,max(2.5,np.ceil(max(ct)*2)/2)+.001,.5),1)
    def figures3(c,x,y,w,h):
        arr=[vals("percentile_of_mean_D",stratum=s) for s in ("lower","middle","upper")]
        chart(c,x,y,w,h,"Mean disruption, percentile", [series("percentile_of_mean_D",color,s) for color,s in [(GREEN,"lower"),(BLUE,"middle"),(RUST,"upper")]],ticks_for(*arr,step=20))
    def figures4(c,x,y,w,h):
        cw=(w-24)/3
        for i,(panel,title) in enumerate([("2d","Articles"),("2e","Patents"),("2f","Software")]):
            ds=printed(panel,"disruption");cs=printed(panel,"impact")
            chart(c,x+i*(cw+12),y,cw,h,title,[(ds,GREEN,True,None,None),(cs,RUST,True,None,None)],np.arange(0,3.01,1),1,group="Team size")
    names=[("article-impact",figures1),("extreme-outcomes",figures2),("citation-strata",figures3),("published-cross-domain",figures4)]
    for name,draw in names:
        dest=figures/(name+".pdf");c=canvas.Canvas(str(dest),pagesize=(555,248),invariant=1)
        draw(c,12,31,530,175)
        legend(c,30,9,([("All eligible article records",INK,False),("Published curve (digitized)",GREY,True)] if name in ("article-impact","extreme-outcomes") else [("Extreme disruption",GREEN,True),("High impact",RUST,True)] if name=="published-cross-domain" else [("Lower citations",GREEN,False),("Middle",BLUE,False),("Upper",RUST,False)]))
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
    y=para(c,46,H-120,f"Do large teams attract more citations while small teams produce more disruptive papers? We recalculated the article panels of Figure 2 using {N:,} eligible records from the authors' public release. The original curves are overlaid to show where the new calculation agrees and where it departs.")
    figures1(c,45,H-375,W-90,145)
    legend(c,78,H-396,[("Recalculated",INK,False),("Published curve (digitized)",GREY,True)])
    note(H-412,"Figure 1. Articles published from 1954 to 2014. The left axis gives the pooled percentile of each team's mean disruption score. The right chart shows the median citation count. Vertical intervals are approximate 95% intervals conditional on the released records and rank reference. Many are smaller than the symbols.")
    sub(H-493,"What changed between one and ten authors?")
    para(c,46,H-509,f"The percentile of mean disruption moved from <b>{dis[0]:.1f}</b> for solo papers to <b>{dis[-1]:.1f}</b> for ten-author papers. Median citations moved from <b>{person(cites[0])}</b> to <b>{person(cites[-1])}</b>. The printed citation curve reads approximately {printed('2a','impact')[0]:.0f} and {printed('2a','impact')[-1]:.0f} at the same endpoints. The corresponding means in the release are {vals('mean_citations')[0]:.1f} and {vals('mean_citations')[-1]:.1f}. Across all ten groups, the plotted curve is closer to the means (average gap {np.abs(vals('mean_citations')-printed('2a','impact')).mean():.2f} citations) than to the medians ({np.abs(cites-printed('2a','impact')).mean():.2f}). The authors' exact plotting transformation remains unverified.")
    sub(H-621,"What does disruption measure?")
    para(c,46,H-638,"A later paper may cite the focal article alone (i), cite both it and its references (j), or cite only its references (k). The score D = (i - j) / (i + j + k) rises when later work cites the focal article without also citing its predecessors. It describes citation behavior. The release supplies D directly. It omits the citation edges needed to reconstruct the index.")
    c.showPage()
    head(2,"02  /  Extreme outcomes","Which teams reach the upper tail?")
    para(c,46,H-120,"Figure 2d asks how often articles from each team size enter the top 5% of the full article population. A ratio of 1 means a team contributes top-tail work at the population rate. A ratio of 2 means twice that rate.")
    figures2(c,45,H-373,W-90,150)
    legend(c,78,H-394,[("Recalculated",INK,False),("Published curve (digitized)",GREY,True)])
    note(H-414,f"Figure 2. Ratios use {N:,} eligible papers and a common 5% baseline across all team sizes. Ties at the cutoff receive equal fractional weight. Intervals condition on these empirical thresholds. The horizontal line marks the 5% baseline.")
    sub(H-491,"How close is the reproduction?")
    para(c,46,H-509,f"Solo papers reached the disruption tail at <b>{dt[0]:.2f} times</b> the baseline, compared with <b>{dt[-1]:.2f} times</b> for ten-author teams. The original Figure 2 caption gives 1.72 and 0.28. For highly cited articles the corresponding recalculated ratios were {ct[0]:.2f} and {ct[-1]:.2f}. These comparisons describe differences across observed teams. They do not identify the effect of changing a team's size.")
    sub(H-625,"A small file for independent checks")
    dts=vals("top_D_ratio",sample)
    para(c,46,H-643,f"The bundled sample contains {S:,} article records selected reproducibly from throughout the archive. Rerunning Figure 2d on those rows gives disruption ratios of {dts[0]:.2f} (one author) and {dts[-1]:.2f} (ten authors). The sample and population estimates can be inspected separately in the CSV files.")
    c.showPage()
    head(3,"03  /  Scope and sensitivity","How sensitive is the pattern?")
    lo=ref["median_citation_cut"];hi=ref["upper_citation_cut"]
    para(c,46,H-119,f"We repeated the calculation within three groups based on the full citation distribution. The lower group includes articles with at most {lo} citations and the upper group starts at {hi}. The middle group contains all counts in between. All use the same disruption percentile reference.")
    figures3(c,45,H-365,W-90,145)
    legend(c,78,H-385,[("Lower citations",GREEN,False),("Middle",BLUE,False),("Upper",RUST,False)])
    note(H-405,"Figure 3. This three-stratum check is adapted from Figure 3a. The original uses six percentile bands. The data and confidence intervals follow Figure 1. The comparison does not adjust for publication year, field, or author identity.")
    sub(H-468,"Two ways to summarize disruption")
    alt=vals("mean_of_paper_percentiles");upper=vals("percentile_of_mean_D",stratum="upper")
    para(c,46,H-483,f"Within the upper citation group, the percentile of mean D moves from {upper[0]:.1f} to {upper[-1]:.1f} between one and ten authors. Across all articles, ranking each paper first and then averaging its percentile instead yields {alt[0]:.1f} and {alt[-1]:.1f}. The order of averaging and ranking changes the numerical scale.")
    sub(H-594,"What the cross-domain evidence supports")
    pat=printed("2b","disruption");soft=printed("2c","disruption")
    para(c,46,H-612,f"In the published figure, the patent disruption percentile moves from approximately {pat[0]:.0f} to {pat[-1]:.0f} and the software percentile from {soft[0]:.0f} to {soft[-1]:.0f}. These values were digitized from the printed curves. Article-level recomputation is independent of that extraction. Patent- and software-level re-estimation, fixed effects, reference ages and citation timing require additional inputs.")
    c.showPage()
    head(4,"04  /  Published evidence","The wider pattern in the published figures")
    para(c,46,H-119,"The published article, patent and software curves all relate team size to the relative frequency of extreme outcomes. We digitized their centerlines to compare the domains directly. Only the article estimates on the earlier pages were recalculated from individual records.")
    figures4(c,45,H-360,W-90,145)
    legend(c,78,H-380,[("Extreme disruption",GREEN,True),("High impact",RUST,True)])
    note(H-400,"Figure 4. Approximate values read from the original Figure 2d-f. Impact uses the top 5% in each domain. Extreme disruption uses the top 5% for articles and patents, and D = 1 for software. Each ratio is relative to the respective population rate. Original source windows are 1954-2014, 2002-2014 and 2011-2014.")
    sub(H-490,"How far back do teams look?")
    para(c,46,H-505,"The original Figure 4a-c links team size to the age and citation popularity of references. The figures below are readings of those published lines. The deposited article-level file does not include references or their historical citation counts.")
    xvals=[47,149,261,385]
    for xx,headtext in zip(xvals,["Domain","Teams compared","Mean age (years)","Median popularity"]):txt(c,xx,H-579,headtext,9,"Helvetica-Bold")
    line(c,47,H-587,W-48,H-587)
    for k,(panel,domain,teams) in enumerate([("4a","Articles","1 and 10"),("4b","Patents","1 and 10"),("4c","Software","2 and 10")]):
        age=printed(panel,"reference_age");pop=printed(panel,"reference_popularity");yy=H-608-k*24
        for xx,value in zip(xvals,[domain,teams,f"{age[0]:.1f} to {age[-1]:.1f}",f"{pop[0]:.1f} to {pop[-1]:.1f}"]):txt(c,xx,yy,value,9.4)
    note(H-694,"Software curves begin at team size 2. Published lines can fluctuate between the endpoints. The table describes the plotted pattern and cannot establish a mechanism for it.")
    c.showPage()
    head(5,"05  /  Evidence and methods","Data, estimators and verification")
    sub(H-137,"Archive and sample")
    counts=manifest["counts"]
    para(c,46,H-153,f"The authors' Harvard Dataverse release (v4.0, file 10296408) supplies a year, article identifier, team size, citations, D and title for each row. We read {counts['read']:,} rows and retained {N:,} with a year from 1954 to 2014, positive integer team size, at least one citation and valid D in [-1, 1]. Zero D is retained. Each source row is a work. Figures show {ref['shown_n']:,} papers with 1 to 10 authors. Larger teams still contribute to the reference distribution. The released citation totals and scores are used as supplied.")
    sub(H-285,"Definitions and uncertainty")
    para(c,46,H-302,f"For a score x, its percentile is 100 times the fraction below x plus half the fraction tied at x. We rank each team-size group's arithmetic mean D against all eligible papers. The paper describes a percentile of mean D for review articles, but the exact Figure 2 reference population and tie convention could not be verified. For Figure 2d the threshold values are D = {ref['d_tail_cut']:.5g} and {ref['c_tail_cut']:.0f} citations. Each boundary observation receives the same fraction needed to make the reference tail exactly 5%.")
    para(c,46,H-422,"Approximate 95% intervals use the standard error of mean D (then map both limits to percentiles), a sign-test normal approximation for median citations, and the standard error of fractional membership for the tail. Group observations are treated as independent. The paper used bootstrap intervals. Ties and clustering by author can affect precision.")
    sub(H-520,"Follow a plotted point")
    para(c,46,H-538,"Open <b>data/population-summary.csv</b>. Select panel 2d, team_size 1, estimate_name top_D_ratio. Its estimate, interval and sample size feed the first green point on page 2. <b>make reproduce</b> recomputes the bundled sample and rebuilds the report. <b>make full</b> reconstructs the population and sample from the checksum-verified original ZIP.")
    sub(H-643,"Sources")
    y=note(H-659,'Wu, L., Wang, D. &amp; Evans, J. A. (2019). <i>Large teams develop and small teams disrupt science and technology.</i> Nature 566, 378-382. <link href="https://doi.org/10.1038/s41586-019-0941-9" color="#096F64">doi:10.1038/s41586-019-0941-9</link>')
    note(y-9,'Wu, L., Wang, D. &amp; Evans, J. A. <i>Replication Data</i>, Harvard Dataverse, version 4.0 (CC0). <link href="https://doi.org/10.7910/DVN/JPWNNK" color="#096F64">doi:10.7910/DVN/JPWNNK</link>')
    c.showPage();c.save()
    print(out/"report.pdf")

if __name__=="__main__":main()
