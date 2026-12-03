"""Refresh the bundled Set 3 lookup using SIL assignments and IANA labels."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
import re
from unicodedata import normalize

TABLE = Path("src/commonMain/kotlin/com/jillesvangurp/koiso/language/iso-639-3.kt")


def read_iana(path):
    header, *records = path.read_text(encoding="utf-8").split("\n%%\n")
    if not header.startswith("File-Date: "):
        raise ValueError(f"{path} lacks the IANA registry date")

    labels = {}
    for record in records:
        fields = defaultdict(list)
        for line in re.sub(r"\n[ \t]+", " ", record).splitlines():
            field, separator, value = line.partition(": ")
            if separator:
                fields[field].append(value)
        if fields["Type"] == ["language"] and not fields["Deprecated"]:
            labels[fields["Subtag"][0]] = fields["Description"]
    if not labels:
        raise ValueError(f"{path} has no active language records")
    return header.strip(), labels


def read_sil(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    assignments = {row["Id"]: row for row in rows}
    if not assignments or len(assignments) != len(rows):
        raise ValueError(f"{path} has no assignments or contains duplicate codes")
    return assignments


def refresh(sil, iana, existing):
    records = defaultdict(list)
    for row in existing:
        records[row["code"]].append(row)

    added, changed, unmatched = [], [], []
    for code, assignment in sil.items():
        labels = iana.get(code) or iana.get(assignment["Part1"], [])
        reference = normalize("NFC", assignment["Ref_Name"])
        label = next((name for name in labels if normalize("NFC", name) == reference), None)
        if label is None:
            current = records.get(code, [])
            if not current or normalize("NFC", current[-1]["name"]) != reference:
                unmatched.append(f"{code}: {reference}")
            continue

        rows = records[code]
        if not rows:
            added.append(code)
        elif rows[-1]["name"] == label:
            continue
        else:
            changed.append(code)

        # The final row is the resolver's display name. Preserve earlier JSON entries.
        records[code] = [row for row in rows if row["name"] != label]
        records[code].append({"name": label, "code": code})

    retained = records.keys() - sil.keys()
    print(f"Active SIL assignments: {len(sil)}")
    for title, codes in [
        ("New codes", added),
        ("Updated labels", changed),
        ("Retained outside Set 3", retained),
        ("Review SIL names without an IANA match", unmatched),
    ]:
        print(f"{title} ({len(codes)}): {', '.join(sorted(codes))}")
    return [row for code in sorted(records) for row in records[code]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sil", type=Path, help="SIL Set 3 tab-separated file")
    parser.add_argument("iana", type=Path, help="IANA language subtag registry")
    parser.add_argument("--write", action="store_true", help=f"Update {TABLE}")
    args = parser.parse_args()
    source = TABLE.read_text(encoding="utf-8")
    prefix, data, suffix = source.split('"""', maxsplit=2)
    header, iana = read_iana(args.iana)
    print(f"IANA {header}")
    existing = json.loads(data)
    updated = refresh(read_sil(args.sil), iana, existing)
    if args.write and updated != existing:
        data = json.dumps(updated, ensure_ascii=False, indent=2).replace("$", r"\u0024")
        TABLE.write_text(f'{prefix}"""\n{data}\n"""{suffix}', encoding="utf-8")


if __name__ == "__main__":
    main()
