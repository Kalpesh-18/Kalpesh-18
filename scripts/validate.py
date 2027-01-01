"""Reject untrusted generated assets, broken paths, malformed markers and privacy regressions."""
from __future__ import annotations
import argparse
import re
from pathlib import Path
from html.parser import HTMLParser
from .common import ROOT, ProviderError, config, load_snapshot, safe_xml, safe_url
from .render import BLOCKS, validate_managed_boundaries

ALLOWED_SVG_TAGS={"svg","title","desc","style","g","defs","rect","circle","ellipse","line","path","polygon","polyline","text","linearGradient","radialGradient","stop","pattern","clipPath"}
PROHIBITED_README=[r"mailto:",r"(?i)https?://(?:www\.)?(?:twitter\.com|x\.com)/",r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"]

def validate_svg(path:Path):
    raw=path.read_bytes()
    if len(raw)>300_000:
        raise ProviderError(f"SVG size limit: {path.name}")
    root=safe_xml(raw)
    if root.tag!="{http://www.w3.org/2000/svg}svg" or "viewBox" not in root.attrib:
        raise ProviderError(f"Invalid SVG root: {path.name}")
    view=root.attrib["viewBox"].split()
    if len(view)!=4 or float(view[2])<=0 or float(view[3])<=0:
        raise ProviderError(f"Invalid SVG size: {path.name}")
    ids=set()
    for node in root.iter():
        tag=node.tag.split("}")[-1]
        if tag not in ALLOWED_SVG_TAGS:
            raise ProviderError(f"Unsafe SVG element: {tag}")
        for k,v in node.attrib.items():
            local=k.split("}")[-1].lower()
            if local.startswith("on") or local in ("href","src") or re.search(r"(?i)https?://|javascript:|data:",v):
                raise ProviderError("Unsafe SVG attribute")
            if local=="id":
                if v in ids: raise ProviderError("Duplicate SVG ID")
                ids.add(v)
        if tag=="style" and re.search(r"(?i)@import|url\s*\(|expression\s*\(",node.text or ""):
            raise ProviderError("Unsafe SVG CSS")
    for match in re.findall(r"url\(#([^)]+)\)",raw.decode()):
        if match not in ids:
            raise ProviderError("Dangling SVG definition")

class VisualProfile(HTMLParser):
    """Allow local themed graphics and independent native disclosures."""
    REQUIRED_LABELS={"Full technical toolkit","GitHub contribution analytics","LeetCode performance analytics","Kaggle activity","Supernova publication analytics"}
    LABELS=REQUIRED_LABELS|{"Earlier writing"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.labels=[];self.summary=None;self.pictures=0;self.images=0;self.sources=0;self.expected_sources=0
    def handle_data(self,data):
        if data.strip():
            if self.summary is None:raise ProviderError("Undesigned visible text")
            self.summary+=data
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        allowed={"picture":set(),"source":{"media","srcset"},"img":{"alt","src","width"},"a":{"href"},"p":{"align"},"details":set(),"summary":set(),"b":set()}
        if tag not in allowed or set(a)-allowed[tag]:raise ProviderError("Unexpected profile markup")
        if tag=="source":
            self.sources+=1
            if not self.stack or self.stack[-1]!="picture" or not re.fullmatch(r"\./assets/(?:light|dark)/folio-[a-z0-9-]+\.svg",a.get("srcset","")):raise ProviderError("Invalid source")
            if a.get("media") not in {"(prefers-color-scheme: dark)","(prefers-color-scheme: light)","(max-width: 700px) and (prefers-color-scheme: dark)","(max-width: 700px)"}:raise ProviderError("Invalid theme media")
        elif tag=="img":
            self.images+=1
            if not self.stack or self.stack[-1]!="picture" or not a.get("alt","").strip() or not re.fullmatch(r"\./assets/light/folio-[a-z0-9-]+\.svg",a.get("src","")):raise ProviderError("Invalid image")
            if a.get("width") not in {"130","100%"}:raise ProviderError("Invalid image width")
            self.expected_sources+=2 if a["width"]=="130" else 4
        else:
            if tag=="a":safe_url(a.get("href",""))
            if tag=="picture":self.pictures+=1
            if tag=="summary":
                if not self.stack or self.stack[-1]!="details" or self.summary is not None:raise ProviderError("Unexpected summary")
                self.summary=""
            if tag=="b" and self.summary is None:raise ProviderError("Plain text outside disclosure")
            self.stack.append(tag)
    def handle_endtag(self,tag):
        if not self.stack or self.stack.pop()!=tag:raise ProviderError("Unbalanced profile markup")
        if tag=="summary":
            label=(self.summary or "").strip()
            if label not in self.LABELS:raise ProviderError("Unexpected disclosure label")
            self.labels.append(label);self.summary=None
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)

def validate_visual_readme(content):
    p=VisualProfile();p.feed(content);p.close()
    if p.stack or not p.REQUIRED_LABELS<=set(p.labels)<=p.LABELS or len(p.labels)!=len(set(p.labels)) or not p.pictures or p.images!=p.pictures or p.sources!=p.expected_sources:
        raise ProviderError("Missing paired theme sources or disclosure labels")

def validate(root=ROOT):
    config(root)
    content=(root/"README.md").read_text(encoding="utf-8")
    for pattern in PROHIBITED_README:
        if re.search(pattern,content):
            raise ProviderError("Disallowed personal contact information or social link")
    if re.search(r"(?im)^#+\s+(?:featured|selected|my|professional|internal) projects\b",content):
        raise ProviderError("Project showcase not allowed")
    validate_managed_boundaries(content)
    validate_visual_readme(content)
    assets=re.findall(r'(?:src|srcset)="(\./assets/[^"]+\.svg)"',content)
    if not assets: raise ProviderError("No profile images")
    for asset in assets:
        path=(root/asset).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            raise ProviderError(f"Missing image: {asset}")
        validate_svg(path)
    # Theme parity: every referenced light asset has a dark counterpart.
    light={Path(a).name for a in assets if "/light/" in a}
    dark={Path(a).name for a in assets if "/dark/" in a}
    if light!=dark: raise ProviderError("Theme assets differ")
    for path in (root/"data/snapshots").glob("*.json"):
        load_snapshot(root,path.stem)
        raw=path.read_text(encoding="utf-8")
        # Normalized snapshots may not contain credentials or raw private repository records.
        if re.search(r'"(?:access_token|password|authorization|email|full_name|private_repository|owner)"\s*:',raw,re.I):
            raise ProviderError("Unexpected sensitive key in snapshot")
    print(f"Validated {len(set(assets))} referenced SVGs, {len(BLOCKS)} managed blocks, theme parity and privacy rules.")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=ROOT)
    args=parser.parse_args()
    validate(args.root)
