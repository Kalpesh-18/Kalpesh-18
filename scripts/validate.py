"""Reject untrusted generated assets, broken paths, malformed markers and privacy regressions."""
from __future__ import annotations
import argparse
import re
from pathlib import Path
from .common import ROOT, ProviderError, config, load_snapshot, safe_xml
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

def validate(root=ROOT):
    config(root)
    content=(root/"README.md").read_text(encoding="utf-8")
    for pattern in PROHIBITED_README:
        if re.search(pattern,content):
            raise ProviderError("Disallowed personal contact information or social link")
    if re.search(r"(?im)^#+\s+(?:featured|selected|my|professional|internal) projects\b",content):
        raise ProviderError("Project showcase not allowed")
    validate_managed_boundaries(content)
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
