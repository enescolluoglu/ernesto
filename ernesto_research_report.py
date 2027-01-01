"""Generate a concise aggregate-only research report from observed results."""
def write_report(path,data):
    def fmt(n):
        return "N/A" if n is None else f"{n:.4f}" if isinstance(n,float) else str(n)
    def table(rows):
        fields=["n","TP","TN","FP","FN","precision","recall","f1","accuracy","false_alerts_per_100_clean"]
        yield "| Method | "+" | ".join(fields)+" |"
        yield "|---|"+"---|"*len(fields)
        for name,m in rows.items():
            yield "| "+name+" | "+" | ".join(fmt(m[k]) for k in fields)+" |"
    manifest=data["manifest"]
    lines=["# ERNESTO — Academic evaluation results",
        "", "## Status", "",
        "Exploratory evaluation of review-candidate detection, not a validated measure of translation quality.",
        "Synthetic challenge labels are provisional and authored for this experiment. Expert adjudication remains pending.",
        "Anchor: Sinitsyna & Savenkov (2024), AMTA presentation, https://aclanthology.org/2024.amta-presentations.12/.",
        "This is an adaptation, not a replication of their LLM-based LQA experiment.",
        "", "## Experiment", "",
        f"- Calibration size: {manifest['calibration_records']}",
        f"- Challenge size: {manifest['challenge_records']}",
        f"- Shipped threshold: {manifest['shipped_threshold']}",
        f"- Calibration-selected threshold: {manifest['research_threshold']} (research only)",
        "- Disjoint template families; synthetic observations are not independent natural-language samples.",
        "- Source code/config hashes and package versions: manifest.json.",
        "", "## Held-out synthetic challenge", ""]
    lines+=list(table(data["challenge"]["overall"]))
    for dimension in ("by_language","by_category"):
        lines+=["", "### "+dimension.replace("_"," ").title(),""]
        lines+=list(table({k:v["hybrid_fixed"] for k,v in data["challenge"][dimension].items()}))
    lines+=["", "## External WMT2020 MQM", "", "Status: "+data["external"]["status"]]
    if data["external"]["status"]=="completed":
        lines+=["","Preselected English–German expert-consensus subset; does not validate other languages, all domains or population prevalence.",""]
        lines+=list(table(data["external"]["summary"]["overall"]))
    else:
        lines+=["","No external metrics can be claimed."]
    lines+=["","## Repair safety",""]
    lines += [f"- {k}: {v}" for k,v in data["repair"].items()]
    lines+=["","Exact-reference match is descriptive; nonmatching proposals require expert evaluation.",
        "", "## Limitations and ethical interpretation", "",
        "- Binary candidate flags are not confirmed MQM errors or calibrated severity.",
        "- Synthetic families, paired examples and shared sources create dependence; no significance claim.",
        "- Similarity is not COMET or a correctness probability; high similarity can coexist with severe mistranslation.",
        "- External sample is selected for unanimous binary labels, with artificial class caps and unknown model pretraining overlap.",
        "- Workload indicators estimate alert burden, not time saved; translator-led review must validate actual effort.",
        "- Do not generalize to production safety, medical/legal translation or worker performance.",
        "- Do not distribute raw external data or private review records without permission.",
        "- Resolve model revision and conduct independent human annotation before final academic publication.",
        ""]
    with path.open("x",encoding="utf-8") as f:f.write("\n".join(lines))
