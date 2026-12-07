"""An evidence-bound scientific agent. A real model chooses the next local research tool after each result."""
import argparse, csv, datetime, json, os, shutil, subprocess, sys, time
from pathlib import Path

TOOLS = """Available tools, each taking exactly one JSON action:
{"tool":"inspect"} reads the archive manifest, data grain, reference definition and available files.
{"tool":"reproduce"} runs the public Python pipeline: recompute sample statistics, then render the verified population and sample results in the report.
{"tool":"rows","metric":"top_D_ratio","stratum":"all","sizes":[1,10]} reads BOTH population and sample numbers. Other metrics are top_citation_ratio, mean_citations, median_citations, mean_D, mean_of_paper_percentiles, percentile_of_mean_D. Optional stratum lower/middle/upper applies to percentile_of_mean_D.
{"tool":"published","panel":"2d"} reads printed curve endpoints. Valid panels 2a through 2f and 4a through 4c.
{"tool":"finish","answer":"..."} delivers concise English findings citing relative files and row keys. Only finish after a successful reproduce and after inspecting evidence.
Return one JSON object. Never include private reasoning, shell commands, markdown fences or additional prose. Choose tools according to evidence still needed. You have up to 12 calls and can request multiple relevant tool actions by returning a JSON array. Tail membership is fractional at tied thresholds."""

def records(path):
    with path.open() as f:return list(csv.DictReader(f))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--question",type=Path,default=Path("research/question.md"))
    p.add_argument("--output",type=Path,default=Path("research/runs"))
    args=p.parse_args()
    if os.getenv("WHALES_AGENT","codex")=="codex":
        from run_codex import main as codex_main
        return codex_main()
    if os.getenv("WHALES_AGENT")!="claude" or not shutil.which("claude"):
        raise SystemExit("Choose WHALES_AGENT=codex or install Claude Code for WHALES_AGENT=claude.")
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest=args.output/stamp;dest.mkdir(parents=True)
    prompt=args.question.read_text().strip()
    log={"question":prompt,"harness":"Claude Code CLI with project-scoped evidence tools",
         "version":subprocess.check_output(["claude","--version"],text=True).strip(),
         "steps":[],"models":[],"status":"running"}
    observations=[]
    complete=False
    def persist():
        (dest/"actions.json").write_text(json.dumps(log,indent=2)+"\n")
    def act(a):
        nonlocal complete
        name=a["tool"]
        if name=="inspect":
            return {"data":json.loads(Path("data/manifest.json").read_text()),
                    "source":"Wu, Wang & Evans (2019), Figure 2 caption specifies median citations. Percentile of mean D uses the eligible pooled distribution.",
                    "inputs":{"data/articles-sample.npz":"Work-level CC0 sample; recomputed offline", "data/population-summary.csv":"Full-data group estimates, recomputed from the original article ZIP by make full","data/published-curves.csv":"Approximate digitized points, Figures 2a-f and 4a-c; no patent or software microdata"}}
        if name=="reproduce":
            run=subprocess.run(["make","reproduce",f"PYTHON={sys.executable}"],capture_output=True,text=True,timeout=240)
            complete=(run.returncode==0)
            return {"command":"make reproduce","exit_code":run.returncode,"output":(run.stdout+run.stderr).replace(sys.executable,"python3")[-1600:]}
        if name=="rows":
            if not complete:raise ValueError("Run reproduce before inspecting the fresh output rows.")
            metric=a["metric"];stratum=a.get("stratum","all");sizes=set(map(int,a.get("sizes",[1,10])))
            rows={}
            for path in [Path("data/population-summary.csv"),Path("outputs/sample-summary.csv")]:
                rows[str(path)]=[r for r in records(path) if r["estimate_name"]==metric and r["stratum"]==stratum and int(r["team_size"]) in sizes]
            return rows
        if name=="published":
            panel=a["panel"]
            return {"data/published-curves.csv":[r for r in records(Path("data/published-curves.csv")) if r["panel"]==panel and r["team_size"] in (("2","10") if panel=="4c" else ("1","10"))], "caption": "The published Figure 2d caption gives 1.72 and 0.28 for single- and ten-author top disruption ratios." if panel=="2d" else "Printed centerlines are approximate."}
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
                    if not answer:raise ValueError("Empty answer")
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
