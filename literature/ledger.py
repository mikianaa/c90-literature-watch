"""Merge a watch.py candidate snapshot into a persistent metadata ledger."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from watch import canonical

VERSION = 1
FIELDS = ("source", "title", "url", "published", "updated", "authors",
          "doi", "version", "original_url", "source_status", "withdrawn",
          "scope_hint", "review_priority")

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()

def aliases(row):
    values = [row["url"], row.get("original_url")]
    if row.get("doi"):
        values.append("https://doi.org/" + row["doi"])
    return sorted({canonical(v) for v in values if isinstance(v, str)
                   and urlsplit(v).scheme in ("http", "https") and urlsplit(v).netloc})

def fresh():
    return {"schema_version": VERSION, "last_snapshot": None, "works": {}}

def merge(previous, snapshot):
    if previous.get("schema_version") != VERSION or not isinstance(previous.get("works"), dict):
        raise ValueError("unsupported or invalid ledger")
    timestamp = snapshot["generated_at"]
    if not isinstance(timestamp, str) or not timestamp:
        raise ValueError("missing generated_at")
    if previous.get("last_snapshot") and timestamp < previous["last_snapshot"]:
        raise ValueError("snapshots must be processed in chronological order")
    ledger = copy.deepcopy(previous)
    delta = {"generated_at": timestamp, "new_work_ids": [], "revised_work_ids": [],
             "merged_work_ids": [], "source_status": snapshot["source_status"]}
    works = ledger["works"]
    by_alias = {alias: work_id for work_id, work in works.items() for alias in work["aliases"]}
    for row in sorted(snapshot["candidates"], key=lambda r: (r["url"], r["source"], digest(r))):
        keys = aliases(row)
        if not keys:
            raise ValueError("candidate has no valid identifier")
        matching = sorted({by_alias[k] for k in keys if k in by_alias},
                          key=lambda i: (works[i]["first_seen"], i))
        metadata = {k: row[k] for k in FIELDS if k in row}
        version = digest(metadata)
        if matching:
            work_id = matching[0]
            work = works[work_id]
            for other in matching[1:]:
                old = works.pop(other)
                work["aliases"] = sorted(set(work["aliases"] + old["aliases"]))
                work["merged_from"] = sorted(set(work["merged_from"] + [other] + old["merged_from"]))
                for key, sighting in old["versions"].items():
                    if key not in work["versions"]:
                        work["versions"][key] = sighting
                    else:
                        current = work["versions"][key]
                        current["first_seen"] = min(current["first_seen"], sighting["first_seen"])
                        current["last_seen"] = max(current["last_seen"], sighting["last_seen"])
                delta["merged_work_ids"].append(other)
                for alias in old["aliases"]:
                    by_alias[alias] = work_id
            if version not in work["versions"] and work_id not in delta["new_work_ids"]:
                delta["revised_work_ids"].append(work_id)
        else:
            work_id = "work-" + digest(keys[0])[:24]
            work = works[work_id] = {"first_seen": timestamp, "last_seen": timestamp,
                                    "aliases": [], "versions": {}, "merged_from": [],
                                    "status": "metadata_only"}
            delta["new_work_ids"].append(work_id)
        work["aliases"] = sorted(set(work["aliases"] + keys))
        work["last_seen"] = timestamp
        for key in work["aliases"]:
            by_alias[key] = work_id
        sighting = work["versions"].setdefault(version, {
            "first_seen": timestamp, "last_seen": timestamp, "metadata": metadata})
        sighting["last_seen"] = timestamp
    ledger["last_snapshot"] = timestamp
    ledger["latest_source_status"] = snapshot["source_status"]
    for k in ("new_work_ids", "revised_work_ids", "merged_work_ids"):
        delta[k] = sorted(set(delta[k]) & (set(works) if k != "merged_work_ids" else set(delta[k])))
    delta["total_works"] = len(works)
    delta["warning"] = "Metadata changes, not new mathematical results. Missing hits are not withdrawals."
    return ledger, delta

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot", type=Path, required=True)
    p.add_argument("--previous", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    old = json.loads(a.previous.read_text(encoding="utf-8")) if a.previous else fresh()
    snapshot = json.loads(a.snapshot.read_text(encoding="utf-8"))
    ledger, delta = merge(old, snapshot)
    write_json(a.out / "ledger.json", ledger)
    write_json(a.out / "delta.json", delta)
    print(f'{delta["total_works"]} works; {len(delta["new_work_ids"])} new, '
          f'{len(delta["revised_work_ids"])} changed (metadata only)')

if __name__ == "__main__":
    main()
