"""Verify the frozen public research projection locally or against canonical sites."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
ORIGINS = {"agentwalkthroughs.com", "harness.ooo"}
SENSITIVE = re.compile(
    rb"libfile_[a-z0-9_]+|file_[a-f0-9]{32}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|"
    rb"gh[pousr]_[A-Za-z0-9]{20,}|BEGIN (?:OPENSSH |RSA )?PRIVATE KEY|"
    rb"[A-Z]:[\\/](?:Users|download)|/mnt/data/",
    re.I,
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_origin(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.netloc not in ORIGINS or u.query or u.fragment:
        raise ValueError(f"Unapproved canonical origin: {u.netloc}")

def check(record, online):
    relative = Path(record["path"])
    local = (ROOT / relative).resolve()
    if not local.is_relative_to(ROOT) or local.suffix not in {".json", ".txt"}:
        raise ValueError(f"Unapproved artifact path: {relative}")
    url = record["canonical_url"]
    validate_origin(url)
    data = local.read_bytes()
    if SENSITIVE.search(data) or sha(data) != record["sha256"] or len(data) != record["bytes"]:
        raise ValueError(f"Local provenance mismatch: {relative}")
    if local.suffix == ".json":
        json.loads(data)
    if online:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=20) as res:
            validate_origin(res.geturl())
            candidate = res.read(record["bytes"] + 1)
        if candidate != data:
            raise ValueError(f"Canonical artifact changed. Review before the next release: {relative}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Compare frozen records to the current canonical pages.")
    args = parser.parse_args()
    records = json.loads((ROOT / "artifacts.json").read_bytes())["artifacts"]
    paths = {r["path"] for r in records}
    if len(paths) != len(records):
        raise ValueError("Duplicate artifact path")
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda row: check(row, args.online), records))
    catalog = json.loads((ROOT / "catalog.json").read_bytes())
    for item in [*catalog["results"], *catalog["publication_tracks"].values()]:
        if "record" in item and not (ROOT / item["record"]).is_file():
            raise ValueError(f"Missing linked record: {item['record']}")
    print(f"Verified {len(records)} research artifacts and {len(catalog['results'])} catalogued results.")

if __name__ == "__main__":
    main()
