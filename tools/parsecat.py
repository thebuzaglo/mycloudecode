"""Parse PROMEAL collection pages -> JSON. usage: parsecat.py OUT.json page1.html page2.html"""
import re,html,json,sys
def parse(fn):
    raw=open(fn,encoding='utf-8',errors='replace').read(); items=[]
    for m in re.finditer(r'<quick-add-to-cart class="quick-add-to-cart" data-variant-id="(\d+)">(.*?)</quick-add-to-cart>',raw,re.S):
        vid,blk=m.group(1),m.group(2)
        back=raw[max(0,m.start()-12000):m.start()]; fwd=raw[m.end():m.end()+2500]
        t=re.findall(r'class="product-item__title"[^>]*title="([^"]*)"',back)
        h=re.findall(r'class="product-item__title" href="([^"]+)"',back)
        pr=re.findall(r'([\d.,]+)\s*₪',back)
        imgs=re.findall(r'<img src="(//promealfood\.com/cdn/shop/files/[^"?]+)\?v=(\d+)',back)
        badges=re.findall(r'product-item__badge--(\w+)"[^>]*>\s*([^<]{0,60}?)\s*</span>',fwd)
        g=lambda n:(re.search(r'name="properties\[_'+n+r'\]" value="([^"]*)"',blk) or [None,''])[1]
        o=dict(vid=vid,title=html.unescape(t[-1]) if t else '',handle=html.unescape(h[-1]).split('/products/')[-1] if h else '',
            price=pr[-1] if pr else '',kcal=g('calories'),p=g('protein'),c=g('carbs'),f=g('fat'),
            img=(f"https://cdn.shopify.com/s/files/1/0686/8818/3457/files/{imgs[-1][0].split('/files/')[-1]}?v={imgs[-1][1]}&width=640" if imgs else ''),
            badges=[(k,html.unescape(v)) for k,v in badges])
        o['available']=not any(k=='sold' for k,_ in o['badges']) and not any('זמין מיום' in v for _,v in o['badges'])
        items.append(o)
    return raw,items
seen={}; raws=''
for fn in sys.argv[2:]:
    r,its=parse(fn); raws+=r
    for o in its: seen.setdefault(o['vid'],o)
items=list(seen.values()); json.dump(items,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
print("total",len(items),"| nextDelivery:",re.findall(r'id="nextDeliveryDateGlobal" value="\s*([^"]*?)\s*"',raws)[:1])
for o in items:
    if not o['available']: print("  X",o['title'],o['badges'])
