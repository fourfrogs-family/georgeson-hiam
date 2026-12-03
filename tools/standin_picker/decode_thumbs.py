"""Decode a thumbs_N.json from commons_thumbs.js into JPG files.
Usage: python3 -I decode_thumbs.py thumbs_0.json [thumbs_1.json ...] OUTDIR"""
import base64, json, os, sys
*srcs, out = sys.argv[1:]
os.makedirs(out, exist_ok=True)
n = 0
for s in srcs:
    for k, v in json.load(open(s)).items():
        open(os.path.join(out, f"{k}.jpg"), "wb").write(base64.b64decode(v.split(",", 1)[1])); n += 1
print(n, "images written to", out)
