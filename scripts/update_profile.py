"""Refresh independent public sources, retain the last good snapshot, render, then validate."""
from __future__ import annotations
import argparse
import concurrent.futures
import tempfile
from pathlib import Path
from . import collectors as c
from .common import ROOT, HTTP, ProviderError, config, save_snapshot, load_snapshot
from .render import render_all
from .validate import validate

SOURCES={
    "github-profile":("GitHub public user and repository REST APIs",c.github_profile),
    "leetcode":("LeetCode public profile GraphQL",c.leetcode_main),
    "leetcode-history":("LeetCode public submission calendars and contest history",c.leetcode_history),
    "supernova":("Supernova public RSS feed",c.hashnode),
    "kaggle-profile":("Kaggle public profile",c.kaggle_identity),
    "kaggle-datasets":("Kaggle public datasets listing",lambda http,cfg:c.kaggle_listing(http,cfg,"datasets")),
    "kaggle-notebooks":("Kaggle public notebooks listing",lambda http,cfg:c.kaggle_listing(http,cfg,"notebooks")),
}

def one(key,cfg):
    http=HTTP()
    if key=="github-activity":
        return c.github_activity(http,cfg)
    source,fn=SOURCES[key]
    return {key:(source,fn(http,cfg))}

def collect(root,selected=None):
    cfg=config(root)
    wanted=sorted(set(selected or [*SOURCES,"github-activity"]))
    invalid=set(wanted)-set([*SOURCES,"github-activity"])
    if invalid: raise ProviderError("Unknown datasource")
    failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        pending={pool.submit(one,key,cfg):key for key in wanted}
        for future in concurrent.futures.as_completed(pending):
            key=pending[future]
            try:
                values=future.result()
                for name,(source,data) in values.items():
                    changed=save_snapshot(root,name,source,data)
                    print(f"{name}: {'updated' if changed else 'unchanged'}")
            except (ProviderError,ValueError,KeyError,TypeError,AttributeError,OverflowError) as exc:
                # No raw payload, URLs with secrets, or tracebacks in public Actions logs.
                recorded=load_snapshot(root,key) if key!="github-activity" else load_snapshot(root,"github-calendar")
                failures.append(key)
                print(f"{key}: unavailable; {'kept last verified snapshot' if recorded else 'no verified metric'}")
    return failures

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=ROOT)
    ap.add_argument("--render-only",action="store_true",help="Use verified snapshots without making network requests")
    ap.add_argument("--source",action="append",choices=[*SOURCES,"github-activity"],help="Refresh specific source(s)")
    ap.add_argument("--strict",action="store_true",help="Exit nonzero on refresh failure after preserving valid snapshots")
    args=ap.parse_args()
    failures=[] if args.render_only else collect(args.root,args.source)
    render_all(args.root)
    validate(args.root)
    if failures:
        print("Sources unavailable (not replaced with zeros): "+", ".join(sorted(failures)))
        if args.strict: return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
