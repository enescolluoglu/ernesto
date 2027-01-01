"""Offline, rule-based semantic review candidates; not a semantic verifier."""
import argparse, csv, json, re
from pathlib import Path
from html import escape
from collections import Counter
from ernesto_v02 import audit as audit_v02, PROTECTED

LEGAL = dict(de=r'\bprozess\b', fr=r'\bprocès\b', es=r'\bjuicio\b', it=r'\bprocesso\b', tr=r'\b(?:dava|duruşma)\b')
RESTART = dict(de=r'\bneu\s+gestartet\b|\bneustart\w*', fr=r'\bredémarr\w*', es=r'\breinici\w*', it=r'\briavvi\w*', tr=r'\byeniden\s+başlat\w*')
WITHIN = dict(de=r'\binnerhalb\b', fr=r'\bdans un délai de\b', es=r'\bdentro de\b', it=r'\bentro\b', tr=r'\biçinde\b|\biçerisinde\b')

def detect(source, target, lang, domain='unknown'):
    s, t = (PROTECTED.sub(' ', x).casefold() for x in (source, target))
    hits=[]
    def add(category, risk, evidence):
        hits.append(dict(category=category,risk=risk,evidence=evidence))
    if re.search(r'\btrial\b',s) and re.search(LEGAL[lang],t) and domain in ('software','unknown') and not re.search(r'\b(court|judge|jury|criminal|legal)\b',s):
        add('Terminology ambiguity','medium','Legal sense of trial; verify intended domain ('+domain+').')
    if re.search(r'\brenew(?:s|ed|al|ing)?\b',s) and re.search(RESTART[lang],t):
        add('Semantic mismatch','high','Renew rendered as restart; verify intended operation.')
    if re.search(r'\bin\s+\d+\s+(?:minutes?|hours?|days?)\b',s) and not re.search(r'\b(?:within|deadline)\b',s) and re.search(WITHIN[lang],t):
        add('Temporal semantics','high','Delayed event may have become a time window.')
    if re.search(r'\bupgrade\b',s) and re.search(r'\bupgrade\b',t) and lang in ('de','fr','es','it','tr'):
        add('Mixed language','medium','Unchanged upgrade token; verify approved borrowing or UI label.')
    return hits

def audit(data, domain='unknown'):
    for item, row in zip(data,audit_v02(data)):
        context=item.get('domain',domain)
        hits=detect(item['source'],item['after'],item['lang'],context)
        row.update(domain=context,semantic_categories=' | '.join(h['category'] for h in hits),semantic_evidence=' | '.join(h['evidence'] for h in hits),risk='high' if any(h['risk']=='high' for h in hits) else 'medium' if hits else '',v03_status='Added' if hits and row['status']=='Unflagged' else row['status'])
        yield row

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('results',type=Path); p.add_argument('--domain',choices=['unknown','software','legal','medical'],default='unknown'); a=p.parse_args()
    rows=list(audit(json.loads(a.results.read_text(encoding='utf8')),a.domain))
    folder=a.results.parent/'audit_v03'; folder.mkdir(exist_ok=True)
    with (folder/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])+['human_label','notes']); w.writeheader()
        for r in rows: w.writerow({k: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for k,v in r.items()})
    counts=Counter(r['v03_status'] for r in rows); new=sum(r['status']=='Unflagged' and r['v03_status']=='Added' for r in rows)
    page=['<!doctype html><meta charset="utf-8"><title>ERNESTO v0.3</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;padding:16px}article{border:1px solid #aaa;padding:16px;margin:12px 0;border-radius:8px}small{color:#555}</style><h1>ERNESTO v0.3 — Semantic QA</h1>',f'<p>{len(rows)} rows · {new} new semantic review candidates · {counts["Prior"]+counts["Added"]} total flagged</p><p>Rule-based candidates, not confirmed errors. No translations changed. Pilot is development data.</p>']
    for r in rows:
        if r['v03_status']=='Unflagged': continue
        page.append('<article>'+ '<br>'.join(escape(str(r[k])) for k in ('id','target','source','revised','original_flags','evidence','semantic_categories','semantic_evidence','risk'))+'</article>')
    (folder/'report.html').write_text(''.join(page),encoding='utf8')
    print(f'{len(rows)} rows | {new} new semantic review candidates | {counts["Prior"]+counts["Added"]} total flagged'); print(folder/'report.html')
if __name__=='__main__': main()
