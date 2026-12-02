#!/usr/bin/env python3
"""The large files of botIQ's newest releases, as a site for GitHub Pages to serve.

ScriptoHub says which files there are. Each comes from this site as it is now, where it has it,
and from ScriptoHub otherwise, and is checked against its sha256. A file is served at files/<sha256>,
an App's bundle for Scripto Studio at bundles/<sha256>.js, which Pages compresses.

    python3 sync.py <folder> [--always]

Says changed=true in $GITHUB_OUTPUT if the site is to be published again.
"""
import hashlib
import json
import os
import sys
import time
import urllib.request

HUB = "https://cheerful-stoat-894.convex.site/api/v1"
PAGES = "https://jetpax.github.io/botiq-releases"


def get(url):
    for wait in (2, 10, 30, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "botiq-releases"}), timeout=120) as r:
                return r.read()
        except OSError as e:
            if wait is None or getattr(e, "code", 0) == 404:
                raise
            time.sleep(wait)


def whole(data, f):
    return len(data) == f["size"] and hashlib.sha256(data).hexdigest() == f["sha256"]


def main(folder, always):
    named = json.loads(get(HUB + "/release-files"))
    if not named["files"] or not named["bundles"]:
        sys.exit("ScriptoHub names no files: leaving the site as it is")
    # {path on this site: (the file, where ScriptoHub has it)}
    files = {"files/" + f["sha256"]: (f, "/files/" + f["sha256"]) for f in named["files"]}
    files.update(("bundles/%s.js" % f["sha256"], (f, "/extensions/%s/bundle" % f["slug"])) for f in named["bundles"])
    try:
        now = set(json.loads(get("%s/index.json?%d" % (PAGES, time.time())))["paths"])
    except (OSError, KeyError):
        now = set()
    changed = always or now != set(files)
    if changed:
        for sub in ("files", "bundles"):
            os.makedirs("%s/%s" % (folder, sub), exist_ok=True)
        for path, (f, source) in files.items():
            data = None
            if path in now:
                try:
                    data = get("%s/%s" % (PAGES, path))
                except OSError:
                    pass
            if data is None or not whole(data, f):
                data = get(HUB + source)
                if not whole(data, f):
                    sys.exit("%s isn't what it says it is" % f["sha256"])
            with open("%s/%s" % (folder, path), "wb") as out:
                out.write(data)
        with open(folder + "/index.json", "w") as out:
            json.dump({"paths": sorted(files)}, out)
        with open(folder + "/index.html", "w") as out:
            out.write("<!doctype html><meta charset=utf-8><title>botIQ release files</title>"
                      "<p>Firmware for botIQ boards, by sha256. Boards and Scripto Studio fetch them from here.")
    print("%d files, %.0f MB; %s" % (len(files), sum(f["size"] for f, _ in files.values()) / 1e6, "to publish" if changed else "nothing new"))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write("changed=%s\n" % str(changed).lower())


if __name__ == "__main__":
    main(sys.argv[1], "--always" in sys.argv)
