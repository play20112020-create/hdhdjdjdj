import json
import urllib.request
import urllib.parse
import re

HEADERS = {"User-Agent": "PS5CatalogBuilder/1.0"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

def search_identifiers(query, rows=500):
    url = (
        "https://archive.org/advancedsearch.php?"
        + urllib.parse.urlencode({
            "q": query,
            "fl[]": "identifier",
            "rows": rows,
            "output": "json"
        }, doseq=True)
    )
    data = fetch_json(url)
    docs = data.get("response", {}).get("docs", [])
    return [d["identifier"] for d in docs if "identifier" in d]

def clean_title(filename):
    name = filename.rsplit("/", 1)[-1]
    name = re.sub(r"\.(iso|chd|cso|7z|zip)$", "", name, flags=re.I)
    name = name.replace("_", " ").strip()
    return name

def build_entries(identifiers, prefix, min_size=50 * 1024 * 1024):
    entries = []
    seen = set()
    idx = 1
    allowed = (".iso", ".chd", ".cso", ".7z", ".zip")

    for ident in identifiers:
        print(f"Fetching {ident} ...")
        try:
            meta = fetch_json(f"https://archive.org/metadata/{ident}")
        except Exception as e:
            print(f"  Skipped {ident}: {e}")
            continue

        files = meta.get("files", [])
        for f in files:
            name = f.get("name", "")
            lower = name.lower()
            if not lower.endswith(allowed):
                continue

            try:
                size = int(f.get("size", 0))
            except Exception:
                size = 0
            if size and size < min_size:
                continue

            url = f"https://archive.org/download/{ident}/{urllib.parse.quote(name, safe='')}"
            if url in seen:
                continue
            seen.add(url)

            title = clean_title(name)
            entries.append({
                "titleId": f"{prefix}-{idx:05d}",
                "title": title,
                "version": "1.0",
                "description": f"{prefix} direct from Archive.org ({ident}) - {round(size/1024/1024)} MB",
                "downloadLinks": [
                    {
                        "name": "Archive.org direct",
                        "url": url
                    }
                ]
            })
            idx += 1

    entries.sort(key=lambda x: x["title"].lower())
    return entries

def main():
    # PS2 item that already worked for you
    ps2_ids = ["playstation-2-games-iso"]

    # Auto-discover PS3 Archive.org items like sony_playstation3_a, _b, _e, etc.
    ps3_ids = search_identifiers("identifier:sony_playstation3*")

    print(f"PS2 items: {len(ps2_ids)} | PS3 items: {len(ps3_ids)}")

    ps2_entries = build_entries(ps2_ids, "PS2")
    ps3_entries = build_entries(ps3_ids, "PS3")

    with open("ps2-archive.json", "w", encoding="utf-8") as f:
        json.dump({
            "name": "PS2 Archive.org Collection",
            "description": "Direct PS2 ISO downloads from Archive.org",
            "packages": ps2_entries
        }, f, indent=2)

    with open("ps3-archive.json", "w", encoding="utf-8") as f:
        json.dump({
            "name": "PS3 Archive.org Collection",
            "description": "Direct PS3 ISO downloads from Archive.org",
            "packages": ps3_entries
        }, f, indent=2)

    print(f"Done: {len(ps2_entries)} PS2 entries, {len(ps3_entries)} PS3 entries")

if __name__ == "__main__":
    main()
