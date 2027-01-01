"""Original editorial SVG design; deterministic, offline and script-free."""
from __future__ import annotations
import datetime as dt
import math
import re
from pathlib import Path
from .common import ROOT, ProviderError, atomic, config, read_json, load_snapshot, xml, safe_url

NS="http://www.w3.org/2000/svg"
W=744
PALETTES=("light","dark")
BLOCKS=("intro","skills","activity","supernova","research")
SANS="system-ui,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif"
SERIF="Georgia,Times New Roman,serif"
MONO="ui-monospace,SFMono-Regular,Consolas,monospace"

def snap(root,key):
    s=load_snapshot(root,key)
    return (s["data"],s["observed_on"]) if s else (None,None)
def num(v): return f"{v:,}" if isinstance(v,int) else str(v)
def fmt(v):return f"{v:,.2f}"
def pct(a,b):return f"{100*a/b:.1f}%" if b else "N/A"
def width(s,size,serif=False):
    return sum((.32 if c in "iIl.,:;!| ’" else .92 if c in "MW@%&" else 1.03 if ord(c)>0x2fff else .64 if c.isupper() else .58)*size for c in str(s))*(1.035 if serif else 1.0)
def wrap(s,limit,size,serif=False):
    lines=[];line=""
    for word in str(s).split():
        chunks=[]
        while width(word,size,serif)>limit:
            k=1
            while k<len(word) and width(word[:k+1],size,serif)<=limit:k+=1
            chunks.append(word[:k]);word=word[k:]
        if word:chunks.append(word)
        for piece in chunks:
            trial=(line+" "+piece).strip()
            if line and width(trial,size,serif)>limit:lines.append(line);line=piece
            else:line=trial
    if line:lines.append(line)
    return lines or [""]
class Art:
    def __init__(self,p,title,desc=None,w=W):
        self.p=p;self.title=title;self.desc=desc or title;self.w=w;self.body=[];self.styles=[]
    def add(self,s):self.body.append(s)
    def txt(self,x,y,value,size=20,color=None,weight=450,anchor="start",family=SANS,extra=""):
        self.add(f'<text x="{x}" y="{y}" fill="{color or self.p["fg"]}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{xml(value)}</text>')
    def lines(self,x,y,value,limit,size=20,color=None,weight=450,family=SANS,step=None):
        step=step or round(size*1.32);ll=wrap(value,limit,size,family==SERIF)
        for i,line in enumerate(ll):self.txt(x,y+i*step,line,size,color,weight,family=family)
        return y+step*len(ll)
    def rect(self,x,y,w,h,fill="none",stroke="none",rx=0,extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>')
    def line(self,x,y,xx,yy,color=None,stroke=1,extra=""):
        self.add(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{color or self.p["line"]}" stroke-width="{stroke}" {extra}/>')
    def path(self,d,color=None,stroke=1.6,fill="none",extra=""):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{color or self.p["accent"]}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    def circle(self,x,y,r,fill="none",stroke="none",extra=""):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" {extra}/>')
    def arrow(self,x,y,size=8):
        self.path(f"M{x-size} {y+size}L{x+size} {y-size}M{x-size/3} {y-size}H{x+size}V{y+size/3}",stroke=1.8)
    def heading(self,title,subtitle=None):
        self.txt(26,40,title,30,weight=400,family=SERIF)
        if subtitle:self.txt(26,66,subtitle,16,self.p["muted"])
        return 83 if subtitle else 60
    def render(self,h,fill=None,radius=11):
        p=self.p
        bg=f'<rect x=".5" y=".5" width="{self.w-1}" height="{h-1}" rx="{radius}" fill="{fill or p["bg"]}" stroke="{p["line"]}"/>'
        css="".join(self.styles)+"@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"
        return f'<svg xmlns="{NS}" width="{self.w}" height="{h}" viewBox="0 0 {self.w} {h}" role="img" aria-labelledby="title desc"><title id="title">{xml(self.title)}</title><desc id="desc">{xml(self.desc)}</desc><style>{css}</style>{bg}{"".join(self.body)}</svg>'

def hero(p,cfg):
    e=cfg["editorial"];alt=f'{cfg["name"]}, {e["role"]} · {e["focus"]}. {e["headline"]} {" ".join(e["mission"])} A sensor probe travels along a signal rail.'
    a=Art(p,cfg["name"],alt);fg=p["fg"];ac=p["accent"];warm=p["warm"]
    # Deliberately asymmetrical editorial composition: typography versus an engraved signal atlas.
    a.rect(25,22,5,38,ac,rx=2)
    a.txt(39,36,cfg["name"],21,fg,600)
    a.txt(39,59,e["role"]+" · "+e["focus"],16,p["muted"],500)
    y=a.lines(26,114,e["headline"],404,40,fg,400,SERIF,43)
    for i,s in enumerate(e["mission"]):a.txt(28,199+i*26,s,20,p["muted"],450)
    # Right field: chart axes, three different symbolic input traces, shared signal flow.
    a.rect(449,23,269,211,p["hero"],p["line"],rx=9)
    for yy in range(49,201,25):a.line(463,yy,705,yy,p["heroLine"],.7,extra='opacity=".48"')
    for xx in range(471,705,24):a.line(xx,38,xx,220,p["heroLine"],.65,extra='opacity=".35"')
    a.txt(464,49,"INPUTS",12,p["muted"],650,family=MONO)
    a.txt(702,49,"INSIGHT",12,p["muted"],650,"end",MONO)
    # document page, scattered data and waveform
    a.rect(466,68,26,31,"none",ac,3);a.line(472,76,485,76,ac,1.5);a.line(472,83,485,83,ac,1.5);a.line(472,90,481,90,ac,1.5)
    for xx,yy in [(469,124),(485,119),(475,139),(491,135)]:a.circle(xx,yy,3,ac)
    a.path("M464 184h6l5 -9 5 16 5 -22 6 15h6",warm,1.7)
    for d,col in [("M495 83H531Q545 83 551 106L571 130",ac),("M495 132H571",p["violet"]),("M498 184H531Q547 184 551 153L571 132",warm)]:
        a.path(d,col,1.8)
    a.circle(586,131,26,p["paper"],ac,extra='stroke-width="1.2"')
    a.circle(586,131,15,"none",ac,extra='stroke-dasharray="2 4" opacity=".7"')
    a.circle(586,131,5,warm)
    a.path("M612 131H636Q646 131 651 114L665 91L673 113L681 101L700 101",ac,2.6)
    a.circle(700,101,3.6,ac)
    a.path("M495 132H571M612 131H636Q646 131 651 114L665 91L673 113L681 101L700 101",warm,2.4,extra='class="signal" stroke-dasharray="13 185" opacity=".9"')
    a.txt(465,219,"DOCUMENTS · DATA · SIGNALS",11,p["muted"],600,family=MONO)
    a.styles.append(".signal{animation:flow 4.6s ease-in-out infinite}@keyframes flow{0%{stroke-dashoffset:15;opacity:0}18%{opacity:1}92%{opacity:.85}100%{stroke-dashoffset:-170;opacity:0}}")
    signal_rover(a,27,252,690)
    return a.render(307,p["bg"]),alt

def signal_rover(a, x, y, w):
    """An original moving sensor probe, not a copied mascot or real signal."""
    p=a.p; ac=p["accent"]; warm=p["warm"]
    # A contextual rail: three input types feed a shared sensing pipeline.
    a.line(x+13,y+32,x+w-13,y+32,p["line"],1.7)
    for i in range(0,5):
        xx=x+18+i*(w-36)/4
        a.circle(round(xx,1),y+32,3,p["wash"],ac,extra='stroke-width="1"')
    # Probe is a compact wheeled field instrument, drawing on the signal theme.
    a.add(f'<g transform="translate({x+18},{y+8})"><g class="rover">')
    a.rect(-18,0,36,21,p["paper"],ac,rx=7,extra='stroke-width="1.5"')
    a.rect(-11,6,22,9,p["hero"],rx=3)
    a.path('M-8 11h3l2 -4 4 8 3 -4h4',warm,1.4)
    a.line(0,0,0,-5,ac,1.3);a.circle(0,-7,2.5,warm,extra='class="rover-beacon"')
    a.circle(-10,23,4,p["fg"],ac);a.circle(10,23,4,p["fg"],ac)
    a.circle(-10,23,1.5,p["paper"]);a.circle(10,23,1.5,p["paper"])
    a.add('</g></g>')
    travel=w-36
    a.styles.append(f'.rover{{animation:rover-sweep 10s ease-in-out infinite}}.rover-beacon{{animation:beacon 1.8s ease-in-out infinite}}@keyframes rover-sweep{{0%,100%{{transform:translateX({travel}px)}}42%,58%{{transform:translateX(0px)}}}}@keyframes beacon{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}')


def ticker(p,root,mobile=False):
    """Seamlessly loop verified public activity; preserve all values in alt text."""
    g,gd=snap(root,'github-profile'); l,ld=snap(root,'leetcode'); r,rd=snap(root,'supernova')
    items=[]
    if g:items.extend([(num(g['original_repositories']),'Original public repos'),(num(g['stars_received_originals']),'Stars on originals')])
    if l:items.append((num(l['difficulty']['all']['solved']),'LeetCode solved'))
    if l and 'contest' in l:items.append((num(l['contest']['attended']),'LeetCode contests'))
    if r:items.append((num(r['feed_articles']),'Supernova RSS articles'))
    if len(items)<2:items=[('—','Metrics unavailable'),*items]
    alt='Public activity highlights: '+ '; '.join(f'{v} {label}' for v,label in items)+'. Values from verified snapshots; source dates are in the activity section.'
    a=Art(p,'Public activity highlights',alt,w=M if mobile else W)
    a.txt(19 if mobile else 26,26,'PUBLIC ACTIVITY',12,p['accent'],700,family=MONO)
    a.txt(a.w-(19 if mobile else 26),26,'Verified snapshots',12,p['muted'],500,'end')
    inset=19 if mobile else 26; viewport=a.w-inset*2; cell=180; total=cell*len(items)
    a.add(f'<defs><clipPath id="ticker-window"><rect x="{inset}" y="38" width="{viewport}" height="77" rx="5"/></clipPath></defs>')
    a.add('<g clip-path="url(#ticker-window)"><g class="ticker">')
    # Repeat enough to ensure full viewport coverage even with sparse data.
    copies=math.ceil(viewport/total)+2
    for i in range(len(items)*copies):
        value,label=items[i%len(items)]; x=inset+i*cell
        a.rect(x+3,39,cell-9,74,p['paper'],p['line'],7)
        a.txt(x+15,73,value,28,p['fg'],400,family=SERIF)
        a.txt(x+15,96,label,13,p['muted'],500)
        a.circle(x+cell-22,53,3,p['accent'])
    a.add('</g></g>')
    a.styles.append(f'.ticker{{animation:ticker-drift {len(items)*3.4:.1f}s linear infinite}}@keyframes ticker-drift{{from{{transform:translateX(0)}}to{{transform:translateX(-{total}px)}}}}')
    return a.render(130),alt


def workflow(p,cfg,mobile=False):
    method=cfg['editorial']['method'];alt='How I work: '+ '; '.join(k+' — '+v for k,v in method)
    a=Art(p,'How I work',alt,w=M if mobile else W)
    a.heading('How I work') if not mobile else mh(a,'How I work')
    a.txt(26 if not mobile else 19,65,'From raw inputs to reliable decisions',16,p['muted'],450)
    n=len(method);cards=[]
    for i,(label,detail) in enumerate(method):
        if mobile:x,y=19,82+i*59;cw=352;ch=51
        else:x,y=26+i*176,84;cw=164;ch=107
        cards.append((x,y,cw,ch))
        a.rect(x,y,cw,ch,p['paper'],p['line'],8)
        a.rect(x,y,cw,ch,'none',p['warm'],8,extra=f'class="phase" style="animation-delay:{i*2}s" opacity="0" stroke-width="1.8"')
        if mobile:
            a.circle(x+22,y+25,10,p['wash'],p['accent']);a.txt(x+22,y+29,str(i+1),12,p['accent'],650,'middle',MONO)
            a.txt(x+43,y+22,label,19,p['fg'],550);a.txt(x+43,y+42,detail,14,p['muted'],450)
        else:
            a.circle(x+23,y+24,10,p['wash'],p['accent']);a.txt(x+23,y+28,str(i+1),12,p['accent'],650,'middle',MONO)
            a.txt(x+11,y+65,label,22,p['fg'],400,family=SERIF);a.txt(x+12,y+90,detail,14,p['muted'],500)
    for i,(x,y,cw,ch) in enumerate(cards[:-1]):
        if mobile:a.line(x+22,y+ch,x+22,y+59,p['accent'],1.5)
        else:a.line(x+cw,y+ch/2,x+176,y+ch/2,p['accent'],1.5)
    a.styles.append('.phase{animation:phase 8s linear infinite}@keyframes phase{0%,25%,100%{opacity:0}5%,20%{opacity:1}}')
    return a.render(330 if mobile else 209),alt


def journey(p,cfg,mobile=False):
    stages=cfg['editorial']['journey'];alt='Experience and direction: '+'; '.join(s['label']+' — '+s['title']+': '+s['detail'] for s in stages)
    a=Art(p,'Experience and direction',alt,w=M if mobile else W)
    if mobile:mh(a,'Experience & direction')
    else:a.heading('Experience & direction')
    x=33 if mobile else 40;y0=84;step=91 if mobile else 84
    last=y0+(len(stages)-1)*step
    a.line(x,y0,x,last,p['line'],2.5)
    a.path(f'M{x} {y0}V{last}',p['warm'],2.5,extra=f'class="career-progress" stroke-dasharray="{last-y0}" stroke-dashoffset="{last-y0}"')
    for i,s in enumerate(stages):
        y=y0+i*step
        a.circle(x,y,8,p['paper'],p['accent'],extra='stroke-width="1.7"');a.circle(x,y,3.5,p['accent'])
        a.circle(x,y,13,'none',p['warm'],extra=f'class="career-ring" style="animation-delay:{i*2.4}s" opacity="0" stroke-width="1.7"')
        t=x+24;right=a.w-(19 if mobile else 26)
        a.txt(t,y-11,s['label'].upper(),11,p['accent'],700,family=MONO)
        a.txt(t,y+13,s['title'],21,p['fg'],400,family=SERIF)
        a.lines(t,y+36,s['detail'],right-t,15,p['muted'],450,step=18)
    a.styles.append(f'.career-progress{{animation:career-progress 9s ease-in-out infinite}}@keyframes career-progress{{0%{{stroke-dashoffset:{last-y0}}}70%,88%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:{last-y0}}}}}.career-ring{{animation:career-ring 7.2s ease-out infinite}}@keyframes career-ring{{0%,34%,100%{{opacity:0}}10%,23%{{opacity:1}}}}')
    return a.render(last+62),alt


def nav(p,label):
    a=Art(p,label,label,135);a.txt(12,24,label,16,p["accent"],600);a.arrow(119,19,6)
    return a.render(37,p["paper"],7),label

def glyph(a,key,x,y):
    c=a.p["accent"];w=a.p["warm"]
    if key=="network":
        a.path(f"M{x+4} {y+4}L{x+20} {y+20}L{x+36} {y+5}M{x+20} {y+20}L{x+36} {y+34}M{x+20} {y+20}L{x+4} {y+35}",c,1.5)
        for dx,dy in [(4,4),(4,35),(36,5),(36,34)]:a.circle(x+dx,y+dy,3,c)
        a.circle(x+20,y+20,5,w)
    elif key=="model":
        for i,h in enumerate([11,23,34,26,16]):a.rect(x+i*8,y+36-h,5,h,c if i!=2 else w,rx=2)
    elif key=="signal":
        a.path(f"M{x} {y+22}h7l5 -10 6 23 6 -33 6 20h10",w,2.1)
        a.line(x,y+37,x+41,y+37,c,1)
    elif key=="layers":
        for i in range(3):a.path(f"M{x+20} {y+3+i*10}l19 9 -19 9 -19 -9Z",c if i!=1 else w,1.45)

def expertise(p,cfg):
    ds=cfg["editorial"]["domains"]
    alt="Technical practice: "+"; ".join(d["title"]+": "+", ".join(d["lines"]) for d in ds)
    a=Art(p,"Technical practice",alt)
    a.heading("Technical practice")
    # sectional grid, open editorial typography rather than badges or nested card walls
    for i,d in enumerate(ds):
        x=27+(i%2)*350;y=72+(i//2)*100
        glyph(a,d["glyph"],x,y)
        a.txt(x+51,y+17,d["title"],22,weight=400,family=SERIF)
        for j,s in enumerate(d["lines"]):a.txt(x+52,y+43+23*j,s,17,p["muted"])
    a.line(372,70,372,253);a.line(26,160,718,160)
    return a.render(269),alt

def toolkit(p,skills):
    groups=skills["groups"];alt="Full technical toolkit: "+"; ".join(g["label"]+": "+", ".join(g["items"]) for g in groups)
    a=Art(p,"Technical toolkit",alt);y=a.heading("Technical toolkit")
    for start in range(0,len(groups),2):
        a.line(26,y,718,y);ends=[]
        for i,g in enumerate(groups[start:start+2]):
            x=26+i*354
            end=a.lines(x,y+25,g["label"],336,19,p["accent"],600,step=24)
            ends.append(a.lines(x,end+5," · ".join(g["items"]),336,17,p["fg"],450,step=23))
        y=max(ends)+12
    return a.render(y+5),alt

def stats(p,root):
    gh,gd=snap(root,"github-profile");cal,cd=snap(root,"github-calendar");lc,ld=snap(root,"leetcode")
    a=Art(p,"Public activity");a.heading("Beyond the workplace","Public code and problem-solving activity")
    a.line(372,88,372,282)
    # Focus on well-defined public evidence, not vanity counters.
    x=26;y=111
    a.txt(x,y,"GITHUB",13,p["accent"],700,family=MONO)
    if gh:
        a.txt(x,y+61,num(gh["original_repositories"]),59,p["fg"],400,family=SERIF)
        a.txt(x,y+87,"Original public repositories",17,p["muted"],500)
        a.txt(x,y+119,f'{num(gh["public_repositories"])} public repos in total',17,p["fg"],500)
        a.txt(x,y+143,f'{num(gh["stars_received_originals"])} stars on originals',17,p["muted"])
    else:a.txt(x,y+62,"Metrics unavailable",20,p["muted"])
    x=393;a.txt(x,y,"LEETCODE",13,p["accent"],700,family=MONO)
    if lc:
        all_=lc["difficulty"]["all"]
        a.txt(x,y+61,num(all_["solved"]),59,p["fg"],400,family=SERIF)
        a.txt(x,y+87,"Unique problems solved",17,p["muted"],500)
        counts=[lc["difficulty"][key]["solved"] for key in ("easy","medium","hard")]
        colors=[p["accent"],p["warm"],p["violet"]]
        a.rect(x,y+103,325,10,p["wash"],rx=5)
        xx=x
        for v,col in zip(counts,colors):
            ww=325*v/max(sum(counts),1)
            if v:a.rect(round(xx,2),y+103,round(ww,2),10,col)
            xx+=ww
        for i,(v,col,label) in enumerate(zip(counts,colors,("Easy","Medium","Hard"))):
            xx=x+i*110;a.circle(xx+4,y+132,4,col);a.txt(xx+13,y+137,f"{label} {v}",15,p["fg"],600)
        if "contest" in lc:a.txt(x,y+163,f'{fmt(lc["contest"]["rating"])} rating · {lc["contest"]["attended"]} contests',16,p["muted"],500)
    else:a.txt(x,y+62,"Metrics unavailable",20,p["muted"])
    # Each snapshot date is visible; not a claim that the entire site was refreshed today.
    a.line(26,288,718,288)
    extra,extra_stamps=secondary_activity(root)
    for x,(label,value) in zip((26,393),extra):
        a.txt(x,309,label,12,p["accent"],700,family=MONO)
        a.txt(x,334,value,17,p["fg"],500)
    a.line(26,349,718,349)
    stamps=[]
    if gd:stamps.append("GitHub "+gd)
    if ld:stamps.append("LeetCode "+ld)
    date_lines=activity_date_lines(stamps+extra_stamps)
    for i,line in enumerate(date_lines):a.txt(26,370+19*i,line,13,p["muted"])
    alt="Public activity: "
    if gh:alt+=f'{gh["original_repositories"]} original public repositories; {gh["public_repositories"]} total public repos; {gh["stars_received_originals"]} stars on originals. '
    if lc:alt+=f'{lc["difficulty"]["all"]["solved"]} unique LeetCode problems solved; '+", ".join(f"{lc['difficulty'][k]['solved']} {k}" for k in ("easy","medium","hard"))+". "
    if lc and "contest" in lc:alt+=f'{lc["contest"]["rating"]:.2f} rating across {lc["contest"]["attended"]} contests. '
    alt+="; ".join(f"{label}: {value}" for label,value in extra)+". "
    alt+="; ".join(stamps+extra_stamps);a.desc=alt
    return a.render(386+19*(len(date_lines)-1)),alt

def secondary_activity(root):
    kg,kd=snap(root,"kaggle-profile");feed,fd=snap(root,"supernova")
    extra=[("KAGGLE","Public profile verified" if kg else "Profile unavailable"),("SUPERNOVA",f'{num(feed["feed_articles"])} articles in RSS feed' if feed else "RSS feed unavailable")]
    return extra,[label+" "+stamp for label,stamp in [("Kaggle",kd),("Supernova",fd)] if stamp]

def activity_date_lines(stamps,mobile=False):
    if not stamps:return ["No verified snapshots available"]
    dates={stamp.rsplit(" ",1)[-1] for stamp in stamps}
    if len(stamps)==4 and len(dates)==1:return ["All four platform snapshots observed "+next(iter(dates))]
    if mobile:return stamps
    return [" · ".join(stamps[i:i+2]) for i in range(0,len(stamps),2)]

def metric_cell(a,x,y,w,label,value):
    # A compact label/value pair, with wrapping before columns can collide.
    v=num(value);vw=min(w*.43,max(63,width(v,21,True)+8))
    labels=wrap(label,w-vw-18,16);vals=wrap(v,vw,21,True)
    for j,line in enumerate(labels):a.txt(x,y+18+j*20,line,16,a.p["muted"],500)
    for j,line in enumerate(vals):a.txt(x+w,y+19+j*23,line,21,a.p["fg"],500,"end",SERIF)
    return y+max(len(labels)*20,len(vals)*23)+9

def metric_grid(a,y,title,pairs,cols=2):
    a.txt(26,y+23,title,23,a.p["accent"],400,family=SERIF);y+=36
    colw=692/cols
    for start in range(0,len(pairs),cols):
        row=pairs[start:start+cols]
        y=max(metric_cell(a,26+i*colw,y,colw-16,label,value) for i,(label,value) in enumerate(row))
    a.line(26,y,718,y)
    return y+8

def detail_github(p,root):
    g,gd=snap(root,"github-profile");c,cd=snap(root,"github-calendar");t,td=snap(root,"github-types")
    a=Art(p,"GitHub detailed activity");y=a.heading("GitHub","Public repositories and visible contribution aggregates");parts=[]
    if g:
        pairs=[("Forked repositories",g["forked_repositories"]),("Forks on originals",g["forks_received_originals"]),("Followers",g["followers"]),("Following",g["following"]),("Archived public repos",g["archived_public_repositories"])]
        y=metric_grid(a,y,"Repository detail",pairs);parts+=pairs
        langs=sorted(g["languages"].items(),key=lambda kv:(-kv[1],kv[0]))
        if g["no_primary_language"]:langs.append(("No primary language",g["no_primary_language"]))
        a.txt(26,y+23,"Primary languages",23,p["accent"],400,family=SERIF);y+=42
        for label,v in langs:
            a.txt(26,y+17,label,17,p["fg"],500);a.rect(262,y+4,390,12,p["wash"],rx=4)
            a.rect(262,y+4,390*v/max(n for _,n in langs),12,p["accent"],rx=4)
            a.txt(716,y+18,num(v),17,p["fg"],600,"end");y+=23
        a.txt(26,y+13,"Original public repositories by primary language",14,p["muted"]);y+=36
        parts+=langs
    if c:
        pairs=[("Visible contributions",c["total"]),("Active days",c["active_days"]),("Longest streak (days)",c["longest_streak"]),("Largest daily count",c["most_active_day"])]
        y=metric_grid(a,y,"Contribution calendar",pairs);parts+=pairs
        a.txt(26,y+20,f'{c["from"]} — {c["to"]} · observed {cd}',15,p["muted"]);y+=36
    if t:
        pairs=[("Commits",t["commits"]),("Pull requests",t["pull_requests"]),("Issues",t["issues"]),("PR reviews",t["reviews"]),("Repositories created",t["repositories_created"]),("Restricted aggregate",t["restricted_aggregate"])]
        y=metric_grid(a,y,"Contribution categories",pairs);parts+=pairs
        a.txt(26,y+20,f'{t["from"]} — {t["to"]} · observed {td}',15,p["muted"]);y+=36
    if not parts:a.txt(26,y+29,"No verified public metrics",20,p["muted"]);y+=52
    a.desc="GitHub analytics: "+"; ".join(f"{k}: {num(v)}" for k,v in parts)
    return a.render(y+12),a.desc

def detail_leetcode(p,root):
    l,ld=snap(root,"leetcode");hist,hd=snap(root,"leetcode-history")
    a=Art(p,"LeetCode detailed activity");y=a.heading("LeetCode","Submissions, problem distribution and contest history");parts=[]
    if l:
        d=l["difficulty"];o=d["all"]
        pairs=[("Unique problems attempted",o["attempted"]),("Accepted submissions",o["accepted_submissions"]),("Recorded submissions",o["submissions"]),("Accepted / recorded ratio",pct(o["accepted_submissions"],o["submissions"])),("Badges",l["badge_count"]),("Questions listed",o["available"])]
        y=metric_grid(a,y,"Practice detail",pairs);parts+=pairs
        a.txt(26,y+23,"Difficulty detail",23,p["accent"],400,family=SERIF);y+=44
        for k in ("easy","medium","hard"):
            r=d[k];label=f'{k.title()}: {r["solved"]} solved / {r["available"]:,} listed · {r["attempted"]} attempted'
            y=a.lines(26,y+17,label,692,18,p["fg"],500,step=24)+8;parts.append((k,label))
        if l["badge_names"]:y=a.lines(26,y+15,"Badges: "+", ".join(l["badge_names"]),692,16,p["muted"],step=23)+9
        if "contest" in l:
            c=l["contest"];pairs=[("Global rank",num(c["global_rank"])),("Ranked participants",c["participants"]),("Platform-reported top %",f'{c["top_percent"]:.1f}%')]
            y=metric_grid(a,y,"Contest detail",pairs);parts+=pairs
    if hist:
        co=hist["contests"]
        if co:
            best=max(co,key=lambda x:x["rating"]);pairs=[("Highest recorded rating",fmt(best["rating"]))]
            y=metric_grid(a,y,"Contest history",pairs);parts+=pairs
            dates=[dt.date.fromisoformat(d["date"]) for d in co];vals=[d["rating"] for d in co];low=math.floor((min(vals)-10)/50)*50;high=max(low+100,math.ceil((max(vals)+10)/50)*50)
            x0=87;xx=713;h=124;y0=y+20
            for j in range(3):
                val=low+(high-low)*j/2;yy=y0+h-j*h/2;a.line(x0,yy,xx,yy);a.txt(x0-9,yy+5,f"{val:.0f}",14,p["muted"],450,"end")
            pts=[(x0+(d-dates[0]).days/max(1,(dates[-1]-dates[0]).days)*(xx-x0),y0+h-(v-low)/(high-low)*h) for d,v in zip(dates,vals)]
            a.add(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}" stroke="{p["accent"]}" stroke-width="2.4" stroke-linejoin="round" fill="none"/>')
            for x,y_ in pts:a.circle(round(x,2),round(y_,2),3.5,p["accent"])
            a.txt(x0,y0+h+26,dates[0].isoformat(),14,p["muted"])
            if len(dates)>1:a.txt(xx,y0+h+26,dates[-1].isoformat(),14,p["muted"],450,"end")
            y=y0+h+45
        y=metric_grid(a,y,"Recent submission activity",[("Recorded submissions",hist["submissions"]),("Active days",hist["active_days"])])
        a.txt(26,y+18,f'{hist["from"]} — {hist["to"]} · observed {hd}',15,p["muted"]);y+=36
        parts.extend([("Recent submissions",hist["submissions"]),("Recent active days",hist["active_days"])])
    if ld:a.txt(26,y+15,f"Profile snapshot observed {ld}",14,p["muted"]);y+=35
    if not parts:a.txt(26,y+25,"No verified metrics",20,p["muted"]);y+=45
    a.desc="LeetCode analytics: "+"; ".join(f"{k}: {num(v)}" for k,v in parts)
    return a.render(y+10),a.desc

def detail_kaggle(p,root):
    g,gd=snap(root,"kaggle-profile");d,dd=snap(root,"kaggle-datasets");n,nd=snap(root,"kaggle-notebooks")
    a=Art(p,"Kaggle");y=a.heading("Kaggle","Public experimentation and listing data")
    pairs=[("Public profile","Verified" if g else "Unavailable"),("Public datasets",d["public_count"] if d else "N/A"),("Public notebooks",n["public_count"] if n else "N/A")]
    for data,label in [(d,"Dataset"),(n,"Notebook")]:
        for key in ("votes","downloads","views"):
            if data and key in data:pairs.append((f"{label} {key}",data[key]))
    y=metric_grid(a,y,"Verified activity",pairs)
    y=a.lines(26,y+24,"Competition ranks and medals are not verified by the public endpoints.",692,16,p["muted"],450,step=22)
    if not n:y=a.lines(26,y+8,"Notebook listing unavailable; N/A is not zero.",692,16,p["muted"],450,step=22)
    dates=[s+" "+v for s,v in [("Profile",gd),("Datasets",dd),("Notebooks",nd)] if v]
    if dates:y=a.lines(26,y+13," · ".join(dates),692,14,p["muted"],450,step=19)
    a.desc="Kaggle details: "+"; ".join(f"{k}: {v}" for k,v in pairs)+". Competition rank and medals not verified."
    return a.render(y+16),a.desc

def detail_blog(p,root):
    s,sd=snap(root,"supernova");a=Art(p,"Supernova RSS detail");y=a.heading("Supernova","RSS feed coverage, not lifetime readership")
    if not s:
        a.txt(26,y+24,"RSS feed unavailable",20,p["muted"]);return a.render(y+48),"Supernova RSS feed unavailable"
    pairs=[("Articles in current RSS feed",s["feed_articles"]),("Distinct topic tags",s["unique_tags"]),("Latest published",s["latest_published"])]
    y=metric_grid(a,y,"Feed summary",pairs)
    tags=[t["tag"] for t in s["top_tags"]];y=a.lines(26,y+22,"Topics: "+" · ".join(tags),692,18,p["accent"],500,step=24)
    a.txt(26,y+14,f"RSS snapshot observed {sd}",14,p["muted"]);y+=35
    a.desc="Supernova RSS: "+"; ".join(f"{k}: {v}" for k,v in pairs)+". Topics: "+", ".join(tags)
    return a.render(y+8),a.desc

def clean_title(s):
    # Strip only pictographic display decoration; user-provided titles are otherwise preserved.
    return " ".join(re.sub(r"[\U0001F000-\U0001FAFF\uFE0F]","",s).split()) or s

def human_date(date):
    d=dt.date.fromisoformat(date)
    return f"{d.day} {('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec')[d.month-1]} {d.year}"

def article(p,item,index,final=False):
    title=clean_title(item["title"]);meta=human_date(item["published"])+ (f' · ~{item["estimated_minutes"]} min read' if "estimated_minutes" in item else "")
    a=Art(p,title,f"{title} — {meta}")
    if index==0:
        a.txt(26,38,"Supernova",29,p["fg"],400,family=SERIF)
        a.txt(718,37,"FEATURED ARTICLE",12,p["accent"],650,"end",MONO)
        a.line(26,53,718,53);x=26;y=87;size=25
    else:x=26;y=33;size=22
    y=a.lines(x,y,title,645,size,p["fg"],400,SERIF,step=31 if index==0 else 28)
    a.txt(x,y+1,meta,15,p["muted"]);a.arrow(705,85 if index==0 else 33)
    return a.render(y+20,p["paper"],9),a.desc

def blog_unavailable(p):
    a=Art(p,"Supernova","Visit Supernova for articles; RSS feed unavailable.");a.heading("Supernova","Latest writing unavailable; visit the blog.");a.arrow(704,36)
    return a.render(85),a.desc

def research(p,cfg):
    r=cfg["research"];authors=" · ".join(r.get("authors",[]));a=Art(p,"Research",f'{r["title"]} — {authors}; {r["publisher"]}, {r["year"]}')
    a.txt(26,38,"Research",29,p["fg"],400,family=SERIF)
    a.line(26,53,718,53)
    # subtle publication glyph gives this card its own composition
    a.rect(26,73,37,48,p["wash"],p["line"],4)
    for i in range(3):a.line(34,86+8*i,55,86+8*i,p["accent"],1.5)
    y=a.lines(78,89,r["title"],605,22,p["fg"],400,SERIF,step=28)
    if authors:y=a.lines(78,y+2,authors,605,15,p["muted"],step=20)
    a.txt(78,y+2,f'{r["publisher"]} · {r["year"]}',15,p["muted"]);a.arrow(704,82)
    return a.render(max(144,y+27)),a.desc

M=390
def mh(a,title,desc=None):
    a.txt(19,37,title,28,weight=400,family=SERIF)
    if desc:return a.lines(19,61,desc,352,16,a.p["muted"],step=21)+10
    return 58
def mline(a,y):a.line(19,y,371,y)
def mhero(p,cfg):
    e=cfg["editorial"];a=Art(p,cfg["name"],w=M);a.txt(19,29,cfg["name"],19,p["fg"],650)
    a.txt(19,52,e["role"]+" · "+e["focus"],15,p["muted"],500)
    y=a.lines(19,97,e["headline"],352,36,p["fg"],400,SERIF,38)
    for i,s in enumerate(e["mission"]):a.txt(19,175+i*23,s,18,p["muted"])
    a.rect(18,218,354,137,p["hero"],p["line"],rx=8)
    for xx in range(32,366,24):a.line(xx,229,xx,341,p["heroLine"],.7,extra='opacity=".38"')
    for yy in range(249,342,23):a.line(29,yy,361,yy,p["heroLine"],.7,extra='opacity=".42"')
    a.txt(29,239,"INPUT",11,p["muted"],650,family=MONO)
    a.txt(359,239,"INSIGHT",11,p["muted"],650,"end",MONO)
    ac=p["accent"];warm=p["warm"]
    a.rect(34,252,20,25,"none",ac,3);a.line(39,260,49,260,ac,1.5);a.line(39,267,49,267,ac,1.5)
    for x,y in [(36,288),(48,282),(49,295)]:a.circle(x,y,2.4,ac)
    a.path("M32 322h5l4 -8 5 15 6 -19 5 11h7",warm,1.6)
    a.path("M57 264H100Q126 264 148 286H176",ac,1.7)
    a.path("M57 288H176",p["violet"],1.7)
    a.path("M65 322H100Q126 322 148 290H176",warm,1.7)
    a.circle(193,288,18,p["paper"],ac,extra='stroke-width="1.4"');a.circle(193,288,5,warm)
    a.path("M211 288H240L259 272L275 294L293 263L307 277H347",ac,2.6);a.circle(347,277,3.4,ac)
    a.path("M57 288H176M211 288H240L259 272L275 294L293 263L307 277H347",warm,2,extra='class="signal" stroke-dasharray="12 175"')
    a.styles.append(".signal{animation:flow 4.6s ease-in-out infinite}@keyframes flow{0%{stroke-dashoffset:12;opacity:0}18%{opacity:1}92%{opacity:.85}100%{stroke-dashoffset:-170;opacity:0}}")
    signal_rover(a,19,372,352)
    return a.render(421)

def mpractice(p,cfg):
    a=Art(p,"Technical practice",w=M);y=mh(a,"Technical practice")
    for i,d in enumerate(cfg["editorial"]["domains"]):
        glyph(a,d["glyph"],20,y+3)
        a.txt(70,y+17,d["title"],21,p["fg"],400,family=SERIF)
        for j,t in enumerate(d["lines"]):a.txt(70,y+41+j*22,t,16,p["muted"])
        y+=79
        if i<3:mline(a,y-5)
    return a.render(y+6)

def mactivity(p,root):
    g,gd=snap(root,"github-profile");l,ld=snap(root,"leetcode");a=Art(p,"Beyond the workplace",w=M);y=mh(a,"Beyond the workplace","Public code and problem-solving activity")
    a.txt(19,y+17,"GITHUB",12,p["accent"],700,family=MONO)
    if g:
        count=num(g["original_repositories"]);size=min(48,round(122*48/max(width(count,48,True),122)))
        a.txt(19,y+70,count,size,p["fg"],400,family=SERIF)
        lx=max(119,19+width(count,size,True)+12);a.txt(lx,y+48,"Original public",18,p["fg"],550);a.txt(lx,y+70,"repositories",18,p["fg"],550)
        a.txt(19,y+99,f'{g["public_repositories"]} total public repos · {g["stars_received_originals"]} stars on originals',15,p["muted"])
    else:a.txt(19,y+64,"Metrics unavailable",21,p["muted"])
    y+=121;mline(a,y);a.txt(19,y+28,"LEETCODE",12,p["accent"],700,family=MONO)
    if l:
        d=l["difficulty"];count=num(d["all"]["solved"]);size=min(49,round(130*49/max(width(count,49,True),130)));a.txt(19,y+82,count,size,p["fg"],400,family=SERIF)
        a.txt(max(142,19+width(count,size,True)+12),y+79,"Problems solved",19,p["muted"],550)
        vals=[d[k]["solved"] for k in ("easy","medium","hard")];cols=[p["accent"],p["warm"],p["violet"]];x=19;a.rect(x,y+98,352,10,p["wash"],rx=5)
        for i,(v,col,k) in enumerate(zip(vals,cols,("Easy","Medium","Hard"))):
            w=352*v/max(sum(vals),1)
            if v:a.rect(round(x,2),y+98,round(w,2),10,col)
            x+=w;xx=19+i*117;a.circle(xx+4,y+128,4,col);a.txt(xx+14,y+134,f"{k} {v}",15,p["fg"],550)
        if "contest" in l:a.txt(19,y+163,f'{fmt(l["contest"]["rating"])} rating · {l["contest"]["attended"]} contests',16,p["muted"])
    else:a.txt(19,y+77,"Metrics unavailable",21,p["muted"])
    y+=183;mline(a,y)
    extra,extra_stamps=secondary_activity(root)
    for label,value in extra:
        a.txt(19,y+25,label,12,p["accent"],700,family=MONO)
        a.txt(371,y+25,value,16,p["fg"],500,"end");y+=32
    mline(a,y);y+=2
    stamps=[label+" "+date for label,date in [("GitHub",gd),("LeetCode",ld)] if date]+extra_stamps
    for stamp in activity_date_lines(stamps,mobile=True):a.txt(19,y+23,stamp,13,p["muted"]);y+=20
    return a.render(y+18)

def mlist(p,title,sections,desc=None,foot=None):
    a=Art(p,title,w=M);y=mh(a,title,desc)
    for label,items in sections:
        mline(a,y);y=a.lines(19,y+25,label,352,20,p["accent"],400,SERIF,step=24)-8
        for pair in items:
            if isinstance(pair,tuple):
                k,v=pair
                y=metric_cell(a,19,y,352,k,v)
            else:y=a.lines(19,y+14,pair,352,17,p["fg"],450,step=22)+3
    if foot:y=a.lines(19,y+16,foot,352,14,p["muted"],step=19)+4
    return a.render(y+10)

def mtoolkit(p,skills):
    return mlist(p,"Technical toolkit",[(g["label"],[" · ".join(g["items"])]) for g in skills["groups"]],None)

def mgithub(p,root):
    g,gd=snap(root,"github-profile");c,cd=snap(root,"github-calendar");t,td=snap(root,"github-types");sections=[]
    if g:
        sections.append(("Repository detail",[("Forked repositories",g["forked_repositories"]),("Forks on originals",g["forks_received_originals"]),("Followers",g["followers"]),("Following",g["following"]),("Archived public repos",g["archived_public_repositories"])]))
        langs=sorted(g["languages"].items(),key=lambda kv:(-kv[1],kv[0]))
        if g["no_primary_language"]:langs.append(("No primary language",g["no_primary_language"]))
        sections.append(("Primary languages",[f"{k}: {v}" for k,v in langs]+["Counts by original public repository."]))
    if c:sections.append(("Contribution calendar",[("Visible contributions",c["total"]),("Active days",c["active_days"]),("Longest streak (days)",c["longest_streak"]),("Largest daily count",c["most_active_day"]),f'{c["from"]} — {c["to"]} · observed {cd}']))
    if t:sections.append(("Contribution categories",[(label,t[key]) for key,label in [("commits","Commits"),("pull_requests","Pull requests"),("issues","Issues"),("reviews","PR reviews"),("repositories_created","Repositories created"),("restricted_aggregate","Restricted aggregate")]]+[f'{t["from"]} — {t["to"]} · observed {td}']))
    return mlist(p,"GitHub",sections or [("Public activity",["No verified metrics"])],"Repositories and visible contribution aggregates")
def mleetcode(p,root):
    l,ld=snap(root,"leetcode");h,hd=snap(root,"leetcode-history");sections=[]
    if l:
        d=l["difficulty"];o=d["all"]
        sections.append(("Practice detail",[("Unique problems attempted",o["attempted"]),("Accepted submissions",o["accepted_submissions"]),("Recorded submissions",o["submissions"]),("Accepted / recorded ratio",pct(o["accepted_submissions"],o["submissions"])),("Badges",l["badge_count"]),("Questions listed",o["available"])]))
        sections.append(("Difficulty detail",[f'{k.title()}: {d[k]["solved"]} solved / {num(d[k]["available"])} listed · {d[k]["attempted"]} attempted' for k in ("easy","medium","hard")]+(["Badges: "+", ".join(l["badge_names"])] if l["badge_names"] else [])))
        if "contest" in l:
            c=l["contest"];sections.append(("Contest detail",[("Global rank",c["global_rank"]),("Ranked participants",c["participants"]),("Platform-reported top %",f'{c["top_percent"]:.1f}%')]))
    if h:
        if h["contests"]:
            best=max(h["contests"],key=lambda x:x["rating"]);co=h["contests"];sections.append(("Contest history",[("Highest recorded rating",fmt(best["rating"]))]+[f'{x["date"]} · rating {fmt(x["rating"])}' for x in co]))
        sections.append(("Recent submission activity",[("Recorded submissions",h["submissions"]),("Active days",h["active_days"]),f'{h["from"]} — {h["to"]} · observed {hd}']))
    return mlist(p,"LeetCode",sections or [("Public activity",["No verified metrics"])],"Submissions and contest history",f"Profile snapshot observed {ld}" if ld else None)

def mkaggle(p,root):
    g,gd=snap(root,"kaggle-profile");d,dd=snap(root,"kaggle-datasets");n,nd=snap(root,"kaggle-notebooks")
    pairs=[("Public profile","Verified" if g else "Unavailable"),("Public datasets",d["public_count"] if d else "N/A"),("Public notebooks",n["public_count"] if n else "N/A")]
    for data,label in [(d,"Dataset"),(n,"Notebook")]:
        for key in ("votes","downloads","views"):
            if data and key in data:pairs.append((f"{label} {key}",data[key]))
    pairs+=["Competition ranks and medals not verified."]+([] if n else ["Notebook listing unavailable; N/A is not zero."])
    return mlist(p,"Kaggle",[("Verified activity",pairs)],"Public listing data"," · ".join(s+" "+v for s,v in [("Profile",gd),("Datasets",dd),("Notebooks",nd)] if v))

def mblog(p,root):
    s,sd=snap(root,"supernova")
    if not s:return mlist(p,"Supernova",[("RSS feed",["Feed unavailable"])])
    return mlist(p,"Supernova",[("Feed summary",[("Articles in current RSS feed",s["feed_articles"]),("Distinct topic tags",s["unique_tags"]),("Latest published",s["latest_published"])]),("Topics",[" · ".join(t["tag"] for t in s["top_tags"])])],"RSS coverage, not lifetime readership",f"RSS observed {sd}")

def marticle(p,item,index):
    a=Art(p,"Supernova article",w=M);title=clean_title(item["title"])
    if index==0:a.txt(19,35,"Supernova",27,p["fg"],400,family=SERIF);a.txt(371,34,"FEATURED ARTICLE",10,p["accent"],650,"end",MONO);mline(a,48);y=76
    else:y=31
    y=a.lines(19,y,title,322,22,p["fg"],400,SERIF,27)
    a.arrow(357,72 if index==0 else 29,7)
    a.txt(19,y+3,human_date(item["published"])+(f' · ~{item["estimated_minutes"]} min read' if "estimated_minutes" in item else ""),14,p["muted"])
    return a.render(y+22,p["paper"],9)
def mresearch(p,cfg):
    r=cfg["research"];a=Art(p,"Research",w=M);a.txt(19,37,"Research",27,p["fg"],400,family=SERIF);mline(a,50)
    y=a.lines(19,79,r["title"],322,22,p["fg"],400,SERIF,28);a.arrow(358,77,7)
    if r.get("authors"):y=a.lines(19,y+2," · ".join(r["authors"]),352,14,p["muted"],step=19)
    a.txt(19,y+2,f'{r["publisher"]} · {r["year"]}',14,p["muted"])
    return a.render(y+24)

def picture(name,alt,small=False):
    responsive = "" if small else f'<source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="./assets/dark/folio-{name}-mobile.svg">\n  <source media="(max-width: 700px)" srcset="./assets/light/folio-{name}-mobile.svg">\n  '
    return f'<picture>\n  {responsive}<source media="(prefers-color-scheme: dark)" srcset="./assets/dark/folio-{name}.svg">\n  <source media="(prefers-color-scheme: light)" srcset="./assets/light/folio-{name}.svg">\n  <img src="./assets/light/folio-{name}.svg" width="{"130" if small else "100%"}" alt="{xml(alt)}">\n</picture>'
def linked(pic,url):
    return f'<a href="{xml(safe_url(url))}">'+''.join(line.strip() for line in pic.splitlines())+'</a>'
def details(label,pictures):
    return '<details>\n<summary><b>'+xml(label)+'</b></summary>\n\n'+"\n\n".join(pictures)+'\n\n</details>'

def managed_replace(content,key,new):
    start=f"<!-- KINETIC:START {key} -->"; end=f"<!-- KINETIC:END {key} -->"
    if content.count(start)!=1 or content.count(end)!=1:
        raise ProviderError(f"Managed block {key} missing or duplicated; refusing rewrite")
    a=content.index(start)+len(start); b=content.index(end)
    if a>b: raise ProviderError("Managed block markers reversed")
    return content[:a]+"\n\n"+new.strip()+"\n\n"+content[b:]

def validate_managed_boundaries(content):
    offsets=[]
    for key in BLOCKS:
        managed_replace(content,key,"")
        offsets.extend([content.index(f"<!-- KINETIC:START {key} -->"),content.index(f"<!-- KINETIC:END {key} -->")])
    if offsets!=sorted(offsets):
        raise ProviderError("Managed blocks overlap or out of expected order")


def render_all(root=ROOT):
    content=(root/"README.md").read_text(encoding="utf-8");validate_managed_boundaries(content)
    cfg=config(root);cfg["editorial"]["journey"]=read_json(root/"config/journey.json");skills=read_json(root/"config/skills.json");themes=read_json(root/"config/theme.json")
    feed,_=snap(root,"supernova")
    articles=sorted(feed["articles"],key=lambda item:item["published"],reverse=True)[:cfg["max_articles"]] if feed else []
    links=[("portfolio","Portfolio"),("linkedin","LinkedIn"),("leetcode","LeetCode"),("kaggle","Kaggle"),("supernova","Supernova")]
    assets={}
    for theme in PALETTES:
        p=themes[theme]
        pairs={"hero":hero(p,cfg),"ticker":ticker(p,root),"workflow":workflow(p,cfg),"journey":journey(p,cfg),"practice":expertise(p,cfg),"toolkit":toolkit(p,skills),"activity":stats(p,root),
               "github":detail_github(p,root),"leetcode":detail_leetcode(p,root),"kaggle":detail_kaggle(p,root),
               "rss":detail_blog(p,root),"research":research(p,cfg)}
        for key,label in links:pairs["link-"+key]=nav(p,label)
        if articles:
            for i,a in enumerate(articles):pairs[f"article-{i+1}"]=article(p,a,i)
        else:pairs["article-1"]=blog_unavailable(p)
        mobile={"hero":mhero(p,cfg),"ticker":ticker(p,root,True)[0],"workflow":workflow(p,cfg,True)[0],"journey":journey(p,cfg,True)[0],"practice":mpractice(p,cfg),"toolkit":mtoolkit(p,skills),"activity":mactivity(p,root),"github":mgithub(p,root),"leetcode":mleetcode(p,root),"kaggle":mkaggle(p,root),"rss":mblog(p,root),"research":mresearch(p,cfg)}
        if articles:
            for i,item in enumerate(articles):mobile[f"article-{i+1}"]=marticle(p,item,i)
        else:mobile["article-1"]=mlist(p,"Supernova",[("Latest writing",["RSS feed unavailable; visit the blog."])])
        for key,svg in mobile.items():
            svg=re.sub(r'<desc id="desc">.*?</desc>',lambda m:f'<desc id="desc">{xml(pairs[key][1])}</desc>',svg,count=1)
            atomic(root/"assets"/theme/f"folio-{key}-mobile.svg",svg)
        for name,(svg,alt) in pairs.items():
            atomic(root/"assets"/theme/f"folio-{name}.svg",svg)
            if name in assets and assets[name]!=alt:raise ProviderError("Theme alternative text mismatch")
            assets[name]=alt
    def pic(key,small=False):return picture(key,assets[key],small)
    navrow='<p align="center">\n'+'\n'.join(linked(pic("link-"+key,True),cfg["links"][key]) for key,_ in links)+'\n</p>'
    intro=pic("hero")+"\n\n"+navrow+"\n\n"+pic("ticker")
    skills_block=pic("practice")+"\n\n"+pic("workflow")+"\n\n"+pic("journey")+"\n\n"+details("Full technical toolkit",[pic("toolkit")])
    provider_sections=[("GitHub contribution analytics","github","github"),("LeetCode performance analytics","leetcode","leetcode"),("Kaggle activity","kaggle","kaggle"),("Supernova publication analytics","rss","supernova")]
    activity=pic("activity")+"\n\n"+"\n\n".join(details(label,[linked(pic(key),cfg["links"][link])]) for label,key,link in provider_sections)
    if articles:
        cards=[linked(pic(f"article-{i+1}"),safe_url(item["url"],{"supernova.hashnode.dev"})) for i,item in enumerate(articles)]
        writing=cards[0]+("\n\n"+details("Earlier writing",cards[1:]) if len(cards)>1 else "")
    else:writing=linked(pic("article-1"),cfg["links"]["supernova"])
    values={"intro":intro,"skills":skills_block,"activity":activity,"supernova":writing,"research":linked(pic("research"),cfg["research"]["url"])}
    for key in BLOCKS:content=managed_replace(content,key,values[key])
    atomic(root/"README.md",content)
