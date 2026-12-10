"""Build index.html from WORKDIR/{cat.json,labels.json,week.json}. usage: gen.py WORKDIR"""
import json,html,sys,os
W=sys.argv[1]; here=os.path.dirname(os.path.abspath(__file__))
cur={o['title']:o for o in json.load(open(f'{W}/cat.json'))}
LJ=json.load(open(f'{W}/labels.json')); wk=json.load(open(f'{W}/week.json'))
for t,fin in wk.get('override',{}).items(): LJ[t]['final']=fin; LJ[t]['status']='OVERRIDE'
LAB={t:(v['g'] or 200,v['final']['kcal'],v['final']['p'],v['final']['f'],v['final']['c']) for t,v in LJ.items()}
css=open(f'{here}/style.css').read()
P=lambda n:f"https://promealfood.com/products/{cur[n]['handle']}"
pr=lambda n:float(cur[n]['price'])
M=lambda ns:[round(sum(LAB[n][i] for n in ns),1) for i in (1,2,3,4)]
chips=lambda v:f'<div class="macros"><span class="ph">🥩 {v[1]:g}</span><span>🔥 {v[0]:g}</span><span>🧈 {v[2]:g}</span><span>🍞 {v[3]:g}</span></div>'
def card(ns,tag,cls,meta):
    imgs=''.join(f'<img src="{cur[n]["img"]}" alt="{html.escape(n)}" loading="lazy">' for n in ns)
    btns=''.join(f'<a class="btn {cls if i==0 else "ghost"}" href="{P(n)}" target="_blank">{html.escape(n)} ↗</a>' for i,n in enumerate(ns))
    return f'''  <div class="card"><div class="imgs">{imgs}</div><div class="body">
      <span class="tag {cls}">{tag}</span><h3>{' ➕ '.join(html.escape(n) for n in ns)}</h3>
      <div class="meta">{' + '.join(f"₪{pr(n):g}" for n in ns)} · {meta} · תווית: {' + '.join(f"{LAB[n][0]:.0f} ג׳" for n in ns)}</div>
      {chips(M(ns))}{btns}</div></div>'''
pizza='''  <div class="card"><div class="imgs"><img src="https://images.unsplash.com/photo-1513104890138-7c749659a591?w=640&q=70" alt="פיצה" loading="lazy"></div><div class="body">
      <span class="tag snack">🍕 ערב — פיצה צ׳יט</span><h3>פיצה — בהזמנה מבחוץ</h3><div class="meta">לא חלק מההזמנה.</div></div></div>'''
items=[];body=[];tots=[]
for d in wk['days']:
    L,D=d['L'],d.get('D'); l=M(L); dn=M(D) if D else [0]*4; t=[round(a+b,1) for a,b in zip(l,dn)]; tots.append(t)
    items+=[(n,d['name'],'צהריים') for n in L]+([(n,d['name'],'ערב') for n in D] if D else [])
    body.append(f'''
<h2 id="day-{d['id']}" class="day-anchor">{'🎯' if not D else '🟢'} {d['name']} {d['date']} <span class="daychip">{t[0]:,.0f} קק״ל · {t[1]:.0f} ח׳ · {t[2]:.0f} ש׳ · {t[3]:.0f} פ׳</span></h2>
{f'<p class="sub">{d["sub"]}</p>' if d.get('sub') else ''}<div class="grid">
{card(L,f"☀️ צהריים — {d['fam']} · חלבון כפול + ירק, בלי פחמימה",'',d['Lm'])}
{card(D,'🌙 ערב — חלבון + פחמימה + ירק','dinner',d['Dm']) if D else pizza}
</div>''')
names=[n for n,_,_ in items]
assert len(names)==len(set(names)) and all(cur[n]['available'] for n in names) and not any('שווארמה' in n for n in names), names
cart="https://promealfood.com/cart/"+",".join(f"{cur[n]['vid']}:1" for n in names)+(f"?discount={wk['coupon']}" if wk.get('coupon') else '')
tot=sum(pr(n) for n in names); disc=wk.get('discount_pct',0); net=round(tot*(1-disc/100))
rows=''.join(f'<tr><td>{i+1}</td><td><a href="{P(n)}" target="_blank">{html.escape(n)}</a></td><td>{d} {m}</td><td>{LAB[n][1]:g} · {LAB[n][2]:g}ח׳{" ⚠️" if LJ[n]["status"] in ("OVERRIDE","BROKEN->card") else ""}</td><td>₪{pr(n):g}</td></tr>' for i,(n,d,m) in enumerate(items))
kc=[t[0] for t,d in zip(tots,wk['days']) if d.get('D')]; pp=[t[1] for t,d in zip(tots,wk['days']) if d.get('D')]
sat=[t for t,d in zip(tots,wk['days']) if not d.get('D')]
out=f'''<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>התפריט השבועי של שלומי 🍗 · {wk['range']}</title><style>
{css}</style></head><body>
<header>
  <h1>🍽️ התפריט השבועי של שלומי</h1>
  <p>שבוע {wk['range']} · פחמימות רק בערב · צהריים = כפל מנות מאותה משפחה + ירק · 100% פרומיל · בלי דגים · בלי שווארמה · {len(names)} מנות שונות</p>
  <div>{''.join(f'<span class="pill">{p}</span>' for p in wk['pills'])}</div>
</header>
<nav><a href="#targets">🎯 יעדים</a>{''.join(f'<a href="#day-{d["id"]}">{h}</a>' for d,h in zip(wk['days'],'אבגדהוש'))}<a href="#order">🛒 הזמנה</a></nav>
<div class="wrap">
<div class="banner good">{wk['scan_banner']}</div>
<h2 id="targets" class="day-anchor">🎯 התקציב היומי</h2>
<div class="targets">
  <div class="tbox"><div class="big">~1,800</div><div class="lbl">קק״ל — תקרה יומית</div></div>
  <div class="tbox"><div class="big">{min(kc):,.0f}–{max(kc):,.0f}</div><div class="lbl">קק״ל ביום בתפריט (א–ו)</div></div>
  <div class="tbox"><div class="big">{min(pp):.0f}–{max(pp):.0f} ג׳</div><div class="lbl">חלבון ביום (לפי התוויות) 💪</div></div>
  <div class="tbox"><div class="big">{sat[0][3]:g} ג׳</div><div class="lbl">פחמימה בשבת צהריים 🎯</div></div>
  <div class="tbox"><div class="big">₪{net:,}</div><div class="lbl">{wk['discount_label']} (במקום ₪{tot:,.0f})</div></div>
  <div class="tbox"><div class="big">~{2430-sum(kc)/len(kc):,.0f}</div><div class="lbl">גירעון יומי ממוצע מול 2,430 🔥</div></div>
</div>
{''.join(body)}
<h2 id="order" class="day-anchor">🛒 ההזמנה — {len(names)} מנות</h2>
<p class="sub">{wk['order_note']}</p>
<div style="overflow-x:auto"><table style="min-width:560px"><tr><th>#</th><th>מנה</th><th>מתי</th><th>תווית (קק״ל · חלבון)</th><th>מחיר</th></tr>{rows}
<tr class="total"><td></td><td>סה״כ</td><td>13 ארוחות · {len(names)} מנות</td><td>{wk['discount_label']}: −₪{tot-net:,.0f}</td><td>₪{net:,} <span style="color:var(--muted);font-weight:400">(₪{tot:,.0f})</span></td></tr></table></div>
<div class="banner" style="margin-top:18px">{wk['notes']}</div>
<footer>{wk['footer']}</footer>
</div>
<div class="cartbar"><a href="{cart}" target="_blank">🛒 מלא את העגלה — {len(names)} מנות · ₪{net:,}</a></div>
</body></html>'''
open(os.path.join(here,'..','index.html'),'w').write(out)
for t,d in zip(tots,wk['days']): print(d['name'],t)
print('total',tot,'net',net); print(cart)
