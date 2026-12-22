import json
import urllib.request
import urllib.parse
import re
import sys

HEADERS = {"User-Agent": "PS5CatalogBuilder/1.0"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read().decode("utf-8", errors="replace")
        return json.loads(raw)

def search_identifiers(query, rows=200):
    url = (
        "https://archive.org/advancedsearch.php?"
        + urllib.parse.urlencode(
            {"q": query, "fl[]": "identifier", "rows": rows, "output": "json"},
            doseq=True,
        )
    )
    data = fetch_json(url)
    docs = data.get("response", {}).get("docs", [])
    return [d["identifier"] for d in docs if "identifier" in d]

def clean_title(filename):
    name = filename.rsplit("/", 1)[-1]
    name = re.sub(r"\.(iso|chd|cso|zso|zip|7z|bin)$", "", name, flags=re.I)
    return name.replace("_", " ").strip()

def build_entries(identifiers, prefix, extensions, min_size):
    entries = []
    seen_titles = set()
    idx = 1

    for ident in identifiers:
        print(f"Fetching {ident} ...")
        try:
            meta = fetch_json(f"https://archive.org/metadata/{ident}")
        except Exception as e:
            print(f"  Skipped {ident}: {e}")
            continue

        added = 0
        for f in meta.get("files", []):
            name = f.get("name", "")
            lower = name.lower()

            if not lower.endswith(extensions):
                continue

            # Skip locked/private files
            if f.get("private") or f.get("locked"):
                continue

            try:
                size = int(f.get("size", 0))
            except Exception:
                size = 0
            if size < min_size:
                continue

            title = clean_title(name)
            if title.lower() in seen_titles:
                continue
            seen_titles.add(title.lower())

            url = (
                f"https://archive.org/download/{ident}/"
                + urllib.parse.quote(name, safe="")
            )
            entries.append(
                {
                    "titleId": f"{prefix}-{idx:05d}",
                    "title": title,
                    "version": "1.0",
                    "description": f"{prefix} direct from Archive.org ({ident}) - {round(size/1024/1024)} MB",
                    "downloadLinks": [{"name": "Archive.org direct", "url": url}],
                }
            )
            idx += 1
            added += 1

        print(f"  Added {added} files from {ident}")

    entries.sort(key=lambda x: x["title"].lower())
    return entries

def main():
    # ---------------- PS2 ----------------
    ps2_ids = [
        "playstation-2-games-iso",
        "ps2-zso-us-collection",
        "redump_ps2",
        "playstation2_essentials",
        "playstation2_essentials_part2",
        "RedumpSonyPS2NTSCU",
        "RedumpSonyPS2NTSCUPart2",
        "PS2-Redump-2024-Individual-Games-Part1",
        "PS2-Redump-2024-Individual-Games-Part2",
    ]
    # Auto-discover sony_playstation2_* (many files are locked; script skips them)
    ps2_ids += search_identifiers("identifier:sony_playstation2*", rows=200)

    ps2_ids = list(dict.fromkeys(ps2_ids))
    print(f"Found {len(ps2_ids)} PS2 collections")

    ps2_entries = build_entries(
        ps2_ids,
        "PS2",
        extensions=(".iso", ".chd", ".cso", ".zso", ".bin"),
        min_size=50 * 1024 * 1024,
    )

    # ---------------- PS3 ----------------
    ps3_ids = search_identifiers("identifier:sony_playstation3*", rows=200)

    # No-Intro PS3 sets (many files are locked; script skips them)
    for i in range(1, 11):
        ps3_ids.append(f"PS3_NOINTRO_USA_{i}")
    ps3_ids.append("PS3_NOINTRO_USA__5")  # alt identifier from megathread
    for i in range(1, 9):
        ps3_ids.append(f"PS3_NOINTRO_EUR_{i}")
    for i in range(1, 5):
        ps3_ids.append(f"PS3_NOINTRO_JAP_{i}")

    # PS3 Redump 2024 individual games (parts 1-20)
    for i in range(1, 21):
        ps3_ids.append(f"PS3-Redump-2024-Individual-Games-Part{i}")

    ps3_ids = list(dict.fromkeys(ps3_ids))
    print(f"Found {len(ps3_ids)} PS3 collections")

    ps3_entries = build_entries(
        ps3_ids,
        "PS3",
        extensions=(".iso", ".zip", ".7z"),
        min_size=100 * 1024 * 1024,
    )

    # ---------------- Write JSON ----------------
    with open("ps2-archive.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "name": "PS2 Archive.org Collection",
                "description": "Direct PS2 downloads from Archive.org",
                "packages": ps2_entries,
            },
            f,
            indent=2,
        )

    with open("ps3-archive.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "name": "PS3 Archive.org Collection",
                "description": "Direct PS3 downloads from Archive.org",
                "packages": ps3_entries,
            },
            f,
            indent=2,
        )

    print(f"Done: {len(ps2_entries)} PS2 entries, {len(ps3_entries)} PS3 entries")

if __name__ == "__main__":
    main()
