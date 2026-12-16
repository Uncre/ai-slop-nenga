"""Generate a standalone, editable card using only Python's standard library."""
from pathlib import Path
import argparse
import base64
import json
import re

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--headline")
parser.add_argument("--sender")
parser.add_argument("--copy", type=Path, help="UTF-8 text with explicit line breaks")
parser.add_argument("--image", type=Path)
parser.add_argument("--slop", type=int, choices=(1, 2, 3), default=3)
args = parser.parse_args()
if not 1000 <= args.year <= 9999:
    parser.error("Use a four-digit year")
template = Path(__file__).resolve().parents[1] / "assets/index.html"
html = template.read_text(encoding="utf-8-sig")
match = re.search(r'<script type="application/json" id="data">(.*?)</script>', html)
data = json.loads(match[1])
data.update(year=str(args.year), slop=args.slop)
for key, limit in [('headline', 20), ('sender', 32)]:
    value = getattr(args, key)
    if value is not None:
        if len(value) > limit:
            parser.error(f"{key} exceeds {limit} characters")
        data[key] = value
if args.copy:
    data["copy"] = args.copy.read_text(encoding="utf-8-sig").rstrip()
if args.image:
    raw = args.image.read_bytes()
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        kind = "png"
    elif raw.startswith(b"\xff\xd8\xff"):
        kind = "jpeg"
    elif raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        kind = "webp"
    else:
        parser.error("Expected PNG, JPEG or WebP")
    data["image"] = f"data:image/{kind};base64," + base64.b64encode(raw).decode()
payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
with args.output.open("x", encoding="utf-8") as out:
    out.write(html[:match.start(1)] + payload + html[match.end(1):])

