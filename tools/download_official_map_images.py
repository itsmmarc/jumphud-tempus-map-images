# Downloads the full-size image of every map in the TF2 wiki's "List of maps", named after the map file (ctf_2fort.png).
# Save https://wiki.teamfortress.com/wiki/List_of_maps from a browser, then:
#   python tools/download_map_images.py <page.html> <dir>
#   python tools/make_map_images.py --wiki <dir>
# <dir> should be outside the add-on: the images are about 700 MB.
# Images that are already there are skipped, so it can be stopped and rerun. Needs only Python.
import argparse
import re
import sys
import time
import urllib.request
from html import unescape
from pathlib import Path

SITE = "https://wiki.teamfortress.com"
# a thumbnail is /w/images/thumb/a/a1/Name.png/300px-Name.png, its original /w/images/a/a1/Name.png
THUMB = re.compile(r"/w/images/thumb/(\w/\w\w/[^/\"\s]+)/")


def find_images(html):
    """[(map file name, original's URL)], and the maps whose image wasn't found."""
    found, missing = {}, []
    for row in re.findall(r"<tr\b.*?</tr>", html, re.S):
        name = re.search(r"<code>\s*([\w-]+)\s*</code>", row)
        if not name or "<img" not in row:
            continue
        name = name[1].lower()
        thumb = THUMB.search(row)
        if thumb:
            found.setdefault(name, f"{SITE}/w/images/{unescape(thumb[1])}")
        else:
            missing.append(name)
    return list(found.items()), missing


def download(url, dest):
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "map-image-downloader/1.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
                if not response.headers.get_content_type().startswith("image/"):
                    raise OSError("the server didn't send an image")
            # written under another name first, so a stopped run never leaves half an image that a rerun would skip
            part = dest.with_name(dest.name + ".part")
            part.write_bytes(data)
            part.replace(dest)
            return len(data)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser(description="Download the TF2 wiki's map images in full size.")
    parser.add_argument("page", type=Path, help="the saved List of maps page")
    parser.add_argument("out", type=Path, help="folder to save to")
    parser.add_argument("--limit", type=int, help="only the first N maps, to try it out")
    parser.add_argument("--list", action="store_true", help="only print the names and links")
    args = parser.parse_args()

    images, missing = find_images(args.page.read_text(encoding="utf-8"))
    if not images:
        sys.exit("No map images found in that page.")
    images = images[:args.limit]
    if not args.list:
        args.out.mkdir(parents=True, exist_ok=True)

    saved = skipped = 0
    failed = [f"{name}: no image link in the page" for name in missing]
    for i, (name, url) in enumerate(images, 1):
        if args.list:
            print(name, url)
            continue
        dest = args.out / (name + Path(url).suffix.lower())
        if dest.exists():
            skipped += 1
            continue
        try:
            size = download(url, dest)
        except Exception as error:
            failed.append(f"{name}: {error} ({url})")
            print(f"[{i}/{len(images)}] {name} FAILED: {error}")
            continue
        saved += 1
        print(f"[{i}/{len(images)}] {dest.name} ({size / 1e6:.1f} MB)")
        time.sleep(0.3)   # go easy on the wiki

    if not args.list:
        print(f"{saved} downloaded, {skipped} already there, {len(failed)} failed")
    for line in failed:
        print("  " + line, file=sys.stderr)
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
