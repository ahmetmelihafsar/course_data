"""Refresh the legacy Sabancı catalog from the live Course Notifier service."""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


BASE_URL = "https://m2.luaz.xyz/course-notifier/"
OUTPUT = Path(__file__).resolve().parent / "data" / "data.json"
COURSE_KEYS = ("name", "displayName", "courseCode", "section", "crnNumber")
MEETING_KEYS = ("type", "time", "days", "location", "dateRange", "scheduleType", "instructors")
METADATA_KEYS = {
    "associatedTerm": "Associated Term",
    "registrationDates": "Registration Dates",
    "levels": "Levels",
    "faculty": "Faculty",
    "attributes": "Attributes",
}


def fetch_json(path):
    with urlopen(BASE_URL + path, timeout=30) as response:
        return json.load(response)


def term_label(term):
    if not re.fullmatch(r"[0-9]{4}0[123]", term):
        raise ValueError(f"Unexpected Sabancı Banner term {term!r}")
    year = int(term[:4])
    season = {"01": "Fall", "02": "Spring", "03": "Summer"}[term[-2:]]
    return f"{season} {year}-{year + 1}"


def string_fields(row, keys):
    if not isinstance(row, dict) or any(not isinstance(row.get(key), str) for key in keys):
        raise ValueError(f"Expected string fields {', '.join(keys)}")
    return {key: row[key] for key in keys}


def legacy_catalog(rows, expected_term, expected_count):
    if not isinstance(rows, list) or len(rows) < 100 or len(rows) != expected_count:
        raise ValueError("Catalog size disagrees with service health or is unexpectedly small")

    result = []
    seen = set()
    for row in rows:
        course = string_fields(row, COURSE_KEYS)
        metadata = string_fields(row, METADATA_KEYS)
        crn = course["crnNumber"]
        if not re.fullmatch(r"[0-9]+", crn) or crn in seen:
            raise ValueError(f"Invalid or duplicate CRN {crn!r}")
        if row.get("university", "sabanci") != "sabanci" or metadata["associatedTerm"] != expected_term:
            raise ValueError(f"Unexpected university or term for CRN {crn}")
        if any(not course[key].strip() for key in COURSE_KEYS[:4]):
            raise ValueError(f"Missing name, code, or section for CRN {crn}")
        if not isinstance(row.get("meetingTimes"), list):
            raise ValueError(f"Missing meeting list for CRN {crn}")
        course["meetingTimes"] = [string_fields(meeting, MEETING_KEYS) for meeting in row["meetingTimes"]]
        course.update({legacy_key: metadata[key] for key, legacy_key in METADATA_KEYS.items()})
        seen.add(crn)
        result.append(course)
    return result


def main():
    health = fetch_json("health")["universities"]["sabanci"]
    expected_term = term_label(health["term"])
    updated_at = datetime.fromisoformat(health["catalog_updated_at"])
    if updated_at.tzinfo is None or not (
        timedelta(0) <= datetime.now(timezone.utc) - updated_at <= timedelta(hours=15)
    ):
        raise ValueError("Service did not report a recent Sabancı catalog")
    courses = legacy_catalog(fetch_json("data.json"), expected_term, health["catalog_count"])

    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                            dir=OUTPUT.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            json.dump(courses, file, ensure_ascii=False, indent=4)
            file.write("\n")
            file.close()
            temp.replace(OUTPUT)
        finally:
            temp.unlink(missing_ok=True)
    print(f"Wrote {len(courses)} sections for {expected_term} ({health['term']}) to {OUTPUT}")


if __name__ == "__main__":
    main()
