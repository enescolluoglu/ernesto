"""Read-only keyed JSON and UTF-8 gettext PO subset."""
import json
import re
from ernesto_xliff12 import LIMIT


def duplicate_keys(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError("Duplicate JSON key")
        result[k]=v
    return result


def flatten(data):
    if len(data)>LIMIT:
        raise ValueError("Input size limit")
    obj=json.loads(data.decode("utf-8-sig"),object_pairs_hook=duplicate_keys)
    if not isinstance(obj,dict):
        raise ValueError("Expected JSON object")
    result={}
    def walk(node,prefix,depth):
        if depth>32:
            raise ValueError("JSON depth limit")
        if isinstance(node,str):
            result[prefix]=node
        elif isinstance(node,dict):
            if not node and prefix:
                raise ValueError("Empty nested JSON object unsupported")
            for k,v in node.items():
                walk(v,prefix+"/"+k.replace("~","~0").replace("/","~1"),depth+1)
        else:
            raise ValueError("Only nested objects and strings supported")
    walk(obj,"",0)
    return result


def row(sid,source,target,language,**metadata):
    status="pending"
    if source is None:
        status="extra_target"
    elif not source.strip():
        status="manual_review"
    elif target is None or not target.strip():
        status="missing_target"
    elif max(len(source),len(target))>5000:
        status="over_length"
    return dict(segment_id=sid,source=source,target=target,language=language,
                status=status,issues=[],**metadata)


def parse_json(source,target,language):
    left,right=flatten(source),flatten(target)
    return [row(f"JSON-{i:05d}",left.get(key),right.get(key),language,key=key)
            for i,key in enumerate(sorted(left.keys()|right.keys()),1)]


def parse_po(data,language):
    if len(data)>LIMIT:
        raise ValueError("Input size limit")
    # This subset accepts standard quoted strings with JSON-compatible escapes.
    # Other gettext escapes and unsupported active directives fail explicitly.
    text=data.decode("utf-8-sig")
    blocks=re.split(r"\n[ \t]*\n",text.replace("\r\n","\n"))
    result=[]
    seen=set()
    header_seen=False
    for block in blocks:
        vals={}
        flags=set()
        current=None
        obsolete=False
        for raw in block.splitlines():
            line=raw.strip()
            if not line:
                continue
            if line.startswith("#~"):
                obsolete=True
                continue
            if line.startswith("#,"):
                flags.update(x.strip() for x in line[2:].split(","))
                continue
            if line.startswith("#"):
                continue
            m=re.fullmatch(r'(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s+(".*")',line)
            if m:
                current=m.group(1)
                if current in vals:
                    raise ValueError("Duplicate PO directive or missing blank separator")
                vals[current]=json.loads(m.group(2))
            elif line.startswith('"') and current:
                vals[current]+=json.loads(line)
            else:
                raise ValueError("Unsupported PO syntax")
        if obsolete:
            if vals:
                raise ValueError("Mixed obsolete and active block")
            continue
        if not vals:
            continue
        if "msgid" not in vals:
            raise ValueError("Missing msgid")
        source=vals["msgid"]
        context=vals.get("msgctxt")
        if source=="" and context is None:
            if header_seen or "msgstr" not in vals:
                raise ValueError("Invalid PO header")
            header_seen=True
            for line in vals["msgstr"].splitlines():
                if line.lower().startswith("language:"):
                    declared=line.split(":",1)[1].strip().replace("_","-").lower()
                    if declared and declared.split("-")[0]!=language:
                        raise ValueError("PO language does not match selected language")
            continue
        key=(context,source)
        if key in seen:
            raise ValueError("Duplicate PO message/context")
        seen.add(key)
        plural="msgid_plural" in vals or any(k.startswith("msgstr[") for k in vals)
        if not plural and "msgstr" not in vals:
            raise ValueError("Missing msgstr")
        r=row(f"PO-{len(result)+1:05d}",source,vals.get("msgstr"),language,
              context=context,flags=sorted(flags))
        if plural:
            r.update(status="unsupported_plural",plural_source=vals.get("msgid_plural"),
                     plural_targets={k:v for k,v in vals.items() if k.startswith("msgstr[")})
        elif "fuzzy" in flags:
            r["status"]="fuzzy_review"
        result.append(r)
    if not result:
        raise ValueError("No active PO messages")
    return result
