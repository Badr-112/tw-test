"""Decode the QR in each front PNG and check it equals the URL in config.json."""
import json, os, sys
from PIL import Image
import zxingcpp
root = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.environ.get("CONFIG", os.path.join(root, "config.json"))))
out = os.environ.get("OUT", os.path.join(root, "output"))
ok = True
for c in cfg["cards"]:
    png = os.path.join(out, "png", f"{c['id']}-front.png")
    if not c.get("url"):
        print(f"SKIP {c['id']}: no URL in config"); ok = False; continue
    found = [r.text for r in zxingcpp.read_barcodes(Image.open(png)) if r.format == zxingcpp.BarcodeFormat.QRCode]
    good = found == [c["url"]]
    ok &= good
    print(("PASS" if good else "FAIL"), c["id"], found)
sys.exit(0 if ok else 1)
