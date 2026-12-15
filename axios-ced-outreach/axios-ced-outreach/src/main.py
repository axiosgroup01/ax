import argparse, yaml
from dotenv import load_dotenv
from . import discover, enrich, export

def main():
    load_dotenv()
    cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
    ap = argparse.ArgumentParser(prog="axios-leads")
    ap.add_argument("cmd", choices=["discover", "enrich", "export", "run"])
    ap.add_argument("--limit", type=int, default=30, help="max leads per export file")
    a = ap.parse_args()
    if a.cmd in ("discover", "run"): discover.run(cfg)
    if a.cmd in ("enrich", "run"): enrich.run(cfg)
    if a.cmd in ("export", "run"): export.run(cfg, a.limit)

if __name__ == "__main__":
    main()
