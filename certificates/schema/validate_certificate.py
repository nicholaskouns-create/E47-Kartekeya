#!/usr/bin/env python3
"""Validate machine-certificate rows against machine_certificate.schema.json.

usage: validate_certificate.py ROW.json|ROWS.jsonl [...]

Uses the `jsonschema` package when installed.  Without it, falls back to a
built-in check of required fields, types, enums and patterns, which is all
this schema uses.
"""
import json, pathlib, re, sys

SCHEMA = json.loads((pathlib.Path(__file__).with_name("machine_certificate.schema.json")).read_text(encoding="utf-8"))
TYPES = {"string": str, "boolean": bool, "object": dict, "integer": int, "null": type(None)}


def check_basic(row):
    errs = []
    for k in SCHEMA["required"]:
        if k not in row:
            errs.append(f"missing required field {k}")
    for k, v in row.items():
        spec = SCHEMA["properties"].get(k)
        if spec is None:
            errs.append(f"unknown field {k}")
            continue
        types = spec["type"] if isinstance(spec["type"], list) else [spec["type"]]
        if not any(isinstance(v, TYPES[t]) and not (t == "integer" and isinstance(v, bool)) for t in types):
            errs.append(f"{k}: wrong type {type(v).__name__}")
            continue
        if isinstance(v, str):
            if "pattern" in spec and not re.search(spec["pattern"], v):
                errs.append(f"{k}: does not match {spec['pattern']}")
            if "enum" in spec and v not in spec["enum"]:
                errs.append(f"{k}: not one of {spec['enum']}")
            if "minLength" in spec and len(v) < spec["minLength"]:
                errs.append(f"{k}: too short")
        if k == "row_version" and isinstance(v, int) and v < 1:
            errs.append("row_version: must be >= 1")
    return errs


def check(row):
    try:
        import jsonschema
    except ImportError:
        return check_basic(row)
    v = jsonschema.Draft202012Validator(SCHEMA, format_checker=jsonschema.FormatChecker())
    return [f"{'/'.join(map(str, e.path)) or '<row>'}: {e.message}" for e in v.iter_errors(row)]


def rows(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    if path.endswith(".jsonl"):
        return [json.loads(l) for l in text.splitlines() if l.strip()]
    d = json.loads(text)
    return d if isinstance(d, list) else [d]


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    bad = 0
    for p in argv:
        for i, r in enumerate(rows(p)):
            e = check(r)
            label = r.get("certificate_code", f"row {i}") if isinstance(r, dict) else f"row {i}"
            if e:
                bad += 1
                print(f"FAIL {p} [{label}]")
                for x in e:
                    print("   ", x)
            else:
                print(f"ok   {p} [{label}]")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
