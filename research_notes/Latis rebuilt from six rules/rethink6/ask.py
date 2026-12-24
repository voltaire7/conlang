"""Isolated headless passes. Every pass is logged with its price."""
import json, subprocess, sys, time, base64, hashlib
from pathlib import Path
HERE=Path(__file__).parent; LOG=HERE/'passes.jsonl'
O,S='model-O','model-S'
def ask(label,model,text,system,images=(),tries=2):
    f=HERE/'out'/(label+'.json')
    if f.exists(): return json.loads(f.read_text())['result']
    (HERE/'out'/(label+'.prompt.txt')).write_text(system+'\n\n=====\n\n'+text)
    for k in range(tries):
        cmd=['claude','-p','--model',model,'--tools','','--system-prompt',system,'--no-session-persistence','--setting-sources','']
        if images:
            c=[]
            for p in images: c+=[{'type':'image','source':{'type':'base64','media_type':'image/png','data':base64.b64encode(Path(p).read_bytes()).decode()}}]
            inp=json.dumps({'type':'user','message':{'role':'user','content':c+[{'type':'text','text':text}]}})+'\n'
            cmd+=['--input-format','stream-json','--output-format','stream-json','--verbose']
        else: inp=text; cmd+=['--output-format','json']
        t=time.time(); r=subprocess.run(cmd,input=inp,capture_output=True,text=True,cwd=HERE/'empty',timeout=590); d=None
        try: d=json.loads(r.stdout.strip().splitlines()[-1] if images else r.stdout)
        except Exception: pass
        if isinstance(d,list): d=d[-1]
        ok=bool(d) and not d.get('is_error') and d.get('result')
        with open(LOG,'a') as g: g.write(json.dumps(dict(label=label,model=model,ok=ok and True or False,cost=(d or {}).get('total_cost_usd'),out=((d or {}).get('usage') or {}).get('output_tokens'),sec=round(time.time()-t),err='' if ok else (r.stdout[-300:]+r.stderr[-300:])))+'\n')
        if ok: f.write_text(json.dumps(dict(label=label,model=model,result=d['result'],cost=d.get('total_cost_usd'),models=list((d.get('modelUsage') or {}))),indent=1)); return d['result']
    print('FAILED',label,file=sys.stderr); return ''
