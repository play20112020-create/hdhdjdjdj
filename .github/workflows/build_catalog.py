import json
import urllib.request
import urllib.parse
import re
import sys

HEADERS = {"User-Agent": "PS5CatalogBuilder/1.0"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode("utf-8", errors="replace")
        return json.loads(raw)

def clean_title(filename):
    name = filename.rsplit("/", 1)[-1]
    name = re.sub(r"\.(iso|chd|cso|7z|zip)$", "", name, flags=re.I)
    return name.replace("_", " ").strip()

def build_ps2():
    ident = "playstation-2-games-iso"
    print(f"Fetching metadata for {ident} ...")
    meta = fetch_json(f"https://archive.org/metadata/{ident}")
    files = meta.get("files", [])
    print(f"Total files in item: {len(files)}")

    entries = []
    idx = 1
    for f in files:
        name = f.get("name", "")
        lower = name.lower()
        if not lower.endswith((".iso", ".chd", ".cso")):
            continue
        try:
            size = int(f.get("size", 0))
        except Exception:
            size = 0
        if size < 50 * 1024 * 1024:  # skip files under 50 MB
            continue

        url = f"https://archive.org/download/{ident}/{urllib.parse.quote(name, safe='')}"
        title = clean_title(name)
        entries.append({
            "titleId": f"PS2-{idx:05d}",
            "title": title,
            "version": "1.0",
            "description": f"PS2 direct from Archive.org - {round(size/1024/1024)} MB",
            "downloadLinks": [{"name": "Archive.org direct", "url": url}]
        })
        idx += 1

    entries.sort(key=lambda x: x["title"].lower())
    return entries

def main():
    try:
        ps2_entries = build_ps2()
    except Exception as e:
        print(f"PS2 error: {e}", file=sys.stderr)
        ps2_entries = []

    with open("ps2-archive.json", "w", encoding="utf-8") as f:
        json.dump({
            "name": "PS2 Archive.org Collection",
            "description": "Direct PS2 ISO downloads from Archive.org",
            "packages": ps2_entries
        }, f, indent=2)

    # write an empty PS3 file for now so git add never fails
    with open("ps3-archive.json", "w", encoding="utf-8") as f:
        json.dump({
            "name": "PS3 Archive.org Collection",
            "description": "Direct PS3 ISO downloads from Archive.org",
            "packages": []
        }, f, indent=2)

    print(f"Done: {len(ps2_entries)} PS2 entries")

if __name__ == "__main__":
    main()
