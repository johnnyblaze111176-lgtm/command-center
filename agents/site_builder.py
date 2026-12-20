"""Self-maintaining JARVIS status UI: deterministic, data-driven, safe to publish."""
import datetime, html, json, pathlib, shutil
ROOT=pathlib.Path("data"); SITE=pathlib.Path("site")
def run():
    latest=json.loads((ROOT/"latest.json").read_text(encoding="utf-8"))
    factory=json.loads((ROOT/"factory.json").read_text(encoding="utf-8")) if (ROOT/"factory.json").exists() else {}
    agents=latest.get("agents",{})
    cards=[]
    for name,agent in agents.items():
        status=agent.get("status","unknown")
        report=agent.get("report","No output recorded")
        cards.append("<section><h2>"+html.escape(name)+"</h2><p>Status: "+html.escape(status)+"</p><details><summary>Inspect latest report</summary><pre>"+html.escape(report[:10000])+"</pre></details></section>")
    date=html.escape(latest.get("timestamp","unknown"))
    iterations=int(factory.get("iterations",0))
    content='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>J.A.R.V.I.S. Live Operations</title><style>body{margin:auto;max-width:1100px;padding:2rem;background:#07162b;color:#eaf6ff;font:16px/1.5 system-ui}header{border-bottom:1px solid #3c6e9d;margin-bottom:2rem}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:1rem}section{border:1px solid #326293;border-radius:14px;padding:1rem;background:#102644}pre{white-space:pre-wrap;overflow-wrap:anywhere}summary{cursor:pointer;color:#8bd7ff}small{color:#c2d6ed}</style><header><h1>J.A.R.V.I.S. · Live Operations</h1><p>Actual recorded research, not continuous live execution</p><small>Last report: '''+date+''' · Artifact iterations: '''+str(iterations)+''' · Verified revenue: $0 (no processor connected)</small></header><main>'''+''.join(cards)+'''</main><footer><p>Research output is unverified until independently checked. No payments or launches are performed by this dashboard.</p></footer></html>'''
    SITE.mkdir(exist_ok=True)
    (SITE/"status.html").write_text(content,encoding="utf-8")
    assert "J.A.R.V.I.S." in content and "<main>" in content
    assert (SITE/"index.html").is_file(), "Mission theater missing; refusing to overwrite"
    (SITE/"data").mkdir(exist_ok=True)
    for name in ("latest.json", "events.json", "budget.json", "factory.json"):
        if (ROOT/name).is_file():
            shutil.copyfile(ROOT/name, SITE/"data"/name)
    if pathlib.Path("products/research-brief.html").is_file():
        shutil.copyfile("products/research-brief.html", SITE/"research-brief.html")
    print("Built site/status.html from real recorded reports")
if __name__=="__main__":run()
