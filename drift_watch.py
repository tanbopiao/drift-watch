#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drift Watch — baseline manager for diagnostic reports.

Any of our diagnostic tools (environment, memory persistence, answer trust,
cost, retrieval quality, SOP) emits a JSON report whose findings carry a
stable `id` and `severity`. Drift Watch stores a baseline, re-runs the tool
on a schedule, and diffs the new report against the baseline: what is new,
what was resolved, what changed severity, what persists. A new HIGH finding
exits non-zero, so a cron job can alert you.

Usage:
    python drift_watch.py baseline --report REPORT.json [--name NAME]
    python drift_watch.py check --cmd "python env_diagnose.py /srv/agent" \
        --report-dir /srv/agent/env_diag_reports [--name NAME] [--update]
    python drift_watch.py status

Typical crontab (daily 07:05 re-run, alert on new high findings):
    5 7 * * * cd /srv/ops && python drift_watch.py check \
        --cmd "python env_diagnose.py /srv/agent" \
        --report-dir /srv/agent/env_diag_reports --update || \
        mail -s "drift alert" you@example.com
"""
import argparse
import json
import os
import subprocess
import sys
import datetime

TOOL_VERSION = "1.0.0"
BASELINE_DIR = os.environ.get("DRIFT_WATCH_DIR",
                              os.path.expanduser("~/.drift_watch/baselines"))
SEV_RANK = {"high": 0, "medium": 1, "low": 2, "info": 3}


def load_report(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise ValueError("not a diagnostic report: %s" % path)
    return data


def idmap(rep):
    return {f["id"]: f for f in rep.get("findings", []) if f.get("id")}


def diff_reports(current, baseline):
    cur, old = idmap(current), idmap(baseline)
    new_ids = sorted(set(cur) - set(old))
    resolved_ids = sorted(set(old) - set(cur))
    persist_ids = sorted(set(cur) & set(old))
    sev_changed = [{"id": i, "from": old[i]["severity"], "to": cur[i]["severity"]}
                   for i in persist_ids if old[i]["severity"] != cur[i]["severity"]]
    return {
        "new": [cur[i] for i in new_ids],
        "resolved": [{"id": i, "severity": old[i]["severity"],
                      "title": old[i].get("title", "")} for i in resolved_ids],
        "persisting": [cur[i] for i in persist_ids],
        "severity_changed": sev_changed,
        "new_high": [cur[i] for i in new_ids if cur[i].get("severity") == "high"],
    }


def newest_json(report_dir):
    if not os.path.isdir(report_dir):
        return None
    cands = [os.path.join(report_dir, f) for f in os.listdir(report_dir)
             if f.endswith(".json")]
    if not cands:
        return None
    return max(cands, key=os.path.getmtime)


def baseline_path(name):
    return os.path.join(BASELINE_DIR, "%s.json" % name)


def cmd_baseline(args):
    rep = load_report(args.report)
    os.makedirs(BASELINE_DIR, exist_ok=True)
    name = args.name or rep.get("report_type") or "baseline"
    dst = baseline_path(name)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("Baseline saved: %s (%d findings, generated %s)" % (
        dst, len(rep.get("findings", [])), rep.get("generated_at", "?")))
    return 0


def cmd_check(args):
    # Re-run the diagnostic tool if a command was given.
    if args.cmd:
        res = subprocess.run(args.cmd, shell=True,
                             capture_output=True, text=True, timeout=args.timeout)
        if res.returncode != 0:
            print("Tool run failed (exit %d):" % res.returncode)
            sys.stdout.write(res.stdout[-2000:])
            sys.stderr.write(res.stderr[-2000:])
            return 2
        sys.stdout.write(res.stdout[-2000:])
    report_path = args.report or newest_json(args.report_dir or ".")
    if not report_path or not os.path.exists(report_path):
        print("Check failed: no report JSON found%s" % (
            " in %s" % args.report_dir if args.report_dir else ""))
        return 2
    current = load_report(report_path)
    name = args.name or current.get("report_type") or "baseline"
    bp = baseline_path(name)
    if not os.path.exists(bp):
        print("No baseline for '%s'. Run: drift_watch.py baseline --report %s"
              % (name, report_path))
        return 2
    baseline = load_report(bp)
    d = diff_reports(current, baseline)
    print("Drift check for '%s' (baseline generated %s):" % (
        name, baseline.get("generated_at", "?")))
    print("  new: %d | resolved: %d | persisting: %d | severity changed: %d" % (
        len(d["new"]), len(d["resolved"]), len(d["persisting"]),
        len(d["severity_changed"])))
    for r in d["resolved"]:
        print("  RESOLVED [%s] %s" % (r["id"], r["title"]))
    for n in d["new"]:
        print("  NEW [%s] %s" % (n["id"], n["title"]))
    for s in d["severity_changed"]:
        print("  CHANGED `%s`: %s -> %s" % (s["id"], s["from"], s["to"]))
    if d["new_high"]:
        print("ALERT: %d new HIGH finding(s) — investigate before updating "
              "the baseline." % len(d["new_high"]))
        return 1
    if args.update:
        os.makedirs(BASELINE_DIR, exist_ok=True)
        with open(bp, "w", encoding="utf-8") as f:
            json.dump(current, f, ensure_ascii=False, indent=1)
        print("Baseline updated: %s" % bp)
    else:
        print("Baseline unchanged (use --update to accept the new state).")
    return 0


def cmd_status(args):
    if not os.path.isdir(BASELINE_DIR):
        print("No baselines yet.")
        return 0
    for f in sorted(os.listdir(BASELINE_DIR)):
        p = os.path.join(BASELINE_DIR, f)
        try:
            rep = load_report(p)
            print("%s  %d findings  generated %s" % (
                f, len(rep.get("findings", [])), rep.get("generated_at", "?")))
        except Exception as e:
            print("%s  unreadable (%s)" % (f, type(e).__name__))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Drift Watch: baseline + diff for diagnostic reports")
    ap.add_argument("--version", action="version", version=TOOL_VERSION)
    sub = ap.add_subparsers(dest="cmd_name", required=True)

    p1 = sub.add_parser("baseline", help="Store a report as the drift baseline")
    p1.add_argument("--report", required=True, help="Diagnostic report JSON")
    p1.add_argument("--name", default=None, help="Baseline name (default: report_type)")
    p1.set_defaults(func=cmd_baseline)

    p2 = sub.add_parser("check", help="Re-run the tool and diff against the baseline")
    p2.add_argument("--cmd", default=None, help="Command that re-runs the diagnostic tool")
    p2.add_argument("--report", default=None, help="Report JSON to diff (skips --cmd)")
    p2.add_argument("--report-dir", default=None,
                    help="Where the tool writes its reports (newest JSON is used)")
    p2.add_argument("--name", default=None, help="Baseline name (default: report_type)")
    p2.add_argument("--update", action="store_true",
                    help="Accept the new state as the baseline (after diff)")
    p2.add_argument("--timeout", type=int, default=600, help="Tool run timeout in seconds")
    p2.set_defaults(func=cmd_check)

    p3 = sub.add_parser("status", help="List stored baselines")
    p3.set_defaults(func=cmd_status)

    args = ap.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
