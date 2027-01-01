"""Compatibility entry point. Render from existing snapshots; do not fetch or push."""
from scripts.render import render_all
from scripts.validate import validate
if __name__=="__main__":
    render_all()
    validate()
