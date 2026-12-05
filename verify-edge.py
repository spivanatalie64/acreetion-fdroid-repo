#!/usr/bin/env python3
"""Verify the published AcreetionOS F-Droid repo FROM THE PUBLIC EDGE.

Fetches index-v2.json and index-v1.json from https://fdroid.acreetionos.org
(the same URLs and bytes an F-Droid client gets), then downloads EVERY
version of EVERY package from its listed URL and compares sha256 + size
against the index. A publish is not done until this script passes against
the live edge -- a check against the local repo/ directory cannot see
CDN/cache or filename-collision failures.

Usage: python3 verify-edge.py [--base https://fdroid.acreetionos.org/repo]
Exit code 0 = every entry matches. Nonzero = at least one mismatch.
"""
import argparse
import hashlib
import json
import sys
import urllib.request

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "verify-edge/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://fdroid.acreetionos.org/repo")
    args = ap.parse_args()
    base = args.base.rstrip("/")

    entries = {}  # (pkg, versionCode) -> (filename, size, sha256)
    v2 = json.loads(fetch(base + "/index-v2.json"))
    print(f"index-v2 timestamp: {v2['repo']['timestamp']}")
    for pkg, info in v2["packages"].items():
        for v in info["versions"].values():
            f = v["file"]
            entries[(pkg, v["manifest"]["versionCode"])] = (
                f["name"].lstrip("/"), f["size"], f["sha256"])

    v1 = json.loads(fetch(base + "/index-v1.json"))
    v1_entries = {}
    for pkg, pkgs in v1["packages"].items():
        for p in pkgs:
            v1_entries[(pkg, p["versionCode"])] = (
                p["apkName"], p["size"], p["hash"])
    if v1_entries != entries:
        print("MISMATCH: index-v1 and index-v2 disagree on the version set")
        for k in sorted(set(v1_entries) | set(entries)):
            if v1_entries.get(k) != entries.get(k):
                print("  ", k, "v1:", v1_entries.get(k), " v2:", entries.get(k))
        return 1

    bad = 0
    for (pkg, vc), (name, size, sha) in sorted(entries.items()):
        data = fetch(base + "/" + name)
        h = hashlib.sha256(data).hexdigest()
        ok = (h == sha and len(data) == size)
        print(("OK  " if ok else "BAD "), pkg, vc, name, len(data))
        if not ok:
            bad += 1
    print(f"{len(entries)} version entries checked, {bad} bad")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
