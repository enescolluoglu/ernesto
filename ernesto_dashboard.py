"""ERNESTO — Offline explainable HTML quality report."""

import argparse
import json

from pathlib import Path
from html import escape
from ernesto_review import fingerprint


def safe(value):
    return escape(str(value), quote=True)


def render_dashboard(report, session=None):

    if session is not None:
        if session["report_id"] != fingerprint(report):
            raise ValueError("Review report mismatch")

    summary = report["review_summary"]

    decisions = (
        session["decisions"] if session else {}
    )

    cards = [
        ("Segments", report["segments"]),
        ("Raw candidates", summary["raw_candidates"]),
        ("Unique candidates", summary["unique_candidates"]),
        ("Review groups", summary["review_groups"])
    ]

    if session:
        for status in (
            "confirmed", "rejected",
            "deferred", "pending"
        ):
            cards.append((
                status.title(),
                session["summary"][status]
            ))

    metrics = "".join(
        f'<div class="metric"><small>{safe(label)}</small>'
        f'<strong>{safe(value)}</strong></div>'
        for label, value in cards
    )

    rows = []

    for group in report["review_groups"]:

        for finding in group["findings"]:

            finding_id = fingerprint(finding)

            decision = decisions.get(finding_id, {})

            proposal = finding.get(
                "severity_proposal", {}
            )

            status = decision.get("decision", "pending")

            severity = (
                decision.get("severity")
                or "Unassigned"
            )

            rows.append(f"""
            <article data-status="{safe(status)}">
                <div class="meta">
                    {safe(finding["segment_id"])}
                    | EN - {safe(finding["language"].upper())}
                    | {safe(finding["domain"])}
                </div>

                <h3>{safe(finding["original_signal"])}</h3>

                <div class="columns">
                    <section>
                        <small>Source</small>
                        <p>{safe(finding["source"])}</p>
                    </section>
                    <section>
                        <small>Target</small>
                        <p>{safe(finding["target"])}</p>
                    </section>
                </div>

                <p><b>Category:</b>
                    {safe(finding["category"])} /
                    {safe(finding["subcategory"])}</p>

                <p><b>Detector:</b>
                    {safe(finding["detector"])}</p>

                <p><b>Evidence:</b>
                    {safe(finding["evidence"])}</p>

                <p><b>Proposed severity:</b>
                    {safe(proposal.get("severity")
                          or "Unassigned")}</p>

                <p>{safe(proposal.get("reason", ""))}</p>

                <p><b>Review status:</b>
                    {safe(status)}</p>

                <p><b>Human severity:</b>
                    {safe(severity)}</p>

                <p><b>Reviewer:</b>
                    {safe(decision.get("reviewer", "-"))}</p>

                <p><b>Review rationale:</b>
                    {safe(decision.get("reason", "-"))}</p>

                <small>Finding ID:
                    {safe(finding_id)}</small>
            </article>
            """)

    findings = "".join(rows)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport"
      content="width=device-width, initial-scale=1">
<title>ERNESTO | Quality Intelligence</title>

<style>
* {{box-sizing:border-box}}
body {{
    margin:0;
    background:#0b1220;
    color:#e2e8f0;
    font-family:system-ui,sans-serif;
    line-height:1.6;
}}
main {{
    max-width:1200px;
    margin:auto;
    padding:32px;
}}
header {{
    border-bottom:1px solid #334155;
    padding-bottom:24px;
}}
h1 {{
    font-size:42px;
    letter-spacing:5px;
    margin:0;
}}
.brand {{color:#5eead4}}
small {{color:#94a3b8;overflow-wrap:anywhere}}
.metrics {{
    display:grid;
    grid-template-columns:
        repeat(auto-fit,minmax(150px,1fr));
    gap:16px;
    margin:28px 0;
}}
.metric,article {{
    background:#152033;
    border:1px solid #263449;
    border-radius:12px;
    padding:20px;
}}
.metric strong {{
    display:block;
    font-size:32px;
    color:#5eead4;
}}
article {{
    margin-bottom:18px;
    overflow-wrap:anywhere;
}}
.columns {{
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:16px;
}}
section {{
    background:#0b1220;
    border-radius:8px;
    padding:16px;
    white-space:pre-wrap;
}}
.meta {{
    color:#5eead4;
    font-size:13px;
}}
select {{
    background:#152033;
    color:#e2e8f0;
    padding:10px;
    border:1px solid #334155;
    border-radius:6px;
}}
footer {{
    text-align:center;
    padding:30px;
    color:#94a3b8;
}}
@media(max-width:650px) {{
    .columns {{grid-template-columns:1fr}}
    main {{padding:16px}}
}}
</style>
</head>

<body>
<main>
<header>
    <h1>ERNESTO</h1>
    <div class="brand">
        Language Engineering &amp;
        Translation Intelligence
    </div>
    <small>v0.6-dev | Offline quality report</small>
</header>

<div class="metrics">{metrics}</div>

<p>
    Automated findings are candidates,
    not verified translation errors.
    Human review is required.
</p>

<h2>Quality findings</h2>

<label for="filter">Review status:</label>

<select id="filter">
    <option value="all">All findings</option>
    <option value="pending">Pending</option>
    <option value="confirmed">Confirmed</option>
    <option value="rejected">Rejected</option>
    <option value="deferred">Deferred</option>
</select>

<div id="findings">{findings}</div>

<footer>
    Technology for Language. Language for Humanity.
    <br>ERNESTO | MIT License
</footer>
</main>

<script>
document.getElementById("filter")
.addEventListener("change", function() {{
    document.querySelectorAll("article")
    .forEach(function(article) {{
        article.hidden = (
            this.value !== "all" &&
            article.dataset.status !== this.value
        );
    }}, this);
}});
</script>
</body>
</html>"""


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("report", type=Path)
    parser.add_argument("--session", type=Path)

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("audit_dashboard/report.html")
    )

    args = parser.parse_args()

    report = json.loads(
        args.report.read_text(encoding="utf-8")
    )

    session = None

    if args.session:
        from ernesto_persistence import load_session

        session = load_session(
            report, args.session
        ).export()

    html = render_dashboard(report, session)

    args.output.parent.mkdir(
        parents=True, exist_ok=True
    )

    with args.output.open(
        "x", encoding="utf-8"
    ) as file:
        file.write(html)

    print("ERNESTO DASHBOARD CREATED")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
