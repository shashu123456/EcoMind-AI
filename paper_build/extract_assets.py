import base64
import pathlib
import re

src = pathlib.Path(".cloud-attachments/2790b0ce1c1d4f659c3c86b63a55ea1034b4db7c8d6fe0744963c0d4d07f88ef.txt")
text = src.read_text(encoding="utf-8")

out = pathlib.Path("paper_build/figures_original")
out.mkdir(parents=True, exist_ok=True)

matches = list(re.finditer(r"data:image/png;base64,([A-Za-z0-9+/=\s]+?)(?=[\)\s]|$)", text))
print("images found:", len(matches))
for i, m in enumerate(matches, 1):
    raw = re.sub(r"\s+", "", m.group(1))
    data = base64.b64decode(raw + "=" * (-len(raw) % 4))
    p = out / f"fig{i}.png"
    p.write_bytes(data)
    print(p, len(data), "bytes")

# clean text version for review (base64 stripped)
clean = re.sub(r"data:image/png;base64,[A-Za-z0-9+/=\s]+?(?=[\)\s]|$)", "<IMAGE>", text)
pathlib.Path("paper_build/paper_clean.txt").write_text(clean, encoding="utf-8")
print("clean chars:", len(clean))
