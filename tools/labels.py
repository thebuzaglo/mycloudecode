"""Parse nutrition labels from fetched product pages. usage: labels.py WORKDIR -> WORKDIR/labels.json"""
import re,html,json,sys
W=sys.argv[1]; sel=json.load(open(f'{W}/sel.json')); cat={o['title']:o for o in json.load(open(f'{W}/cat.json'))}
NAMES={'kcal':r'(?:קלוריות|אנרגיה)','f':r'(?:סך השומנים|שומנים|שומן)','c':r'(?:סך הפחמימות|פחמימות)','p':r'(?:חלבונים|חלבון)'}
nums=lambda s:[float(x) for x in re.findall(r'\d+(?:\.\d+)?',s)]
out={}
for t in sel:
    o=cat[t]; raw=html.unescape(open(f"{W}/pages/{o['vid']}.html",encoding='utf-8',errors='replace').read())
    i=raw.find('תווית מזון'); j=raw.find('מצרכים',i); seg=raw[i:j if j>i else i+3000] if i>=0 else ''
    txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' | ',seg)); L={'g':None}
    if '<tr' in seg:
        rows=[[re.sub(r'<[^>]+>','',c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)(?:</t[hd]>|$)',r,re.S)] for r in re.split(r'<tr[^>]*>',seg)[1:]]
        pm=re.search(r'(\d{3})',rows[0][1]) if rows and len(rows[0])>1 else None; L['g']=float(pm.group(1)) if pm else None
        for k,pat in NAMES.items():
            for r in rows[1:]:
                if r and re.match(pat,r[0]) and not re.search(r'רוויות|טרנס|מתוכ',r[0]):
                    v=[nums(x) for x in r[1:]]; per=v[0][0] if v and v[0] else None; p100=v[1][0] if len(v)>1 and v[1] else None
                    if per is not None and L['g'] and abs(per-L['g'])<1: per=None
                    if per is None and p100 is not None and L['g'] and abs(p100-100)>0.01: per=round(p100*L['g']/100,1)
                    L[k]=per; break
    elif 'סימון תזונתי' in txt:
        g=re.findall(r'(\d{3})\s*גרם',txt); L['g']=max(map(float,g)) if g else None
        for k,pat in NAMES.items():
            m=re.search(pat+r'[^\d]{0,40}?(\d+(?:\.\d+)?)[^\d]{1,20}?(\d+(?:\.\d+)?)',txt)
            if m: L[k]=float(m.group(2))
    md=re.findall(r'<meta (?:name="description"|property="og:description") content="([^"]*)"',raw)
    card=dict(kcal=float(o['kcal']),p=float(o['p']),f=float(o['f']),c=float(o['c']))
    atw=lambda d:4*d['p']+4*d['c']+9*d['f']
    if all(L.get(k) is not None for k in card):
        lab={k:L[k] for k in card}
        if abs(atw(lab)-lab['kcal'])<=0.15*lab['kcal']: fin,st=lab,('MATCH' if all(abs(lab[k]-card[k])<=0.6 for k in card) else 'LABEL')
        else: fin,st=card,'BROKEN->card'
    else: fin,st=card,'INCOMPLETE->card'
    out[t]=dict(g=L.get('g') or 0,final=fin,status=st,card=card,desc=re.sub(r'\s+',' ',md[0]) if md else '')
    print(f"{st:16} {t[:44]:44} {L.get('g')}g  {fin}  card={card}")
json.dump(out,open(f'{W}/labels.json','w'),ensure_ascii=False,indent=1)
