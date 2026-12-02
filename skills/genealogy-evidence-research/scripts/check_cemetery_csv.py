#!/usr/bin/env python3
"""Check a cemetery-tab CSV without changing it."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
import json
from pathlib import Path
import re
import sys
import unicodedata


BIRTH = ("РоД", "РоМ", "РоГ")
DEATH = ("СмД", "СмМ", "СмГ")
NAME = ("Фамилия", "Имя", "Отчество")
REQUIRED = {*BIRTH, *DEATH, *NAME, "Возраст", "Фото"}


def normalize(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def parse_date(row, fields):
    day, month, year = (int(row[key]) if row[key] else None for key in fields)
    # A missing year permits 29 February. A missing month permits day 31.
    date(
        year if year is not None else 2000,
        month if month is not None else 1,
        day if day is not None else 1,
    )
    return year, month, day


def birth_after_death(birth, death):
    for birth_part, death_part in zip(birth, death):
        if birth_part is None or death_part is None:
            return False
        if birth_part != death_part:
            return birth_part > death_part
    return False


def check(csv_path, manifest_path):
    issues = []
    claims = defaultdict(list)
    linked_photos = set()
    rows = 0
    rows_with_photos = 0

    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        table = csv.DictReader(stream, strict=True)
        headers = [header.strip() for header in table.fieldnames or []]
        if len(set(headers)) != len(headers):
            raise ValueError("Названия столбцов повторяются.")
        missing = REQUIRED.difference(headers)
        if missing:
            raise ValueError("Нет столбцов " + ", ".join(sorted(missing)))
        table.fieldnames = headers

        for index, row in enumerate(table, start=2):
            if None in row or any(value is None for value in row.values()):
                issues.append({"row": index, "kind": "column_count"})
                continue

            row = {key: value.strip() for key, value in row.items()}
            if not any(row.values()):
                continue
            rows += 1
            if not (row["Фамилия"] or row["Имя"]):
                issues.append({"row": index, "kind": "missing_name"})

            photos = [part.strip() for part in re.split(r"[,\n]", row["Фото"]) if part.strip()]
            if photos:
                rows_with_photos += 1
                linked_photos.update(photos)
            else:
                issues.append({"row": index, "kind": "missing_photo"})
            repeated = sorted(photo for photo, count in Counter(photos).items() if count > 1)
            if repeated:
                issues.append({"row": index, "kind": "repeated_photo_in_row", "photos": repeated})

            dates = []
            for fields, label in ((BIRTH, "birth"), (DEATH, "death")):
                try:
                    dates.append(parse_date(row, fields))
                except (ValueError, OverflowError):
                    issues.append({"row": index, "kind": "invalid_date_component", "event": label})
                    dates.append((None, None, None))
            birth, death = dates
            if birth_after_death(birth, death):
                issues.append({"row": index, "kind": "birth_after_death"})

            if row["Фамилия"] and row["Имя"] and (birth[0] or death[0]):
                locality = normalize(row.get("Кладбище", ""))
                person = tuple(normalize(row[field]) for field in NAME)
                claims[(locality, person, birth, death)].append(index)

    for claim_rows in claims.values():
        if len(claim_rows) > 1:
            issues.append({"rows": claim_rows, "kind": "possible_duplicate"})

    result = {
        "rows": rows,
        "rows_with_photos": rows_with_photos,
        "distinct_linked_photo_names": len(linked_photos),
        "issues": issues,
    }
    if manifest_path is not None:
        manifest = Counter(
            line.strip()
            for line in manifest_path.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()
        )
        manifest_names = set(manifest)
        result["manifest"] = {
            "files": sum(manifest.values()),
            "distinct_names": len(manifest_names),
            "repeated_names": sorted(name for name, count in manifest.items() if count > 1),
            "unlinked_names": sorted(manifest_names - linked_photos),
        }
        missing_photos = sorted(linked_photos - manifest_names)
        if missing_photos:
            issues.append({"kind": "photo_missing_from_manifest", "photos": missing_photos})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--manifest", type=Path, help="Local list of source filenames, one per line.")
    args = parser.parse_args()
    try:
        result = check(args.csv_file, args.manifest)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
