
from pathlib import Path
import subprocess
import csv
from PIL import Image, ImageOps, ImageEnhance, ImageFilter

image_path = Path("data/flyers/harashin_meike.jpg")
output_dir = Path("data/ocr")
output_dir.mkdir(parents=True, exist_ok=True)

if not image_path.exists():
    raise FileNotFoundError(f"画像がありません: {image_path}")

# 画像を開いて大きくし、白黒に加工
image = Image.open(image_path).convert("RGB")
image = image.resize((image.width * 2, image.height * 2))
image = ImageOps.grayscale(image)
image = ImageEnhance.Contrast(image).enhance(2)
image = image.filter(ImageFilter.SHARPEN)

processed_path = output_dir / "processed_flyer.png"
image.save(processed_path)

# 日本語OCR
result = subprocess.run(
    [
        "tesseract",
        str(processed_path),
        "stdout",
        "-l",
        "jpn+eng",
        "--psm",
        "11"
    ],
    capture_output=True,
    text=True,
    check=True
)

text = result.stdout

# 全文保存
text_file = output_dir / "harashin_meike.txt"
text_file.write_text(text, encoding="utf-8")

# OCR結果を行ごとにCSV保存
csv_file = output_dir / "harashin_meike.csv"
with csv_file.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["読み取り結果"])
    for line in text.splitlines():
        if line.strip():
            writer.writerow([line.strip()])

print("OCR読み取り完了")
print(f"テキスト: {text_file}")
print(f"CSV: {csv_file}")
print(text)
