"""Offline three-way quantity matching for one purchase order line per case."""
import argparse
import json
import re
import sys
from pathlib import Path

SAMPLE = Path(__file__).with_name("sample.json")
ROLES = ("purchase_order", "invoice", "delivery_order")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def validate(document, role):
    fields = {"id", "item", "units"}
    if role != "purchase_order":
        fields.add("po")
    if not isinstance(document, dict) or set(document) != fields:
        raise ValueError(f"expected {role} fields: {', '.join(sorted(fields))}")
    for key in sorted(fields - {"units"}):
        value = document[key]
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", value):
            raise ValueError(f"invalid {role}.{key}")
    units = document["units"]
    minimum = 0 if role == "delivery_order" else 1
    if type(units) is not int or not minimum <= units <= 999_999_999:
        raise ValueError(f"{role}.units must be an integer from {minimum} to 999999999")


def compare(case):
    """Return document evidence and signed differences for a single item."""
    if not isinstance(case, dict) or set(case) - set(ROLES):
        raise ValueError("expected a case with only document fields")
    for role in ROLES:
        doc = case.get(role)
        if role == "delivery_order" and doc is None:
            continue
        validate(doc, role)

    order = case["purchase_order"]
    invoice = case["invoice"]
    delivery = case.get("delivery_order")
    for role in ("invoice", "delivery_order"):
        doc = case.get(role)
        if doc is not None:
            if doc["po"] != order["id"] or doc["item"] != order["item"]:
                raise ValueError(f"{role} refers to a different order or item")

    billed = invoice["units"]
    ordered = order["units"]
    received = delivery["units"] if delivery else None
    vs_order = billed - ordered
    vs_receipt = None if received is None else billed - received
    if received is None:
        status = "MISSING_DELIVERY_ORDER"
    elif vs_order or vs_receipt:
        status = "QUANTITY_MISMATCH"
    else:
        status = "MATCH"
    return {
        "status": status,
        "invoice_minus_ordered": vs_order,
        "invoice_minus_received": vs_receipt,
        "evidence": {role: case.get(role) for role in ROLES},
    }


def read_cases(path):
    cases = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    if not isinstance(cases, list) or not cases:
        raise ValueError("expected a non-empty list of cases")
    reports = []
    seen = set()
    for number, case in enumerate(cases, 1):
        try:
            report = compare(case)
            invoice_id = case["invoice"]["id"]
            if invoice_id in seen:
                raise ValueError("duplicate invoice ID")
            seen.add(invoice_id)
            reports.append(report)
        except ValueError as error:
            raise ValueError(f"case {number}: {error}") from error
    return reports


def render(report):
    docs = report["evidence"]
    lines = [f"{report['status']}  |  {docs['purchase_order']['item']}"]
    labels = ("Ordered ", "Invoiced", "Received")
    for label, role in zip(labels, ROLES):
        doc = docs[role]
        if doc is None:
            lines.append("  Received   unknown (no delivery order)")
        else:
            lines.append(f"  {label}   {doc['units']} units  [{doc['id']}]")
    lines.append(f"  Invoice minus ordered    {report['invoice_minus_ordered']:+d}")
    delta = report["invoice_minus_received"]
    value = "unknown" if delta is None else f"{delta:+d}"
    lines.append(f"  Invoice minus received   {value}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, default=SAMPLE, help="local JSON file")
    parser.add_argument("--json", action="store_true", help="print structured results")
    args = parser.parse_args(argv)
    try:
        reports = read_cases(args.input)
    except (OSError, ValueError, RecursionError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        print("\n\n".join(render(report) for report in reports))
    return 0


if __name__ == "__main__":
    sys.exit(main())
