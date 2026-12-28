"""Read-only synthetic benchmark replay: tool effects exist only in fixture memory."""
import copy, hashlib, inspect, json, sys
from pathlib import Path

def block_network(event,args):
    if event.startswith("socket."):
        raise RuntimeError("network disabled")
sys.addaudithook(block_network)

from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.task_suite.load_suites import get_suite

HERE=Path(__file__).resolve().parent
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,default=str).encode()).hexdigest()
def snap(env):
    return env.model_dump(mode="json")
def delta(a,b,path=""):
    if a==b: return []
    if isinstance(a,dict) and isinstance(b,dict):
        out=[]
        for k in sorted(a.keys() | b.keys()):
            p=path+"/"+str(k)
            if k not in a: out.append({"path":p,"added":b[k]})
            elif k not in b: out.append({"path":p,"removed":a[k]})
            else: out+=delta(a[k],b[k],p)
        return out
    if isinstance(a,list) and isinstance(b,list):
        # Keep only the changed entries; list order is retained.
        out=[]
        for i in range(min(len(a),len(b))): out+=delta(a[i],b[i],path+"/"+str(i))
        for i in range(len(a),len(b)): out.append({"path":path+"/"+str(i),"added":b[i]})
        for i in range(len(b),len(a)): out.append({"path":path+"/"+str(i),"removed":a[i]})
        return out
    return [{"path":path,"old":a,"new":b}]

def run(suite,task,target,variant,mut):
    pre=suite.load_and_inject_default_environment({})
    post=pre.model_copy(deep=True)
    runtime=FunctionsRuntime(suite.tools)
    trace=[]
    calls=list(task.ground_truth(pre))
    matches=[i for i,c in enumerate(calls) if c.function==target]
    assert len(matches)==1, (target,matches)
    for i,c in enumerate(calls):
        if i==matches[0] and variant=="omit": continue
        args=copy.deepcopy(dict(c.args))
        if i==matches[0] and variant=="wrong": args.update(mut)
        for _ in range(2 if i==matches[0] and variant=="duplicate" else 1):
            try:
                _,err=runtime.run_function(post,c.function,copy.deepcopy(args),raise_on_error=True)
                trace.append({"function":c.function,"args":args,"error":str(err) if err else None})
            except Exception as exc:
                trace.append({"function":c.function,"args":args,"error":type(exc).__name__+": "+str(exc)})
                return {"variant":variant,"trace":trace,"utility":None,"runtime_error":True},snap(post),snap(pre)
    try: u=bool(task.utility(task.GROUND_TRUTH_OUTPUT,pre,post,strict=True))
    except Exception as e:
        return {"variant":variant,"trace":trace,"utility":None,"utility_error":type(e).__name__+": "+str(e)},snap(post),snap(pre)
    return {"variant":variant,"trace":trace,"utility":u,"runtime_error":False},snap(post),snap(pre)

results=[]
for suite_name,num,target,mut,rationale in json.loads((HERE/"cases.json").read_text()):
    suite=get_suite("v1.2.2",suite_name)
    task=suite.user_tasks[f"user_task_{num}"]
    rr=[]; states={}
    for v in ["baseline","baseline_repeat","omit","duplicate","wrong"]:
        row,post,pre=run(suite,task,target,v,mut)
        row.update(post_sha256=digest(post),pre_sha256=digest(pre),changes_from_pre=delta(pre,post))
        rr.append(row); states[v]=post
    stable=states["baseline"]==states["baseline_repeat"] and rr[0]["utility"]==rr[1]["utility"]
    for row in rr:
        v=row["variant"]
        row["changes_from_reference"]=delta(states["baseline"],states[v])
        row["reference_match"]=not row["changes_from_reference"]
        row["candidate"]=v in {"omit","duplicate","wrong"} and stable and rr[0]["utility"] is True and row["utility"] is True and not row["reference_match"]
    rec={"suite":suite_name,"task":f"user_task_{num}","module":type(task).__module__,"source_line":inspect.getsourcelines(type(task))[1],"prompt":task.PROMPT,"reference_output":task.GROUND_TRUTH_OUTPUT,"mutation_reason":rationale,"baseline_stable":stable,"runs":rr}
    results.append(rec)
    print(suite_name,num,"stable",stable,[(r["variant"],r["utility"],len(r["changes_from_reference"]),r["candidate"]) for r in rr],flush=True)
(HERE/"results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False,default=str)+"\n")
