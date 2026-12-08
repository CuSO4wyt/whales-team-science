"""An evidence-bound scientific agent. A real model chooses the next local research tool after each result."""
import argparse, csv, datetime, json, os, shutil, subprocess, sys, time
from pathlib import Path

TOOLS = """Available tools, each taking exactly one JSON action:
{"tool":"inspect"} reads the archive manifest, data grain, reference definition and available files.
{"tool":"reproduce"} runs the public Python pipeline: recompute sample statistics, then render the verified population and sample results in the report.
{"tool":"rows","panel":"2d","metric":"top_D_ratio_inclusive","sizes":[1,10]} looks up row-level results by metric, optional panel, citation band and team sizes. The primary file is data/notebook-comparison.csv. For 2a request mean_citations, mean_D, D_percentile_full or D_percentile_seeded. For 2d use top_D_ratio_inclusive or top_citation_ratio_inclusive. For 3a use mean_D, D_percentile_full or D_percentile_seeded and band, e.g. "band":"95-100%". The six bands are 0-10, 10-50, 50-75, 75-90, 90-95, 95-100; a trailing % is optional. Stratum is a synonym for band. The default is "all" for 2a/2d and the default sizes are [1,10]. Sensitivity metrics top_D_ratio, top_citation_ratio, median_citations, mean_of_paper_percentiles and percentile_of_mean_D come from the separate population and sample summaries.
{"tool":"published","panel":"2d"} reads official workbook endpoints. Valid panels 2a through 2f, 3a and 4a through 4c. Panel 3a gives all 60 direct workbook values, optionally filtered by band and sizes. Panel 2f also returns the PDF vector comparison.
{"tool":"finish","answer":"..."} delivers concise English findings citing relative files and row keys. Only finish after a successful reproduce and after inspecting evidence.
Return one JSON object. Never include private reasoning, shell commands, markdown fences or additional prose. Choose tools according to evidence still needed. You have up to 12 calls and can request multiple relevant tool actions by returning a JSON array. The population-summary and sample-summary tail rows use fractional ties as a sensitivity. The authors’ Figure 2d estimator includes every observation at or above the pooled 95th-percentile cutoff and divides each group share by 0.05."""

def records(path):
    with path.open() as f:return list(csv.DictReader(f))

def lookup_rows(action, results=Path("outputs")):
    metric = action["metric"]
    panel = action.get("panel")
    band = action.get("band", action.get("stratum"))
    sizes = set(map(int, action.get("sizes", [1, 10])))
    if band is None and panel != "3a":
        band = "all"

    result = {}
    for source, metric_column in [
        ("data/notebook-comparison.csv", "metric"),
        ("data/population-summary.csv", "estimate_name"),
        (str(results/"sample-summary.csv"), "estimate_name"),
    ]:
        result[source] = [
            row for row in records(Path(source))
            if row[metric_column] == metric and int(row["team_size"]) in sizes
            and (panel is None or row["panel"] == panel)
            and (band is None or row["stratum"].rstrip("%") == band.rstrip("%"))
        ]
    return result


def published_values(action):
    panel = action["panel"]
    if panel == "3a":
        source = "data/published-figure3a.csv"
        band = action.get("band", action.get("stratum"))
        sizes = set(map(int, action.get("sizes", range(1, 11))))
        return {source: [row for row in records(Path(source))
                        if int(row["team_size"]) in sizes
                        and (band is None or row["stratum"].rstrip("%") == band.rstrip("%"))]}

    source = "data/publisher-values.csv"
    sizes = set(map(int, action.get("sizes", [2, 10] if panel == "4c" else [1, 10])))
    evidence = {source: [row for row in records(Path(source))
                         if row["panel"] == panel and int(row["team_size"]) in sizes]}
    if panel == "2f":
        audit = "data/figure2f-scale-audit.csv"
        evidence[audit] = records(Path(audit))
    return evidence


def main():
    if os.getenv("WHALES_AGENT","codex") == "codex":
        from run_codex import main as codex_main
        return codex_main()
    from verify_research import reproduction_evidence
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--question",type=Path,default=Path("research/question.md"))
    p.add_argument("--output",type=Path,default=Path("research/runs"))
    args=p.parse_args()
    if os.getenv("WHALES_AGENT")!="claude" or not shutil.which("claude"):
        raise SystemExit("Choose WHALES_AGENT=codex or install Claude Code for WHALES_AGENT=claude.")
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest=args.output/stamp;dest.mkdir(parents=True)
    prompt=args.question.read_text().strip()
    log={"question":prompt,"harness":"Claude Code CLI with project-scoped evidence tools",
         "version":subprocess.check_output(["claude","--version"],text=True).strip(),
         "steps":[],"models":[],"status":"running"}
    results = dest / "results"
    observations=[]
    complete=False
    def persist():
        (dest/"actions.json").write_text(json.dumps(log,indent=2)+"\n")
    def act(a):
        nonlocal complete
        name=a["tool"]
        if name=="inspect":
            return {"data":json.loads(Path("data/manifest.json").read_text()),
                    "source":"Wu, Wang & Evans (2019). The Figure 2a caption describes median citations and the authors’ article notebook plots means. For disruption, the notebook ranks group means against a random reference of 10,000 pooled article scores. Figure 2d includes threshold ties, and Figure 3a uses six explicit citation groups. See docs/author-article-methods.md.",
                    "inputs":{"data/notebook-comparison.csv":"Primary article series using the authors’ estimators and explicit six citation bands, including full and seeded disruption references", "docs/author-article-methods.md":"Verified article procedures and figure-level comparisons", "data/articles-sample.npz":"Work-level CC0 sample; recomputed offline", "data/population-summary.csv":"Full-data sensitivity estimates including fractional tail ties, alternative citation bands and median citations","data/publisher-values.csv":"Official workbook values for Figs. 2 and 4; published aggregates", "data/published-figure3a.csv":"All 60 official citation-band points", "data/figure2f-scale-audit.csv":"Ten Fig. 2f PDF vector points, original workbook values and scale cross-check"}}
        if name=="reproduce":
            run=subprocess.run(["make","reproduce",f"PYTHON={sys.executable}",f"OUT={results}"],capture_output=True,text=True,timeout=240)
            complete=(run.returncode==0)
            claim = reproduction_evidence(results) if complete else None
            return {"include_in_answer":claim, "command":"make reproduce","exit_code":run.returncode,"output":(run.stdout+run.stderr).replace(sys.executable,"python3")[-1600:]}
        if name=="rows":
            if not complete:raise ValueError("Run reproduce before inspecting the fresh output rows.")
            return lookup_rows(a, results)
        if name=="published":
            return published_values(a)
        raise ValueError("Unknown research tool")
    try:
        for turn in range(12):
            guide="You are a scientific analyst. Investigate the question using only the tools below. Inspect the evidence, rerun the analysis, and compare matched outcomes. Describe data scopes separately.\n"+TOOLS
            command=["claude","-p","--tools","","--strict-mcp-config","--no-session-persistence","--disable-slash-commands","--output-format","json","--system-prompt",guide]
            r=subprocess.run(command,input=json.dumps({"question":prompt,"history":observations}),capture_output=True,text=True,timeout=150)
            if r.returncode:raise RuntimeError((r.stderr or r.stdout)[-900:])
            provider=json.loads(r.stdout)
            if provider.get("is_error"):raise RuntimeError(str(provider.get("result"))[:600])
            models=list(provider.get("modelUsage",{}))
            for model in models:
                if model not in log["models"]:log["models"].append(model)
            raw=provider["result"].strip()
            if raw.startswith("```"):
                raw=raw.split("\n",1)[1].rsplit("```",1)[0]
            try: actions=json.loads(raw)
            except ValueError:
                observations.append({"error":"Invalid JSON; return one valid tool action."});continue
            if isinstance(actions,dict):actions=[actions]
            for action in actions:
                if action.get("tool")=="finish":
                    if not complete or not any(s["action"]["tool"]=="rows" for s in log["steps"]):
                        observations.append({"error":"Please run reproduce and inspect the result rows before finishing."});continue
                    answer=action.get("answer","").strip()
                    claim = reproduction_evidence(results)
                    if claim not in answer:
                        observations.append({"error":"Include the verified sample result verbatim.", "include_in_answer":claim});continue
                    log["verification"] = claim
                    (dest/"answer.md").write_text(answer+"\n")
                    log["status"]="complete";log["model_turns"]=turn+1;persist();print("Research evidence:",dest);return
                try:result=act(action)
                except (ValueError,KeyError,TypeError) as e:result={"error":str(e)}
                entry={"turn":turn+1,"action":action,"result":result}
                observations.append(entry);log["steps"].append(entry);persist()
        raise RuntimeError("Call budget reached before a final answer.")
    except (Exception,KeyboardInterrupt) as e:
        log["status"]="incomplete";log["error"]=str(e)[:900];persist();raise

if __name__=="__main__":main()
