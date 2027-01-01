"""Conservative offline repair proposals with structural regression checks."""
import argparse, csv, json, re
from collections import Counter
from pathlib import Path
from html import escape
from ernesto_v03 import audit, detect
from ernesto_v02 import classify, PROTECTED, CLEAR, DEFAULT

# Narrow, explicitly scoped replacements; no general-purpose translation.
RULES = {
 'de': [(r'\bneu gestartet\b','erneuert'), (r'\binnerhalb von (\d+ Minuten)\b',r'in \1')],
 'tr': [(r'\byeniden başlatılacaktır\b','yenilenecektir')],
 'fr': [], 'es': [], 'it': []}

def signature(text):
    return (Counter(PROTECTED.findall(text)), Counter(re.findall(r'\d+(?:[.,]\d+)*', PROTECTED.sub(' ',text))), Counter(w.casefold() for w in re.findall(r'[^\W\d_]+',text) if w.casefold() in DEFAULT))

def signals(source, target, lang, domain):
    result = {h['category'] for h in detect(source,target,lang,domain)}
    flag,_ = classify(source,target,lang)
    if flag != CLEAR: result.add(flag)
    return result

def validate(source, original, candidate, lang, domain):
    if not candidate.strip() or candidate == original: return False, 'Empty or unchanged proposal'
    if signature(source) != signature(candidate) or signature(original) != signature(candidate): return False, 'Protected content or numeric regression'
    before, after = (signals(source,t,lang,domain) for t in (original,candidate))
    if after - before: return False, 'New QA signal'
    if not before - after: return False, 'No QA improvement'
    return True, 'Known checks passed; human approval required'

def propose(source,target,lang,domain):
    if domain != 'software': return target
    categories = signals(source,target,lang,domain)
    result=target
    if 'Semantic mismatch' in categories and lang in ('de','tr'):
        pattern,replacement=RULES[lang][0]; result=re.sub(pattern,replacement,result,flags=re.I)
    if 'Temporal semantics' in categories and lang=='de':
        pattern,replacement=RULES[lang][1]; result=re.sub(pattern,replacement,result,flags=re.I)
    return result

def repair(data,domain='unknown'):
    for item,row in zip(data,audit(data,domain)):
        s,t,l,d=item['source'],item['after'],item['lang'],row['domain']
        candidate=propose(s,t,l,d) if row['v03_status']!='Unflagged' else t
        ok,reason=validate(s,t,candidate,l,d) if candidate!=t else (False,'No supported repair rule')
        status='Proposed' if ok else 'Rolled back' if candidate!=t else 'Manual review' if row['v03_status']!='Unflagged' else 'Unflagged'
        yield dict(row,proposal=candidate if candidate!=t else '',repair_status=status,validation=reason,remaining_signals=' | '.join(sorted(signals(s,candidate if ok else t,l,d))),final_translation=t)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('results',type=Path); p.add_argument('--domain',choices=['unknown','software','legal','medical'],default='unknown'); a=p.parse_args()
    rows=list(repair(json.loads(a.results.read_text(encoding='utf8')),a.domain)); folder=a.results.parent/'audit_v04'; folder.mkdir(exist_ok=True)
    with (folder/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])+['human_label','notes']); w.writeheader()
        for r in rows: w.writerow({k: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for k,v in r.items()})
    (folder/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
    counts=Counter(r['repair_status'] for r in rows)
    summary=f'{len(rows)} rows | {counts["Proposed"]} validated proposals | {counts["Rolled back"]} rolled back | {counts["Manual review"]} manual review'
    page=['<!doctype html><meta charset="utf-8"><title>ERNESTO v0.4</title><style>body{font:16px system-ui;max-width:900px;margin:40px auto;padding:16px}article{border:1px solid #aaa;padding:16px;margin:12px 0;border-radius:8px}dt{font-weight:bold}dd{margin:0 0 10px}</style><h1>ERNESTO v0.4 — Selective repair</h1>',f'<p>{summary}</p><p>Proposals only. Original translations preserved. Known checks are not proof of semantic correctness.</p>']
    for r in rows:
        if r['repair_status']=='Unflagged': continue
        page.append('<article><dl>'+''.join(f'<dt>{escape(k)}</dt><dd>{escape(str(r[k]))}</dd>' for k in ('id','target','source','revised','proposal','repair_status','validation','remaining_signals'))+'</dl></article>')
    (folder/'report.html').write_text(''.join(page),encoding='utf8'); print(summary); print(folder/'report.html')
if __name__=='__main__': main()
