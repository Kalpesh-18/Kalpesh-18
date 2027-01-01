import random
A='assets/magic/';random.seed(7)
G,I,P,T,R,V='#f4c95d','#f5efff','#161233','#4fd1c5','#e8637a','#9d7bff'
def svg(n,h,body,title):
    stars=''.join(f'<circle class="tw" cx="{random.randint(8,892)}" cy="{random.randint(8,h-8)}" r="{random.choice([.8,1.2,1.8])}" fill="{I}" style="animation-delay:-{random.random()*4:.1f}s"/>' for _ in range(h//6))
    css='text{font-family:Georgia,serif}.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.1}}.fl{animation:fl 5s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-10px)}}.gr{transform-box:fill-box;animation:gr 2.5s ease-out both}@keyframes gr{from{transform:scale(0)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    open(A+n+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" role="img" aria-label="{title}"><style>{css}</style><rect width="900" height="{h}" rx="18" fill="{P}"/>{stars}{body}</svg>')
def t(x,y,s,z=18,c=I,a='middle'): return f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}">{s}</text>'
# hero: moon, academy skyline, lanterns, paper owl
b=f'<circle cx="760" cy="80" r="46" fill="{I}"/><circle cx="742" cy="68" r="42" fill="{P}"/>'
b+='<path fill="#0a0820" d="M0 320V270L90 255V190L115 140L140 190V250H210V215H250V160L280 95L310 160V240H390V200L415 165L440 200V265L560 250V205L590 150L620 205V255L720 280L900 250V320Z"/>'
for x,y in [(108,215),(272,185),(290,210),(410,225),(585,220),(600,240)]: b+=f'<rect class="tw" x="{x}" y="{y}" width="8" height="13" rx="4" fill="{G}"/>'
for i,(x,y) in enumerate([(70,70),(190,50),(640,130),(840,180),(520,40)]):
    b+=f'<g class="fl" style="animation-delay:-{i}s"><rect x="{x}" y="{y}" width="16" height="24" rx="7" fill="{G}" opacity=".85"/><circle cx="{x+8}" cy="{y+12}" r="22" fill="{G}" opacity=".12"/></g>'
b+=f'<g><animateMotion dur="14s" repeatCount="indefinite" path="M-60 130C200 30 500 190 960 70"/><path fill="{I}" d="M0 0L-30 -14L-20 4ZM0 0L30 -14L20 4Z"><animateTransform attributeName="transform" type="scale" values="1 1;1 -.5;1 1" dur=".8s" repeatCount="indefinite"/></path><ellipse rx="9" ry="13" fill="{I}"/><circle cx="-4" cy="-5" r="2.5" fill="{P}"/><circle cx="4" cy="-5" r="2.5" fill="{P}"/></g>'
b+=t(450,105,'Kalpesh Ahire',52,G)+t(450,140,'Data scientist and apprentice of machine sorcery',20)
svg('hero',320,b,'Kalpesh Ahire, data scientist')
# potions: one flask per domain
b=t(450,40,'The potion shelf',26,G)
for i,(n,s,c) in enumerate([('Data and signals','Time series, PHM',T),('Machine learning','PyTorch, XGBoost',V),('Agentic AI','LLMs, RAG, agents',R),('Cloud and MLOps','Azure, Docker, K8s',G)]):
    x=120+i*220
    d=f'M{x-14} 70V115C{x-70} 135 {x-65} 220 {x} 220S{x+70} 135 {x+14} 115V70Z'
    b+=f'<clipPath id="c{i}"><path d="{d}"/></clipPath><g clip-path="url(#c{i})"><rect class="fl" x="{x-70}" y="150" width="140" height="90" fill="{c}"/>'
    b+=''.join(f'<circle cx="{x+k*17-17}" r="{3+k}" fill="{I}" opacity=".7"><animate attributeName="cy" values="215;90" dur="{2+k*.6}s" repeatCount="indefinite"/></circle>' for k in range(3))
    b+=f'</g><path d="{d}" fill="none" stroke="{I}" stroke-width="3"/>'+t(x,252,n,18)+t(x,275,s,14,c)
svg('potions',295,b,'Skills: data and signals, machine learning, agentic AI, cloud and MLOps')
# quest orbs: LeetCode
b=t(450,40,'Duels won: 343 LeetCode problems',26,G)
for i,(n,v,tot,c) in enumerate([('Easy',125,983,T),('Medium',187,2168,G),('Hard',31,1006,R)]):
    x=200+i*250
    b+=f'<circle cx="{x}" cy="130" r="58" fill="none" stroke="#3a3366" stroke-width="12"/><circle cx="{x}" cy="130" r="58" fill="none" stroke="{c}" stroke-width="12" stroke-linecap="round" pathLength="100" stroke-dasharray="{v/tot*100:.1f} 100" transform="rotate(-90 {x} 130)"><animate attributeName="stroke-dasharray" from="0 100" to="{v/tot*100:.1f} 100" dur="2.5s"/></circle>'+t(x,140,v,30)+t(x,220,f'{n}, of {tot:,}',16,c)
b+=t(450,255,'Contest rating 1434 across 13 contests',16)
svg('duels',275,b,'LeetCode: 125 easy, 187 medium, 31 hard solved; rating 1434')
import json,re
# quest board: real repositories
b=t(450,42,'The quest board',26,G)
for i,(n,a,c,icon) in enumerate([('Verifiable credentials','Blockchain seals of proof',T,'M0 -22L20 -10V12L0 24L-20 12V-10Z'),('Finger to note','Multimodal music transcription',V,'M-8 16a8 7 0 1 1 8 -6V-22L18 -14V-7L5 -12V10'),('Password manager','Django and React vault',R,'M-16 -2H16V22H-16ZM-10 -2V-12a10 10 0 0 1 20 0V-2')]):
    x=160+i*290
    b+=f'<g class="fl" style="animation-delay:-{i*1.6}s"><rect x="{x-130}" y="68" width="260" height="170" rx="14" fill="#221c4d" stroke="{c}" stroke-width="2"/><path d="{icon}" transform="translate({x} 118)" fill="none" stroke="{c}" stroke-width="3"/>'+t(x,185,n,19)+t(x,212,a,14,c)+'</g>'
svg('quests',260,b,'Projects: verifiable credentials, finger to note transcription, password manager')
# rune calendar from the contribution snapshot
raw=json.load(open('../p/data/snapshots/github-calendar.json'))
days={}
def walk(o):
    if isinstance(o,dict):
        d=o.get('date');c=o.get('count',o.get('contributionCount'))
        if d and c is not None: days[d]=c
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
days=raw['data']['days']
vals=[days[k] for k in sorted(days)][-371:]
b=t(450,38,'The rune calendar',26,G)
for i,v in enumerate(vals):
    x,y=27+(i//7)*16,60+(i%7)*16
    b+=f'<rect class="{"gr" if v else ""}" x="{x}" y="{y}" width="12" height="12" rx="3" fill="{G if v else "#2b2558"}"/>'
b+=f'<circle r="7" fill="{T}" opacity=".8"><animateMotion dur="12s" repeatCount="indefinite" path="M20 100C220 40 320 190 480 110S740 40 880 130"/></circle>'
svg('runes',195,b,'GitHub contribution calendar')
