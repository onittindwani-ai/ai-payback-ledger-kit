#!/usr/bin/env python3
"""A small helper that scans a statement CSV for charges from known AI vendors.

HONEST LIMITS. This is a keyword scanner, not the real check. It only knows the
names in the two lists below. It misses AI tools it has never heard of, AI that is
built into software you already pay for, and charges with an odd bank label.
The prompt in prompts/01-find-every-ai-charge.md does the real work. Use this
only as a second opinion.

Usage:
    python3 tools/find_ai_charges.py practice/practice-statement-60-rows.csv

The CSV needs the columns "company" and "amount". A "date" column is optional.
"""
import csv
import re
import sys

# Companies whose main product is an AI tool.
LIKELY_AI = [
    "openai", "chatgpt", "anthropic", "claude", "otter", "jasper", "fireflies",
    "gamma app", "midjourney", "perplexity", "elevenlabs", "grammarly",
    "descript", "copy.ai", "writesonic", "runway", "cursor", "anysphere",
    "replit", "synthesia", "heygen", "character.ai", "mistral", "cohere",
]

# Companies that sell many things. A charge here MAY be an AI add-on.
# A human has to decide.
MAYBE_AI = [
    "microsoft", "notion", "google", "canva", "zapier", "adobe", "slack",
    "zoom", "dropbox", "salesforce", "hubspot", "intercom",
]


def _clean(text):
    return re.sub(r"[^a-z0-9. ]+", " ", text.lower()).strip()


def classify(company):
    """Return 'likely', 'maybe' or None for one company name."""
    name = _clean(company)
    for word in LIKELY_AI:
        if word in name:
            return "likely"
    for word in MAYBE_AI:
        if word in name:
            return "maybe"
    return None


def scan(lines):
    """Return a list of (row_number, company, amount, level). Row 1 is the first data row."""
    reader = csv.DictReader(lines)
    if not reader.fieldnames or "company" not in reader.fieldnames or "amount" not in reader.fieldnames:
        raise ValueError("The CSV needs a header with the columns company and amount.")
    found = []
    for number, row in enumerate(reader, start=1):
        level = classify(row.get("company") or "")
        if level:
            found.append((number, row["company"].strip(), row["amount"].strip(), level))
    return found


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Usage: python3 tools/find_ai_charges.py STATEMENT.csv", file=sys.stderr)
        return 2
    try:
        with open(argv[0], newline="", encoding="utf-8") as handle:
            found = scan(handle)
    except (OSError, ValueError) as exc:
        print(f"Cannot scan this file. {exc}", file=sys.stderr)
        return 2
    for title, level in (("Likely AI charges", "likely"), ("Maybe AI, a human must decide", "maybe")):
        print(title)
        rows = [f for f in found if f[3] == level]
        if not rows:
            print("  none")
        for number, company, amount, _ in rows:
            print(f"  row {number}: {company}  {amount}")
        print()
    print("This scanner only knows a short list of names. It misses things.")
    print("Use prompts/01-find-every-ai-charge.md for the real check.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
