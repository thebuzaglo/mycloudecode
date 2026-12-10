"""Fetch product pages for selected dishes via Jina. usage: fetchlabels.py WORKDIR fwd|rev  (WORKDIR has cat.json, sel.json)"""
import json,subprocess,time,os,sys,urllib.parse
W=sys.argv[1]; sel=json.load(open(f'{W}/sel.json')); cat={o['title']:o for o in json.load(open(f'{W}/cat.json'))}
bad=[t for t in sel if t not in cat or not cat[t]['available']]
if bad: print("UNAVAILABLE",bad); sys.exit(1)
os.makedirs(f'{W}/pages',exist_ok=True); todo=[cat[t] for t in sel][::(-1 if sys.argv[2]=='rev' else 1)]
for rnd in range(3):
    left=[]
    for o in todo:
        fn=f"{W}/pages/{o['vid']}.html"
        if os.path.exists(fn) and os.path.getsize(fn)>100000: continue
        t=urllib.parse.quote("https://promealfood.com/products/"+urllib.parse.unquote(o['handle']),safe='')
        subprocess.run(["curl","-s","--max-time","120","-H","x-respond-with: html",f"https://r.jina.ai/{t}","-o",fn])
        if os.path.getsize(fn)<100000: left.append(o)
        time.sleep(6)
    todo=left
    if not todo: break
print("DONE",[o['title'] for o in todo])
