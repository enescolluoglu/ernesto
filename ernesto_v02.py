"""Offline English residue triage for ERNESTO v0.1 JSON. Python 3.10+."""
import argparse
import csv
import json
import re
from collections import Counter
from html import escape
from pathlib import Path

TARGETS = ('de', 'fr', 'es', 'it', 'tr')
VERBS = set("""open move submit save close retry select wait keep share delete
cancel confirm download upload send choose reset enter disable enable
click remove press read sign view accept reject update check pay try""".split())
# Exclude cross-language homographs like 'in', 'a', 'die', 'no', 'on' and 'or'.
ENGLISH = VERBS | set("""if the your payment fails failed failure 
again when before after will days hours within has been please password
without account settings files this these for from with request left
only can never ask first rest copying copies automatically reminders
attempts address expires expire you have would could should their
was were rejected renewed renew every new transfer pending ends
administrator administrators continue click link here received try
changes saved successfully is and until next available""".split())
PROTECTED = re.compile(r'https?://\S+|\{[^{}]*\}|<[^>]*>|[\w.+-]+@[\w.-]+')
WORDS = re.compile(r"[^\W\d_]+", re.UNICODE)
DEFAULT = {'orbitdesk', 'paynest', 'novaplan', 'cloudbox'}
COPY = 'Exact copy'
EN = 'Likely English'
PART = 'English command'
CLEAR = 'No added signal'


def classify(source, text, lang, allowed=()):
    """Return one priority-ordered signal and human-readable evidence."""
    if lang not in TARGETS:
        raise ValueError(f'Unsupported target {lang}')
    ignore = DEFAULT | {term.casefold() for term in allowed}

    def tokens(s):
        return [w.casefold() for w in WORDS.findall(PROTECTED.sub(' ', s))
                if w.casefold() not in ignore]

    src, out = tokens(source), tokens(text)
    if not out or not src:
        return CLEAR, ''
    if source.strip() == text.strip():
        return COPY, 'Same text as source'
    clues = [w for w in out if w in ENGLISH]
    if len(set(clues)) >= 3 and len(clues) / len(out) >= 0.60:
        return EN, 'English markers: ' + ', '.join(dict.fromkeys(clues))
    if len(out) >= 2 and src[0] in VERBS and src[0] == out[0]:
        return PART, 'Same opening verb: ' + out[0]
    return CLEAR, ''


def audit(data, allowed=()):
    if not isinstance(data, list) or not data:
        raise ValueError('Expected a non-empty array of ERNESTO records')
    for n, item in enumerate(data, 1):
        if not isinstance(item, dict) or 'error' in item:
            raise ValueError(f'Incomplete record {n}')
        s, t, lang = (item[k] for k in ('source', 'after', 'lang'))
        if not all(isinstance(v, str) and v.strip() for v in (s, t, lang)):
            raise ValueError(f'Missing source, target or language in record {n}')
        flags = item['after_flags']
        if not isinstance(flags, list) or not all(isinstance(f, str) for f in flags):
            raise ValueError(f'Invalid flags in record {n}')
        signal, evidence = classify(s, t, lang, allowed)
        new = signal != CLEAR and not flags
        status = 'Added' if new else ('Prior' if flags else 'Unflagged')
        yield dict(id=n, target=lang.upper(), source=s, revised=t,
                   original_flags=' | '.join(flags), signal=signal,
                   evidence=evidence, status=status)


def render(rows):
    old = sum(x['status'] == 'Prior' for x in rows)
    added = sum(x['status'] == 'Added' for x in rows)
    page = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ERNESTO · English residue audit</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1000px;padding:4vw;background:#f5f4ed;color:#163639;font:16px/1.55 system-ui}
header{padding:5%;border-radius:18px;color:white;background:#123c40}
small{font:bold 12px monospace;letter-spacing:.06em}header small{color:#95ead1}
h1{font:clamp(32px,5vw,54px)/1.05 Georgia;margin:20px 0}
h2{margin-top:32px}section,details{border-radius:12px;background:white;padding:16px;margin:10px 0}
table{width:100%;text-align:left;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{padding:6px;border-bottom:1px solid #dce6df}
i{display:inline-block;background:#16856f;height:10px;border-radius:4px}
b{color:#006858}p{margin:5px 0 12px}article{border-top:1px solid #dae1dc;padding:14px 0;overflow-wrap:anywhere}
summary{cursor:pointer}mark{background:#ffe4ad;color:#603e07;padding:3px 6px;border-radius:4px}
@media(max-width:600px){i{display:none}th,td{padding:4px;font-size:13px}section{padding:12px}}
</style><header><small>ERNESTO &nbsp; / &nbsp; 0.2 &nbsp; · &nbsp; EN → DE FR ES IT TR</small>""",
            f'<h1>{added} additional cases to review</h1>',
            f'{len(rows)} revised messages · {old} previously flagged · {old+added} now flagged</header>',
            '<p>Flags indicate review workload. Unflagged messages can still contain errors. No translation was changed.</p>',
            '<section><table><tr><th>Target</th><th>Rows</th><th>Prior</th><th>Added</th><th>Total flagged</th></tr>']
    for l in TARGETS:
        subset = [x for x in rows if x['target'] == l.upper()]
        if not subset:
            continue
        c = Counter(x['status'] for x in subset)
        k = c['Added'] + c['Prior']
        page.append(f"<tr><td>{l.upper()}</td><td>{len(subset)}</td><td>{c['Prior']}</td>"
                    f"<td>{c['Added']}</td><td>{k} <i style='width:{k/len(subset)*65:.1f}%'></i></td></tr>")
    page.append('</table></section><h2>Review queue</h2>')
    for status, label in [('Added', 'New candidates'), ('Prior', 'Previously flagged'),
                          ('Unflagged', 'No rule fired')]:
        group = [x for x in rows if x['status'] == status]
        page.append('<details'+(' open' if status == 'Added' else '')+
                    f'><summary>{label} · {len(group)}</summary>')
        for x in group:
            reason = ' · '.join(filter(None, [x['original_flags'], x['evidence']]))
            a = {k: escape(str(v)) for k,v in x.items()}
            page.append(f"""<article><small>#{a['id']} · {a['target']}</small>
<mark>{a['signal']}</mark><p>{a['source']}<br><b>{a['revised']}</b></p>{escape(reason)}</article>""")
        page.append('</details>')
    return ''.join(page)+"""<h2>Scope</h2>Original alerts use after_flags. Added alerts check English word density or a repeated opening command. Review shared words and product terms manually. The rules cannot verify meaning, detect every mixed sentence or identify arbitrary languages. Pilot rules were developed with these examples. Use unseen data for evaluation.</html>"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument('results', type=Path)
    p.add_argument('--allow', action='append', default=[], help='Single protected word, repeatable')
    args = p.parse_args()
    try:
        rows = list(audit(json.loads(args.results.read_text(encoding='utf-8')), args.allow))
        folder = args.results.parent / 'audit_v02'
        folder.mkdir(exist_ok=True)
        with (folder / 'review.csv').open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0])+['human_label','notes'])
            writer.writeheader()
            for row in rows:
                writer.writerow({k: ("'" + v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
                                 for k,v in row.items()})
        path = folder / 'report.html'
        path.write_text(render(rows), encoding='utf-8')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.error(str(exc))
    print(len(rows), 'rows |', sum(x['status']=='Added' for x in rows),'additional review candidates')
    print(path.resolve())


if __name__ == '__main__':
    main()
