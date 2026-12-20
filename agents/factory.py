"""JARVIS autonomous artifact factory. Safe, deterministic, no network or spending."""
import datetime
import html
import json
import pathlib
import re
import unittest
from urllib.parse import quote

ROOT = pathlib.Path("data")
OUT = pathlib.Path("products")
def clean(value, maximum=120):
    return re.sub(r"\\s+", " ", str(value or "")).strip()[:maximum]
def read_json(path, fallback):
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError): return fallback
def generate():
    latest = read_json(ROOT / "latest.json", {})
    history = read_json(ROOT / "factory.json", {"iterations": 0, "backlog": [], "artifacts": []})
    history["iterations"] += 1
    iteration = history["iterations"]
    # Every run creates a new, locally verifiable deliverable from the research ledger.
    agents = latest.get("agents", {})
    source_sections = []
    cycle = latest.get("cycle")
    for name, agent in agents.items():
        if agent.get("last_reported_cycle") == cycle and agent.get("status") == "completed":
            source_sections.append(f"{name} · cycle {cycle}\n{agent.get('report', '')}")
    evidence = read_json(pathlib.Path("agents/market_evidence.json"), {})
    market_summary = ["Independently reviewed alternatives (not customer validation):"]
    for candidate in evidence.get("candidates", []):
        market_summary.append(f"{candidate.get('id')}: {candidate.get('decision')} - {candidate.get('reason')}")
        for entry in candidate.get("sources", []):
            market_summary.append(f"  {entry.get('observed')} | {entry.get('url')}")
    source = "\n".join(market_summary)+"\n\n"+("\n\n".join(source_sections) or "No completed assignments in this cycle. No progress claimed.")
    title = "JARVIS Product Research Brief"
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    # HTML output is always escaped. No generated scripts or arbitrary code are executed.
    body = html.escape(source[:12000])
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>body{{background:#07152b;color:#e6f2ff;font:16px/1.6 system-ui;margin:0;padding:3rem max(1rem,calc((100vw - 780px)/2))}}h1{{color:#7dd3fc}}article{{white-space:pre-wrap;border:1px solid #285079;border-radius:12px;padding:1.5rem;background:#0c2140}}small{{color:#b2c9de}}</style>
<h1>{title}</h1><small>Iteration {iteration} · {html.escape(timestamp)} · Draft, unvalidated research</small>
<p>This is a research artifact, not a launched product or evidence of revenue.</p><article>{body}</article></html>"""
    OUT.mkdir(exist_ok=True)
    path = OUT / "research-brief.html"
    path.write_text(doc, encoding="utf-8")
    history["artifacts"] = [{"path":str(path),"type":"html","status":"generated_draft_markup_checked","iteration":iteration,"timestamp":timestamp}]
    history["backlog"] = [
      {"id":"validate-demand","task":"Collect independent, cited evidence for buyer demand","status":"competitor_evidence_recorded_buyer_validation_pending"},
      {"id":"prototype","task":"Prototype only a differentiated, low-risk scope; record actual tests and stop criteria","status":"not_started"},
      {"id":"commercial-launch","task":"Launch only with approved payment, privacy and business controls","status":"requires_owner_approval"}
    ]
    history["last_run"]=timestamp
    ROOT.mkdir(exist_ok=True)
    (ROOT/"factory.json").write_text(json.dumps(history,indent=2),encoding="utf-8")
    return path
class FactoryTests(unittest.TestCase):
    def test_escape(self):
        self.assertEqual(html.escape("<script>"), "&lt;script&gt;")
    def test_output(self):
        self.assertTrue((OUT/"research-brief.html").is_file())
        text=(OUT/"research-brief.html").read_text()
        self.assertIn("Draft, unvalidated research",text)
        self.assertNotIn("<script",text)
        self.assertIn("Independently reviewed alternatives",text)
if __name__=="__main__":
    p=generate()
    print("Generated",p)
    unittest.main()
