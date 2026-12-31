# Builds this add-on's map images: a loading screen picture for every Tempus map, and for the game's own maps.
# Needs Python with Pillow, and ImageMagick (magick) in the PATH.
#   git clone --depth 1 --filter=blob:none --sparse https://github.com/wfzq/Open-Tempus-Network-Database <dir>
#   git -C <dir> sparse-checkout set map-backgrounds
#   python tools/make_map_images.py <dir>/map-backgrounds
# The game's own maps use the TF2 wiki's images (https://wiki.teamfortress.com/wiki/List_of_maps), saved as <map>.png or .jpg
# by tools/download_map_images.py:
#   python tools/make_map_images.py --wiki <dir>
#
# The images (MIT, Open Tempus Network Database) are 1920 x 1080 JPGs named <map>.jpg. While a map loads, the game looks for
# vgui/maps/menu_photos_<map> (lower case) and, if it exists, shows it in statsummary.res's MapInfo > MapImage
# (CTFStatsSummaryPanel::OnMapLoad); the add-on's statsummary.res stretches that panel over the whole screen.
# Images that aren't 16:9 (a few of the wiki's) are cropped to it, so they aren't distorted. Each image gets:
#   materials/vgui/logos/jh/tempus/<map>.vtf          stretched to 2048 x 1024, DXT1, no mips (1 MiB); maps/ instead of tempus/ with --wiki
#   materials/vgui/maps/menu_photos_<map>.vmt          pointing at it
# The VTFs are under logos/, like jumphud's, which sv_pure servers allow; the VMTs have to sit in vgui/maps/, which they don't
# (untested what a pure server does with them during the load).
# Existing files are skipped, so a rerun only adds maps new to the database; --force rebuilds them all.
# JumpHUD's updater downloads every file that changed on main, so only use --force if the images really need it.
import argparse
import io
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ADDON = Path(__file__).resolve().parent.parent
LOGOS = ADDON / "materials" / "vgui" / "logos" / "jh"
VMT_DIR = ADDON / "materials" / "vgui" / "maps"
SIZE = (2048, 1024)
TEMPUS = ("tempus", "Open Tempus Network Database, MIT")   # folder under LOGOS, credit in the VMTs
WIKI = ("maps", "Official Team Fortress Wiki")
SKIP = set()   # database images that aren't maps (none so far)
VMT = """// {map}'s loading screen image ({credit}), made by tools/make_map_images.py
"UnlitGeneric"
{{
	"$baseTexture" "vgui/logos/jh/{folder}/{map}"
	"$vertexcolor" 1
	"$vertexalpha" 1
	"$ignorez" 1
	"$no_fullbright" 1
	"$nolod" 1
}}
"""


# VTF 7.2 flags and format (public/vtf/vtf.h)
CLAMPS, CLAMPT, NOMIP, NOLOD = 0x4, 0x8, 0x100, 0x200
DXT1 = 13
NO_FORMAT = 0xFFFFFFFF  # no low-res thumbnail


def dxt1(im):
    """A PIL image as DXT1 blocks. ImageMagick's cluster fit looks clearly better than Pillow's encoder."""
    w, h = im.size
    png = io.BytesIO()
    im.save(png, "PNG", compress_level=1)
    dds = subprocess.run(["magick", "png:-", "-define", "dds:compression=dxt1", "-define", "dds:cluster-fit=true",
                          "-define", "dds:mipmaps=0", "dds:-"], input=png.getvalue(), capture_output=True, check=True).stdout
    data = dds[128:]   # after the DDS header
    assert len(data) == w * h // 2, f"magick wrote {len(data)} bytes of DXT1 for {w} x {h}"
    return data


def write_vtf(path, im):
    """An RGB PIL image as a DXT1 VTF with one mip level."""
    header = struct.pack(
        "<4s2IIHHIHH4x3f4xfIBIBBH",
        b"VTF\0", 7, 2, 80, *im.size, NOMIP | NOLOD | CLAMPS | CLAMPT, 1, 0,
        0.5, 0.5, 0.5, 1.0, DXT1, 1, NO_FORMAT, 0, 0, 1,
    ).ljust(80, b"\0")
    path.write_bytes(header + dxt1(im))


def crop_16_9(im):
    """The middle of an image that isn't 16:9 (the loading screen stretches the picture over the whole screen)."""
    w, h = im.size
    if abs(w / h - 16 / 9) < 0.03:
        return im
    cw, ch = min(w, round(h * 16 / 9)), min(h, round(w * 9 / 16))
    x, y = (w - cw) // 2, (h - ch) // 2
    return im.crop((x, y, x + cw, y + ch))


def build(src, source, force):
    folder, credit = source
    name = src.stem.lower()
    vtf = LOGOS / folder / f"{name}.vtf"
    vmt = VMT_DIR / f"menu_photos_{name}.vmt"
    if force or not vmt.exists():
        vmt.write_text(VMT.format(map=name, folder=folder, credit=credit), encoding="utf-8")
    if vtf.exists() and not force:
        return name, False
    with Image.open(src) as im:
        write_vtf(vtf, crop_16_9(im.convert("RGB")).resize(SIZE, Image.LANCZOS))
    return name, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", type=Path, help="the database's map-backgrounds folder, or the wiki images' folder")
    ap.add_argument("--wiki", action="store_true", help="the images are the TF2 wiki's, of the game's own maps")
    ap.add_argument("--force", action="store_true", help="rebuild files that already exist")
    args = ap.parse_args()
    source = WIKI if args.wiki else TEMPUS
    vtf_dir = LOGOS / source[0]
    srcs = sorted(p for p in args.images.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png") and p.stem.lower() not in SKIP)
    if not srcs:
        sys.exit(f"no images in {args.images}")
    vtf_dir.mkdir(parents=True, exist_ok=True)
    VMT_DIR.mkdir(parents=True, exist_ok=True)
    made = 0
    with ThreadPoolExecutor() as pool:   # the DXT1 encoding runs in magick processes, so threads are enough
        for i, (name, new) in enumerate(pool.map(lambda p: build(p, source, args.force), srcs), 1):
            made += new
            if new:
                print(f"[{i}/{len(srcs)}] {name}", flush=True)
    keep = {p.stem.lower() for p in srcs}
    stale = [p for p in vtf_dir.glob("*.vtf") if p.stem not in keep]
    print(f"{len(srcs)} maps, {made} converted" + (f"; no image for them any more: {', '.join(p.stem for p in stale)}" if stale else ""))


if __name__ == "__main__":
    main()
