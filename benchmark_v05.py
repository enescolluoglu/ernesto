import json, csv
from pathlib import Path
from html import escape
from ernesto_v02 import audit as audit2
from ernesto_v03 import audit as audit3
from ernesto_v04 import repair
ROOT=Path(__file__).parent

def metrics(gold,pred):
    if len(gold)!=len(pred): raise ValueError('Length mismatch')
    tp=sum(g and p for g,p in zip(gold,pred)); fp=sum(not g and p for g,p in zip(gold,pred)); fn=sum(g and not p for g,p in zip(gold,pred)); tn=len(gold)-tp-fp-fn
    precision=tp/(tp+fp) if tp+fp else 0; recall=tp/(tp+fn) if tp+fn else 0
    return dict(TP=tp,FP=fp,FN=fn,TN=tn,precision=precision,recall=recall,F1=2*precision*recall/(precision+recall) if precision+recall else 0)

def evaluate(data):
    gold=[r['gold_error'] for r in data]; a=list(audit2(data)); b=list(audit3(data)); c=list(repair(data))
    predictions={'prior flags':[bool(r['after_flags']) for r in data],'v0.2':[r['status']!='Unflagged' for r in a],'v0.3':[r['v03_status']!='Unflagged' for r in b]}
    return {k:metrics(gold,p) for k,p in predictions.items()},[dict(id=i+1,**r,v02=predictions['v0.2'][i],v03=predictions['v0.3'][i],proposal=c[i]['proposal'],repair_status=c[i]['repair_status']) for i,r in enumerate(data)]

def main():
    data=json.loads((ROOT/'benchmark.json').read_text()); scores,rows=evaluate(data); out=ROOT/'audit_v05'; out.mkdir(exist_ok=True)
    (out/'metrics.json').write_text(json.dumps(scores,indent=2)); (out/'cases.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    with (out/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    page='<meta charset="utf-8"><title>ERNESTO benchmark</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto}td,th{padding:10px;border-bottom:1px solid #ccc;text-align:left}article{padding:12px;border-bottom:1px solid #ccc}</style><h1>ERNESTO v0.5 — Evaluation</h1><p>New synthetic cases; author labels, not independently adjudicated. Prior flags are supplied fixtures, not a rerun of v0.1. Repair proposals are not automatically approved.</p><table><tr><th>Stage</th>'+''.join('<th>'+k+'</th>' for k in next(iter(scores.values())))+'</tr>'
    for k,v in scores.items():
        print(k,v); page+='<tr><td>'+k+'</td>'+''.join(f'<td>{x:.3f}</td>' if isinstance(x,float) else f'<td>{x}</td>' for x in v.values())+'</tr>'
    page+='</table><h2>Case review</h2>'+''.join('<article>'+ '<br>'.join(escape(str(k)+': '+str(v)) for k,v in r.items())+'</article>' for r in rows)
    (out/'report.html').write_text(page,encoding='utf8'); print(out/'report.html')
if __name__=='__main__': main()
