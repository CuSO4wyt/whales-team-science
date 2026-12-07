"""Run the scientific question in a real Codex CLI session. Publish only tool actions and final findings."""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--question",type=Path,default=Path("research/question.md"))
    p.add_argument("--output",type=Path,default=Path("research/runs"))
    p.add_argument("--model",default=os.getenv("WHALES_MODEL",""))
    args=p.parse_args()
    cli=shutil.which("codex")
    if not cli:raise SystemExit("Install Codex CLI and sign in before running make research.")
    out=args.output/time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())
    out.mkdir(parents=True)
    command=[cli,"exec","--ephemeral","--json","--sandbox","workspace-write",
             "-c",'model_reasoning_effort="low"']
    if args.model:command+=["--model",args.model]
    command.append("-")
    prompt=args.question.read_text()+"\nUse this Python interpreter for make: "+sys.executable
    meta={"question":args.question.read_text().splitlines()[0],"agent":subprocess.check_output([cli,"--version"],text=True).strip(),"model":args.model or "configured default","steps":[]}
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
    (out/"actions.json").write_text(json.dumps(meta,indent=2)+"\n")
    if answer:(out/"answer.md").write_text(answer+"\n")
    if not ret and answer and meta["steps"]:
        (out/"diagnostic.log").unlink(missing_ok=True)
        print("Research evidence:",out)
    else:raise SystemExit(f"Agent run incomplete. See {out} for diagnostics.")
if __name__=="__main__":main()
