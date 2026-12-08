"""Run the scientific question in a real Codex CLI session. Publish only tool actions and final findings."""
import argparse, json, os, shlex, shutil, subprocess, sys, time
from pathlib import Path

from cohort_evidence import verify as verify_cohorts
from verify_research import reproduction_evidence


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--question",type=Path,default=None)
    p.add_argument("--output",type=Path,default=Path("research/runs"))
    p.add_argument("--model",default=os.getenv("WHALES_MODEL",""))
    p.add_argument("--study", choices=["reproduction", "cohorts"], default="reproduction")
    p.add_argument("--data", type=Path, help="Article arrays for the cohort follow-up.")
    args=p.parse_args()
    if args.question is None:
        args.question = Path("research/cohort-question.md" if args.study == "cohorts" else "research/question.md")
    cli=shutil.which("codex")
    if not cli:raise SystemExit("Install Codex CLI and sign in before running make research.")
    out=args.output/time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())
    out.mkdir(parents=True)
    command=[cli,"exec","--ephemeral","--json","--sandbox","workspace-write",
             "-c",'model_reasoning_effort="low"']
    if args.model:command+=["--model",args.model]
    command.append("-")
    out = out.resolve()
    evidence = out / "results"
    python = shlex.quote(sys.executable)
    target = shlex.quote(os.path.relpath(evidence))
    question = args.question.read_text().strip()
    if args.study == "cohorts":
        full = Path("data/raw/full.npz")
        article_data = args.data or (full if full.exists() else Path("data/articles-sample.npz"))
        source = shlex.quote(str(article_data))
        instructions = (f"Choose and justify the publication periods, smaller and larger team sizes, high-D percentile "
                        f"and reference population yourself. Inspect the input {source} first. Run {python} "
                        f"scripts/cohort_evidence.py --help, then use that tool with --data {source} --out {target} "
                        "and your chosen parameters. Include its rows verbatim as a Markdown table in your final answer. "
                        "Explain the result and its limitations in plain English. Keep all writes inside the run directory.")
    else:
        instructions = (f"Run make reproduce PYTHON={python} OUT={target}. Then run {python} "
                        f"scripts/verify_research.py {target} and include its numerical sentence verbatim in your answer.")
    prompt = question + "\n\nExecution and evidence instructions:\n" + instructions
    (out / "question.md").write_text(question + "\n")
    meta={"question":args.question.read_text().splitlines()[0],"agent":subprocess.check_output([cli,"--version"],text=True).strip(),"model":args.model or "configured default","steps":[]}
    meta["study"] = args.study
    if args.study == "cohorts":
        meta["data"] = os.path.relpath(article_data)
    work=str(Path.cwd())
    def clean(text):
        return text.replace(sys.executable,"python3").replace(work,".").replace(str(Path.home()),"~")
    with (out/"diagnostic.log").open("w") as err:
        proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True)
        proc.stdin.write(prompt);proc.stdin.close()
        answer=""
        for raw in proc.stdout:
            try: event=json.loads(raw)
            except ValueError: continue
            item=event.get("item",{})
            if event.get("type")=="item.completed":
                if item.get("type")=="command_execution":
                    meta["steps"].append({"command":clean(item.get("command","")),"exit_code":item.get("exit_code"),"output":clean(item.get("aggregated_output",""))[-2100:]})
                if item.get("type")=="agent_message":answer=clean(item.get("text",""))
            if event.get("type") in ("turn.failed","error"):
                meta["error"]=clean(str(event.get("error",event.get("message","Provider error"))))[:500]
        ret=proc.wait()
    meta["exit_code"]=ret
    meta["executed_tools"]=len(meta["steps"])
    if answer:
        answer = answer.replace("](" + os.path.relpath(out) + "/", "](")
        (out/"answer.md").write_text(answer+"\n")
    try:
        if ret or not answer or not any(step["exit_code"] == 0 for step in meta["steps"]):
            raise ValueError(meta.get("error") or "Agent did not complete the run.")
        if args.study == "cohorts":
            meta["verification"] = verify_cohorts(evidence, article_data, answer)
        else:
            claim = reproduction_evidence(evidence)
            if claim not in answer:
                raise ValueError("Answer omits the verified sample result.")
            meta["verification"] = claim
    except (OSError, ValueError, KeyError, StopIteration) as error:
        meta["status"] = "incomplete"
        meta["error"] = str(error)
    else:
        meta["status"] = "complete"
    (out/"actions.json").write_text(json.dumps(meta,indent=2)+"\n")
    if meta["status"] == "complete":
        (out/"diagnostic.log").unlink(missing_ok=True)
        print("Research evidence:",out)
    else:raise SystemExit(f"Agent run incomplete. See {out} for diagnostics: {meta.get('error')}")
if __name__=="__main__":main()
