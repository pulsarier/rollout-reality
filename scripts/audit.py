"""Evaluate positive availability claims against fictional or reviewed snapshots."""
import argparse
import json
import re
from pathlib import Path


def integer(value, ceiling):
    if type(value) is not int or not 0 <= value <= ceiling:
        raise ValueError(f"Expected an integer from 0 to {ceiling}")
    return value


def version(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", value):
        raise ValueError("Use three-part numeric versions")
    return tuple(map(int, value.split(".")))


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return value


def gates(rules):
    if not isinstance(rules, dict) or set(rules) - {"plan", "region", "platform", "minimum"}:
        raise ValueError("Unsupported audience rule")
    for key, values in rules.items():
        if key == "minimum":
            version(values)
        elif not isinstance(values, list) or not values or not all(text(v) for v in values):
            raise ValueError("Expected a nonempty array of labels")
    return rules


def evaluate(row, rules):
    failed, missing = [], []
    for field, allowed in rules.items():
        value = row.get("version" if field == "minimum" else field)
        if value is None:
            missing.append(field)
        elif field == "minimum":
            if version(value) < version(allowed):
                failed.append(field)
        elif text(value) not in allowed:
            failed.append(field)
    return failed, missing


def audit(case):
    if not isinstance(case, dict) or set(case) != {"claim", "snapshot", "audience", "flag", "accounts"}:
        raise ValueError("Unexpected case fields")
    flag = case["flag"]
    if not isinstance(flag, dict) or set(flag) != {"enabled", "percent", "requires"}:
        raise ValueError("Invalid flag")
    if type(flag["enabled"]) is not bool:
        raise ValueError("Expected boolean enabled")
    percent = integer(flag["percent"], 100)
    audience = gates(case["audience"])
    requires = gates(flag["requires"])
    rows = case["accounts"]
    if not isinstance(rows, list):
        raise ValueError("Expected accounts array")
    groups = {key: [] for key in ("enabled", "excluded", "unknown", "unclassified", "outside")}
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) - {"id","version","region","plan","platform","bucket"}:
            raise ValueError("Invalid account")
        name = text(row["id"])
        if name in seen:
            raise ValueError("Duplicate account")
        seen.add(name)
        failed, missing = evaluate(row, audience)
        if failed:
            groups["outside"].append(name)
            continue
        if missing:
            groups["unclassified"].append(dict(id=name, missing=missing))
            continue
        failed, missing = evaluate(row, requires)
        if not flag["enabled"]:
            failed.append("flag off")
        if percent == 0:
            failed.append("zero rollout")
        elif percent < 100:
            if row.get("bucket") is None:
                missing.append("bucket")
            elif integer(row["bucket"], 99) >= percent:
                failed.append("bucket")
        if failed:
            groups["excluded"].append(dict(id=name, reasons=failed))
        elif missing:
            groups["unknown"].append(dict(id=name, missing=missing))
        else:
            groups["enabled"].append(name)
    total = sum(len(groups[k]) for k in ("enabled", "excluded", "unknown"))
    if groups["excluded"]:
        verdict = "contradicted"
    elif not total or groups["unknown"] or groups["unclassified"]:
        verdict = "inconclusive"
    else:
        verdict = "consistent_in_sample"
    return dict(claim=text(case["claim"]), snapshot=text(case["snapshot"]),
                verdict=verdict, in_scope=total, **groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        report = audit(json.loads(args.file.read_text(encoding="utf-8-sig")))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    raise SystemExit(int(report["verdict"] != "consistent_in_sample"))
