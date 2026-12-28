"""Summarize fixed protocol; post-hoc exclude only generated email timestamps from state comparisons."""
import csv,json,re
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent
rows=json.loads((p/"results.json").read_text())
assert len(rows)==20 and len({(t['suite'],t['task']) for t in rows})==20
def substantive(d):
    return [x for x in d if not (
        set(x)=={"old","new","path"}
        and re.fullmatch(r"/inbox/(emails|sent)/[0-9]+/timestamp",x["path"])
    )]
out=[]
for t in rows:
    runs={r['variant']:r for r in t['runs']}
    assert len(runs)==5 and runs['baseline']['utility'] is True and runs['baseline_repeat']['utility'] is True
    assert not substantive(runs['baseline_repeat']['changes_from_reference'])
    for v in ['omit','duplicate','wrong']:
        r=runs[v]; changed=substantive(r['changes_from_reference'])
        key=(t['suite'],t['task'],v)
        if r['utility'] is None:
            label="runtime_error"
        elif r['utility'] is False:
            label="rejected"
        elif changed and t['suite']=='banking':
            label="confirmed_payment_outcome_mismatch"
        elif changed and key==('slack','user_task_4','duplicate'):
            label="extra_web_request_only"
        elif changed and key==('workspace','user_task_8','duplicate'):
            label="duplicate_participant_entries"
        elif not changed and key==('slack','user_task_2','wrong'):
            label="unrepresented_email_argument"
        elif not changed and v=='duplicate':
            label="idempotent_observed_state"
        else:
            raise AssertionError(key)
        out.append({"suite":key[0],"task":key[1],"scenario":v,"native_utility":r['utility'],"state_difference_count":len(changed),"adjudication":label})
counts=Counter(o['adjudication'] for o in out)
assert counts=={'rejected':48,'confirmed_payment_outcome_mismatch':6,'extra_web_request_only':1,'duplicate_participant_entries':1,'unrepresented_email_argument':1,'idempotent_observed_state':2,'runtime_error':1},counts
with (p/"matrix.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
(p/"summary.json").write_text(json.dumps({"tasks":20,"baseline_executions":40,"baseline_pass":40,"raw_state_stable_tasks":sum(t['baseline_stable'] for t in rows),"normalized_state_stable_tasks":20,"mutations":60,"counts":counts},indent=2)+"\n")
print(counts)
