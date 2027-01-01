"""Conservative TBX 2/3 termbase subset; user-selected, read-only."""
from collections import defaultdict
from dataclasses import dataclass
from xml.etree import ElementTree as ET
from ernesto_xml_security import secure_fromstring
import re
from ernesto_xliff12 import Builder, LIMIT
from ernesto_polarity import normalize

XML_LANG="{http://www.w3.org/XML/1998/namespace}lang"
NS="{urn:iso:std:iso:30042:ed-2}"

def children(node, name):
    return [n for n in node if n.tag in (name, NS+name)]

def parse(data):
    if len(data)>LIMIT:
        raise ValueError("TBX size limit")
    root=secure_fromstring(data)
    if root.tag not in ("martif","tbx",NS+"tbx"):
        raise ValueError("Unsupported TBX root")
    legacy=root.tag=="martif"
    entries=[]
    for text in children(root,"text"):
        for body in children(text,"body"):
            entries.extend(children(body,"termEntry" if legacy else "conceptEntry"))
    if not entries:
        raise ValueError("No TBX entries")
    if len(entries)>5000:
        raise ValueError("Termbase entry limit")
    index=defaultdict(set)
    used=0
    for entry in entries:
        terms=defaultdict(set)
        excluded=defaultdict(set)
        for lang in children(entry,"langSet" if legacy else "langSec"):
            code=lang.get(XML_LANG,"").lower().split("-")[0]
            if code not in {"en","tr","de","fr","it","es"}:
                continue
            for sec in children(lang,"tig" if legacy else "termSec"):
                values=children(sec,"term")
                if len(values)!=1 or len(values[0]):
                    continue
                value=normalize((values[0].text or "").strip(),code)
                if not value or len(value)>200:
                    continue
                statuses=[(n.text or "").strip().lower() for n in sec.iter()
                    if n.get("type","").lower() in {"administrativestatus","termstatus"}]
                # Unknown or deprecated statuses are excluded; no preference is inferred.
                if any(s not in {"preferredterm-admn-sts","admittedterm-admn-sts",
                                  "preferred","admitted"} for s in statuses):
                    excluded[code].add(value)
                else:
                    terms[code].add(value)
        for code, values in excluded.items():
            terms[code].difference_update(values)
        for english in terms.get("en",set()):
            for language in ("tr","de","fr","es","it"):
                if terms.get(language):
                    index[(language,english)].update(terms[language])
                    used+=1
    if not index:
        raise ValueError("No supported bilingual TBX terms")
    if len(index)>5000:
        raise ValueError("Termbase mapping limit")
    return dict(index)


def contains(text, term):
    return bool(re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)",text))


@dataclass
class Finding:
    data: dict
    def to_dict(self):
        return dict(self.data)


class GlossaryPipeline:
    def __init__(self, base, index, domain="software"):
        self.base, self.index, self.domain=base,index,domain
        self.patterns=defaultdict(list)
        for (lang,src),targets in sorted(index.items()):
            self.patterns[lang].append((src,tuple(sorted(targets))))

    def assess(self, segment_id, source, target, language):
        findings=list(self.base.assess(segment_id,source,target,language))
        s,t=normalize(source,"en"),normalize(target,language)
        for term,alternatives in self.patterns[language]:
            if contains(s,term) and not any(contains(t,a) for a in alternatives):
                findings.append(Finding(dict(segment_id=segment_id,source=source,target=target,
                    language=language,domain=self.domain,category="Terminology",
                    subcategory="Inconsistent terminology",detector="tbx_terminology",
                    original_signal="TBX term not matched",
                    evidence=f"Source term {term!r}; accepted surface forms: {', '.join(alternatives)}",
                    risk="unassigned",severity=None,review_required=True,status="candidate")))
        return findings
