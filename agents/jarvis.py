import datetime,json,os,pathlib,urllib.request
TASKS={"SCOUT":"Find 3 credible B2B software opportunities, distinguish hypotheses from evidence, propose cheap validation.","FORGE":"Design a testable MVP for the best candidate including acceptance tests and security.","MERCURY":"Design ethical organic customer discovery experiments; do not contact anyone.","SENTINEL":"Audit proposed opportunities for costs, privacy, unsupported claims and risk."}
def ask(name,task,context):
 key=os.environ["OPENAI_API_KEY"]
 data=json.dumps({"model":os.getenv("OPENAI_MODEL","gpt-4.1-mini"),"instructions":"You are an AI research worker under J.A.R.V.I.S. Do not claim browsing, revenue, customer contact, deployment, or verification you did not actually perform. No financial actions. Identify assumptions, evidence gaps and next steps.","input":f"Agent {name}. Mission: {task}. Earlier agents: {context[:9000]}","max_output_tokens":1200}).encode()
 req=urllib.request.Request("https://api.openai.com/v1/responses",data=data,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
 with urllib.request.urlopen(req,timeout=90) as response: result=json.load(response)
 return "\n".join(p.get("text","") for x in result.get("output",[]) for p in x.get("content",[]) if p.get("type")=="output_text")
def main():
 report={"timestamp":datetime.datetime.now(datetime.timezone.utc).isoformat(),"mode":"live-api","verified_revenue_usd":0,"revenue_status":"No payment processor connected","agents":{}}
 context=""
 for name,task in TASKS.items():
  try:
   answer=ask(name,task,context)
   report["agents"][name]={"status":"completed","mission":task,"report":answer}
   context+=f"\n{name}: {answer[:2200]}"
  except Exception as error: report["agents"][name]={"status":"failed","error":str(error)[:200]}
 pathlib.Path("data").mkdir(exist_ok=True)
 pathlib.Path("data/latest.json").write_text(json.dumps(report,indent=2))
 print({k:v["status"] for k,v in report["agents"].items()})
 if not any(v["status"]=="completed" for v in report["agents"].values()): raise SystemExit("No agents completed. Check API secret and logs.")
if __name__=="__main__": main()
