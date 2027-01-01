from __future__ import annotations
import datetime as dt
import math
import re
from pathlib import Path
from .common import ROOT, ProviderError, atomic, config, read_json, load_snapshot, markdown, xml, safe_url, safe_xml

NS = "http://www.w3.org/2000/svg"
PALETTES = ("light","dark")
BLOCKS = ("skills","github","leetcode","kaggle","supernova")

def svg_document(w,h,title,desc,body,p, style=""):
    return f'''<svg xmlns="{NS}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title desc">
<title id="title">{xml(title)}</title><desc id="desc">{xml(desc)}</desc>
<style>text{{font-family:system-ui,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;fill:{p["fg"]}}}.mono{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}{style}</style>
<rect width="{w}" height="{h}" rx="10" fill="{p["bg"]}"/>
{body}
</svg>
'''

def text(x,y,value,size=22,color=None,weight=500,anchor="start",extra=""):
    fill=f' fill="{color}" style="fill:{color}"' if color else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{fill} {extra}>{xml(value)}</text>'

def hero(p,theme,name):
    # A single cinematic composition with static fallback, standalone and script-free.
    dark=theme=="dark"; bg1="#102027" if dark else "#e4eee5"; bg2="#1c4345" if dark else "#b8d8c9"
    fg="#eef5ed" if dark else "#173b3a"; soft="#c8e1d9" if dark else "#38615c"; teal="#a9dfd0" if dark else "#276f69"; glass="#80c4b0" if dark else "#438e82"; gold="#f2c88f" if dark else "#98602c"; edge="#4b8b89" if dark else "#69968b"
    parts = [f'''<defs>
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2=".65"><stop stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient>
    <linearGradient id="glassA" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{teal}" stop-opacity=".57"/><stop offset="1" stop-color="{glass}" stop-opacity=".09"/></linearGradient>
    <linearGradient id="glassB" x1="0" y1="1" x2="1" y2="0"><stop stop-color="{glass}" stop-opacity=".42"/><stop offset="1" stop-color="{teal}" stop-opacity=".08"/></linearGradient>
    <radialGradient id="aura"><stop stop-color="{teal}" stop-opacity=".30"/><stop offset="1" stop-color="{teal}" stop-opacity="0"/></radialGradient>
    <pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{edge}" opacity=".60"/></pattern>
    <clipPath id="heroClip"><rect width="920" height="340" rx="10"/></clipPath>
    </defs><g clip-path="url(#heroClip)"><rect width="920" height="340" fill="url(#heroBg)"/>
    <rect x="455" y="0" width="465" height="340" fill="url(#dots)" opacity=".35"/>
    <circle cx="716" cy="170" r="196" fill="url(#aura)"/>
    <g fill="none" stroke="{edge}" stroke-width=".9" opacity=".52">
    <circle cx="716" cy="170" r="128" stroke-dasharray="3 7"/>
    <ellipse cx="716" cy="170" rx="166" ry="73" transform="rotate(-30 716 170)"/>
    <ellipse cx="716" cy="170" rx="166" ry="73" transform="rotate(35 716 170)"/>
    <path d="M502 247L716 325L934 231 M502 209L716 287L934 193 M502 171L716 249L934 155 M550 224L765 302 M609 205L824 281 M668 185L884 259 M726 166L938 240"/>
    </g>
    <g class="prism" stroke-linejoin="round">
      <polygon points="716,47 824,111 824,233 716,297 608,233 608,111" fill="none" stroke="{edge}" opacity=".65"/>
      <polygon points="716,69 804,121 716,174 628,121" fill="url(#glassA)" stroke="{teal}" stroke-width="1.6"/>
      <polygon points="628,121 716,174 716,270 628,218" fill="url(#glassB)" stroke="{teal}" stroke-width="1.3"/>
      <polygon points="716,174 804,121 804,218 716,270" fill="url(#glassA)" stroke="{teal}" stroke-width="1.6"/>
      <polygon points="716,86 785,127 716,168 647,127" fill="url(#glassB)" stroke="{edge}"/>
      <path d="M647 127L647 210L716 250L785 210V127M716 168V250M628 121L804 218M804 121L628 218M716 69V270" stroke="{teal}" opacity=".4" fill="none"/>
      <polygon points="716,126 758,151 758,199 716,224 674,199 674,151" fill="{teal}" fill-opacity=".14" stroke="{teal}" stroke-width="1.4"/>
      <path d="M674 151L716 175L758 151M716 175V224" stroke="{teal}" stroke-width="1.3" fill="none"/>
      <circle cx="716" cy="175" r="22" stroke="{teal}" opacity=".45" fill="none"/>
      <circle cx="716" cy="175" r="10" fill="{gold}" opacity=".9"/>
    </g>
    <g fill="none" stroke-linecap="round">
      <path d="M474 83H539Q568 83 589 109L716 175M474 168H574L716 175M474 257H539Q572 257 594 220L716 175" stroke="{teal}" stroke-width="1.4" opacity=".7"/>
      <path class="stream" d="M474 83H539Q568 83 589 109L716 175M474 168H574L716 175M474 257H539Q572 257 594 220L716 175" stroke="{teal}" stroke-width="3" stroke-dasharray="12 65"/>
      <path d="M716 175L816 124L919 66M716 175L840 175H919M716 175L815 224L919 287" stroke="{gold}" stroke-width="1.8" opacity=".7"/>
      <path class="stream outgoing" d="M716 175L816 124L919 66M716 175L840 175H919M716 175L815 224L919 287" stroke="{gold}" stroke-width="3" stroke-dasharray="12 65"/>
    </g>
    <g class="orbit"><circle cx="716" cy="42" r="4" fill="{gold}"/><circle cx="716" cy="298" r="2.7" fill="{teal}"/></g>
    </g>''']
    parts.extend([text(34,44,"AI ENGINEERING  /  MACHINE LEARNING  /  DATA SCIENCE",16,soft,600,extra='class="mono"'),
                  text(34,119,name.split()[0],68,fg,700),text(35,178," ".join(name.split()[1:])+".",68,fg,700),
                  text(37,231,"I build AI and ML systems",27,fg,500),text(37,265,"for documents, data and sensor signals.",22,soft,450),
                  text(37,310,"From raw information to intelligent decisions.",17,soft,450)])
    # Labels are decorative, not claimed observations.
    for y,label in [(76,"DOCUMENTS"),(161,"DATA"),(250,"SIGNALS")]:
        parts.append(text(478,y,label,11,soft,500,extra='class="mono"'))
    css="""
    .stream{animation:flow 4.8s linear 1 both}.outgoing{animation-duration:4.4s}
    .orbit{transform-origin:716px 170px;animation:orb 4.8s linear 1 both}
    .prism{transform-origin:716px 175px;animation:float 4.8s ease-in-out 1 both}
    @keyframes flow{to{stroke-dashoffset:-77}}
    @keyframes orb{to{transform:rotate(360deg)}}
    @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
    @media (prefers-reduced-motion:reduce){.stream,.orbit,.prism{animation:none!important}}
    """
    return svg_document(920,340,f"{name} — Kinetic Intelligence","Illustrated glass prism with three animated information streams; decorative, not measured data.","".join(parts),p,css)

def domain_map(p,skills):
    body=[]
    labels=[(d["short"],d["summary"]) for d in skills["domains"]]
    if len(labels)!=4: raise ProviderError("Domain artwork requires four domains")
    for i,(label,sub) in enumerate(labels):
        x=16+(i%2)*364;y=16+(i//2)*106
        body.append(f'<rect x="{x}" y="{y}" width="348" height="92" rx="8" fill="{p["panel"]}" stroke="{p["edge"]}"/>')
        a=x+22;b=y+24;c=p["teal"] if i%2==0 else p["gold"]
        if i==0: body.append(f'<path d="M{a} {b+21}l8 -2 6 9 8 -26 8 33 8 -21 8 7 8 -3" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
        elif i==1:
            for k,height in enumerate([13,26,38,27,16]): body.append(f'<rect x="{a+10*k}" y="{b+40-height}" width="7" height="{height}" rx="2" fill="{c}"/>')
        elif i==2:
            body.append(f'<path d="M{a+5} {b+8}L{a+27} {b+20}L{a+50} {b+6}M{a+27} {b+20}L{a+50} {b+36}M{a+27} {b+20}L{a+5} {b+35}" stroke="{c}" stroke-width="2" fill="none"/>')
            for xx,yy in [(5,8),(27,20),(50,6),(50,36),(5,35)]: body.append(f'<circle cx="{a+xx}" cy="{b+yy}" r="4.5" fill="{c}"/>')
        else:
            for k in range(3): body.append(f'<path d="M{a+26} {b+8+k*11}l25 11 -25 11 -25 -11Z" fill="none" stroke="{c}" stroke-width="2"/>')
        body.append(text(x+89,y+36,label,19,p["fg"],650))
        body.append(text(x+89,y+63,sub,14,p["muted"],400))
    return svg_document(744,228,"Technical universe","Four domains: data and signal intelligence, machine learning, generative and agentic AI, data and cloud engineering.","".join(body),p)

def icon_grid(p,root,skills):
    body=[]; items=skills["icons"]; cols=3; rows=math.ceil(len(items)/cols)
    for i,(slug,label) in enumerate(items):
        f=root/"assets/icons"/f"{slug}.svg"
        if not f.is_file(): raise ProviderError(f"Missing vetted icon: {slug}")
        icon=safe_xml(f.read_bytes())
        paths=icon.findall(f"{{{NS}}}path")
        if not paths or icon.attrib.get("viewBox")!="0 0 24 24":
            raise ProviderError("Unexpected icon format")
        x=16+(i%cols)*242;y=14+(i//cols)*54
        body.append(f'<rect x="{x}" y="{y}" width="226" height="44" rx="5" fill="{p["panel"]}"/>')
        body.append(f'<g transform="translate({x+12} {y+9}) scale(1.08)" fill="{p["teal"]}">')
        for path in paths:
            body.append(f'<path d="{xml(path.attrib["d"])}"/>')
        body.append("</g>")
        body.append(text(x+53,y+28,label,18,p["fg"],500))
    return svg_document(744,rows*54+18,"Selected technology stack","Selected technology logos from the Simple Icons project. Complete stack is listed in text.","".join(body),p)

def heatmap(p,data,title,label,animate=False):
    days=data["days"]; start=dt.date.fromisoformat(data["from"]); end=dt.date.fromisoformat(data["to"])
    first=start-dt.timedelta(days=(start.weekday()+1)%7); cols=(end-first).days//7+1
    cell=12; gap=2; x0=35; y0=82; width=max(800,x0+cols*(cell+gap)+22)
    body=[text(22,32,title,25,p["fg"],650),text(22,53,label,14,p["muted"],450)]
    months={}
    for day_s,n in sorted(days.items()):
        day=dt.date.fromisoformat(day_s);d=(day-first).days;row=d%7;col=d//7
        if day.day<=7 and day.day>=1 and (day.year,day.month) not in months: months[(day.year,day.month)]=col
        level=0 if n==0 else 1 if n==1 else 2 if n<=3 else 3 if n<=7 else 4
        body.append(f'<rect x="{x0+col*(cell+gap)}" y="{y0+row*(cell+gap)}" width="{cell}" height="{cell}" rx="2" fill="{p["heat"][level]}"><title>{day_s}: {n}</title></rect>')
    last=-20
    for (year,month),col in months.items():
        if col-last>=4:
            body.append(text(x0+col*(cell+gap),y0-5,dt.date(year,month,1).strftime("%b"),11,p["muted"],400));last=col
    for idx,t in [(1,"Mon"),(3,"Wed"),(5,"Fri")]:
        body.append(text(5,y0+idx*(cell+gap)+10,t,10,p["muted"],400))
    for i,t in enumerate(["0","1","2–3","4–7","8+"]):
        x=width-265+i*50
        body.append(f'<rect x="{x}" y="194" width="12" height="12" rx="2" fill="{p["heat"][i]}"/>');body.append(text(x+16,204,t,12,p["muted"],450))
    body.append(text(22,204,f"{data['from']} — {data['to']}",12,p["muted"],450))
    css=""
    if animate:
        body.append(f'<g class="scan" opacity=".75"><rect x="{x0}" y="{y0-1}" width="2.4" height="{7*(cell+gap)}" rx="1" fill="{p["gold"]}"/></g>')
        css=f".scan{{animation:replay 4.8s ease-in-out 1 both}}@keyframes replay{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:.8}}92%{{opacity:.8}}100%{{transform:translateX({cols*(cell+gap)-gap-2}px);opacity:0}}}}@media (prefers-reduced-motion:reduce){{.scan{{animation:none!important;opacity:0}}}}"
    return svg_document(width,222,title,f"{label}; count per day. Full date range {data['from']}–{data['to']}. Color legend: 0, 1, 2–3, 4–7, 8 or more.","".join(body),p,css)

def language_chart(p,data):
    data_rows=list(data["languages"].items())
    if data["no_primary_language"]: data_rows.append(("No primary language",data["no_primary_language"]))
    data_rows.sort(key=lambda kv:(-kv[1],kv[0]))
    # Keep all common entries; aggregate the tail only when needed.
    if len(data_rows)>10:
        data_rows=data_rows[:9]+[("Other / unclassified",sum(n for _,n in data_rows[9:]))]
    w=744;h=82+len(data_rows)*31;body=[text(25,31,"Repository languages",25,p["fg"],650),text(25,54,"Original public repositories by primary language (not proficiency)",14,p["muted"],400)]
    max_count=max([n for _,n in data_rows]+[1])
    for i,(label,n) in enumerate(data_rows):
        y=67+i*31
        body.extend([text(26,y+19,label[:26],17,p["fg"],500),
                     f'<rect x="253" y="{y+3}" width="416" height="17" rx="3" fill="{p["panel"]}"/>',
                     f'<rect x="253" y="{y+3}" width="{416*n/max_count:.2f}" height="17" rx="3" fill="{p["teal"]}"/>',
                     text(715,y+19,str(n),17,p["fg"],650,"end")])
    return svg_document(w,h,"Repository languages","Public original repository counts by each primary language; not code volume or skill level.","".join(body),p)

def leetcode_chart(p,d):
    all_=d["difficulty"]["all"]
    body=[text(24,32,"Problem solving",25,p["fg"],650),text(24,93,str(all_["solved"]),48,p["fg"],700),text(204,87,"problems solved",23,p["muted"],500),text(204,108,f"of {all_['available']:,} listed",15,p["muted"],400)]
    colors=[p["teal"],p["gold"],p["violet"]]
    start=24; total=all_["solved"]
    for key,color in zip(("easy","medium","hard"),colors):
        n=d["difficulty"][key]["solved"]
        width=696*n/max(total,1)
        body.append(f'<rect x="{start:.2f}" y="127" width="{width:.2f}" height="14" fill="{color}"/>');start+=width
    for i,(key,color) in enumerate(zip(("easy","medium","hard"),colors)):
        v=d["difficulty"][key];x=24+i*239
        body.extend([f'<rect x="{x}" y="166" width="8" height="8" rx="1" fill="{color}"/>',text(x+15,174,key.title(),17,p["muted"],600),text(x,207,str(v["solved"]),30,p["fg"],700),text(x,230,f"of {v['available']:,} available",14,p["muted"],450)])
    return svg_document(744,250,"LeetCode problem solving","Difficulty distribution among unique solved problems; denominators are questions listed by the platform.","".join(body),p)

def contest_chart(p,history):
    history=history["contests"]
    if not history: return None
    dates=[dt.date.fromisoformat(x["date"]) for x in history];values=[x["rating"] for x in history]
    low=math.floor((min(values)-20)/50)*50; high=math.ceil((max(values)+20)/50)*50
    if high-low<100: high=low+100
    x0=76;y0=69;w=638;h=140
    total=max((dates[-1]-dates[0]).days,1)
    points=[(x0+(date-dates[0]).days/total*w,y0+h-(v-low)/(high-low)*h) for date,v in zip(dates,values)]
    body=[text(24,31,"Contest rating history",25,p["fg"],650),text(24,53,"Attended contests · chronological spacing",14,p["muted"],400)]
    for j in range(3):
        val=low+(high-low)*j/2;y=y0+h-(h*j/2)
        body.extend([f'<line x1="{x0}" y1="{y}" x2="{x0+w}" y2="{y}" stroke="{p["edge"]}" stroke-width="1"/>',text(x0-10,y+4,f"{val:.0f}",13,p["muted"],450,"end")])
    if len(points)>1:
        body.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in points)}" stroke="{p["gold"]}" stroke-width="2.7" stroke-linejoin="round" fill="none"/>')
    for (x,y),datum in zip(points,history):
        body.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{p["gold"]}"><title>{xml(datum["date"])}: {datum["rating"]:.2f}</title></circle>')
    body.append(text(x0,237,dates[0].isoformat(),13,p["muted"]))
    if dates[-1]!=dates[0]: body.append(text(x0+w,237,dates[-1].isoformat(),13,p["muted"],400,"end"))
    body.append(text(24,268,f"Latest {values[-1]:.0f} · Highest recorded {max(values):.0f} · {len(values)} contests",17,p["fg"],600))
    return svg_document(744,286,"LeetCode contest rating history",f"Rating after {len(values)} attended contests, latest {values[-1]:.0f}, highest {max(values):.0f}.","".join(body),p)

def picture(name,alt):
    # Separate variants; README itself remains plain Markdown/allowed HTML.
    return f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/{name}.svg">\n  <source media="(prefers-color-scheme: light)" srcset="./assets/light/{name}.svg">\n  <img alt="{xml(alt)}" src="./assets/light/{name}.svg" width="100%">\n</picture>'

def snap(root,key):
    s=load_snapshot(root,key)
    return (s["data"],s["observed_on"]) if s else (None,None)

def generate_assets(root):
    cfg=config(root);skills=read_json(root/"config/skills.json");themes=read_json(root/"config/theme.json")
    gh,_=snap(root,"github-profile");cal,_=snap(root,"github-calendar")
    lc,_=snap(root,"leetcode");history,_=snap(root,"leetcode-history")
    generated=set()
    for theme in PALETTES:
        p=themes[theme]; assets={
            "hero":hero(p,theme,cfg["name"]),
            "domains":domain_map(p,skills),
            "technologies":icon_grid(p,root,skills)}
        if gh: assets["github-languages"]=language_chart(p,gh)
        if cal: assets["github-calendar"]=heatmap(p,cal,"Contribution replay",f"{cal['total']} visible contributions · {cal['active_days']} active days",True)
        if lc: assets["leetcode-solved"]=leetcode_chart(p,lc)
        if history:
            assets["leetcode-activity"]=heatmap(p,history,"Submission activity",f"{history['submissions']} recorded submissions · {history['active_days']} active days",False)
            contest=contest_chart(p,history)
            if contest: assets["leetcode-contests"]=contest
        for key,content in assets.items():
            path=root/"assets"/theme/f"{key}.svg";atomic(path,content);generated.add(str(path.relative_to(root)))
    return generated

def count(x): return f"{x:,}"
def pct(a,b): return f"{a*100/b:.1f}%" if b else "Not available"

def skills_section(root):
    s=read_json(root/"config/skills.json")
    rows=[picture("domains","Technical expertise across data and signals, machine learning, agentic AI, and cloud engineering"),"",
          picture("technologies","Selected technology logos"),""]
    for g in s["groups"]:
        rows.append(f"- **{markdown(g['label'])}:** {markdown(' · '.join(g['items']))}")
    return "\n".join(rows)

def github_section(root):
    d,day=snap(root,"github-profile");cal,cday=snap(root,"github-calendar");types,tday=snap(root,"github-types")
    if not d and not cal: return "[GitHub profile](https://github.com/Kalpesh-18) — public metrics will appear when the data source is available."
    out=[]
    if cal:
        out.extend([picture("github-calendar",f"Contribution calendar: {cal['total']} visible contributions on {cal['active_days']} active days"),"",
                    f"**{count(cal['total'])} visible contributions** · {count(cal['active_days'])} active days · Longest streak: {cal['longest_streak']} {'day' if cal['longest_streak']==1 else 'days'} · Most active day: {cal['most_active_day']} contributions","",
                    f"Calendar range: {cal['from']} to {cal['to']} · observed {cday}. Visible contributions may include anonymous counts shared in GitHub settings; no private repository details.",""])
    if d:
        out.extend(["| Repositories & community | Count |","| :-- | --: |"])
        for key,label in [("public_repositories","Public repositories"),("original_repositories","Original (non-fork) repositories"),("forked_repositories","Forked repositories"),("stars_received_originals","Stars received on original public repositories"),("forks_received_originals","Forks received on original public repositories"),("followers","Followers"),("following","Following"),("archived_public_repositories","Archived public repositories")]:
            out.append(f"| {label} | {count(d[key])} |")
        out.extend(["",picture("github-languages","Primary languages of original public repositories"),""])
        languages=sorted(d["languages"].items(),key=lambda pair:(-pair[1],pair[0]))
        if d["no_primary_language"]: languages.append(("No primary language",d["no_primary_language"]))
        out.extend(["**Primary languages (repository counts):** "+markdown(" · ".join(f"{label} {n}" for label,n in languages)), "",f"*Repository figures observed {day}. Primary-language counts are not lines of code or proficiency.*",""])
    if types:
        out.extend(["**Contribution categories** (visible authenticated API aggregates)", "", "| Activity | Count |","| :-- | --: |"])
        for k,label in [("commits","Commits"),("pull_requests","Pull requests"),("issues","Issues"),("reviews","Pull request reviews"),("repositories_created","Repositories created"),("restricted_aggregate","Anonymous restricted contributions (if shared)")]:
            out.append(f"| {label} | {count(types[k])} |")
        out.extend(["",f"*Categories observed {tday}; collection range {types['from']} to {types['to']}. They are not necessarily additive with the calendar total.*"])
    else:
        out.append("*Commit, pull request, issue and review counts are added when the repository's GitHub Actions token can query the visible contribution collection.*")
    return "\n".join(out).strip()

def leetcode_section(root):
    d,day=snap(root,"leetcode");h,hday=snap(root,"leetcode-history")
    out=[]
    if d:
        a=d["difficulty"]["all"]
        out.extend([picture("leetcode-solved",f"{a['solved']} LeetCode problems solved by difficulty"),"",
                    "| Problem-solving metric | Count |","| :-- | --: |",
                    f"| Unique problems solved | {count(a['solved'])} |",
                    f"| Unique problems attempted | {count(a['attempted'])} |",
                    f"| Attempted, not yet solved | {count(a['attempted']-a['solved'])} |",
                    f"| Accepted submissions | {count(a['accepted_submissions'])} |",
                    f"| Recorded submissions | {count(a['submissions'])} |",
                    f"| Accepted / recorded submissions | {pct(a['accepted_submissions'],a['submissions'])} |",
                    f"| Public badges | {count(d['badge_count'])} |","",
                    "| Difficulty | Solved | Listed |","| :-- | --: | --: |"])
        for key in ("easy","medium","hard"):
            v=d["difficulty"][key];out.append(f"| {key.title()} | {count(v['solved'])} | {count(v['available'])} |")
        out.extend(["",f"*Public profile figures observed {day}. Submission ratio is computed from accepted / recorded submissions, not a claim about LeetCode's headline acceptance rate.*"])
        if d["badge_names"]: out.extend(["",f"**Badge types:** {markdown(' · '.join(d['badge_names']))}"])
        if "contest" in d:
            c=d["contest"]
            out.extend(["","### Contest activity","",f"**{c['rating']:.2f} rating** · {count(c['attended'])} contests attended · Global rank {count(c['global_rank'])} of {count(c['participants'])} · Top {c['top_percent']:.1f}% (platform reported)"])
    else: out.append("Public problem-solving statistics are currently unavailable.")
    if h:
        if h["contests"]:
            best=max(h["contests"],key=lambda x:x["rating"])
            out.extend(["",picture("leetcode-contests","Rating history from attended LeetCode contests"),"",
                        f"**Highest recorded rating:** {best['rating']:.2f} ({best['date']}) · {len(h['contests'])} attended contests in history.", ""])
        out.extend(["","### Submission calendar","",picture("leetcode-activity",f"{h['submissions']} recorded submissions across {h['active_days']} active days"),"",
                    f"**{count(h['submissions'])} submissions** · {count(h['active_days'])} active days in the displayed 365-day window.",
                    f"*History observed {hday}; dates {h['from']} to {h['to']} (UTC dates).*"])
    out.extend(["","[Explore my LeetCode profile](https://leetcode.com/kalpesh-ahire18/)"])
    return "\n".join(out)

def kaggle_section(root):
    d,day=snap(root,"kaggle-datasets");n,nday=snap(root,"kaggle-notebooks");p,pday=snap(root,"kaggle-profile")
    out=["I use Kaggle to explore machine learning, competitions and experimentation.","","| Public activity | Count / availability |","| :-- | :-- |"]
    out.append(f"| Profile | {'Verified public profile · '+pday if p else 'Open profile'} |")
    out.append(f"| Public datasets returned | {count(d['public_count'])} · observed {day} |" if d else "| Public datasets | Not available |")
    if d:
        for k in ("votes","downloads","views"):
            if k in d: out.append(f"| Dataset {k} | {count(d[k])} |")
    out.append(f"| Public notebooks returned | {count(n['public_count'])} · observed {nday} |" if n else "| Public notebooks | Public listing not available without authentication |")
    if n:
        for k in ("votes","views"):
            if k in n: out.append(f"| Notebook {k} | {count(n[k])} |")
    out.append("| Competition ranks / medals | Not verified by available public endpoints |")
    out.extend(["","[Explore my Kaggle profile](https://www.kaggle.com/kalpeshahire)"])
    return "\n".join(out)

def supernova_section(root):
    d,day=snap(root,"supernova")
    out=[]
    if d:
        out.extend([f"**{count(d['feed_articles'])} articles in the RSS feed** · {count(d['unique_tags'])} distinct topic tags · Latest: {d['latest_published']}","",
                    "### Latest articles",""])
        for a in d["articles"]:
            url=safe_url(a["url"],{"supernova.hashnode.dev"})
            # Angle-delimited Markdown URLs protect parentheses in URLs; link target is allowlisted.
            reading=f" · ~{a['estimated_minutes']} min read (estimated)" if "estimated_minutes" in a else ""
            tags=" · "+markdown(" / ".join(a["tags"][:3])) if a["tags"] else ""
            out.append(f"- [{markdown(a['title'])}](<{url}>) — {a['published']}{reading}{tags}")
        out.extend(["", "**Topics:** "+markdown(" · ".join(t["tag"] for t in d["top_tags"])),
                    "",f"*RSS snapshot observed {day}; feed totals may exclude older archived posts. Reading time is estimated from feed text.*"])
    else: out.append("Latest articles will be listed when the Supernova feed is available.")
    out.extend(["","[Read all articles on Supernova](https://supernova.hashnode.dev/)"])
    return "\n".join(out)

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

def render_readme(root):
    path=root/"README.md";content=path.read_text(encoding="utf-8")
    generators={"skills":skills_section,"github":github_section,"leetcode":leetcode_section,"kaggle":kaggle_section,"supernova":supernova_section}
    for key,fn in generators.items():
        content=managed_replace(content,key,fn(root))
    atomic(path,content)

def render_all(root=ROOT):
    # Verify boundaries before creating any assets.
    content=(root/"README.md").read_text(encoding="utf-8")
    validate_managed_boundaries(content)
    generate_assets(root)
    render_readme(root)
