"""Blender background entry point for the Zackdfilms modular pipeline."""
from __future__ import annotations
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from zackdfilms.pipeline import run_pipeline, save_report

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args(argv)
    with open(args.config, "r", encoding="utf-8") as stream:
        config = json.load(stream)
    report = run_pipeline(config)
    save_report(report, args.report)
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit(2)

if __name__ == "__main__":
    main()
