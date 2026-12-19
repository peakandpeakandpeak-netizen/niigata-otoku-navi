
from pathlib import Path
import subprocess
import csv
from PIL import Image, ImageOps, ImageEnhance, ImageFilter

image_path = Path("data/flyers/harashin_meike.jpg")
output_dir = Path("data/ocr")
region_dir = output_dir / "regions"

output_dir.mkdir(parents=True, exist_ok=True)
region_dir.mkdir(parents=True, exist_ok=True)

if not image_path.exists():
    raise FileNotFoundError(f"画像がありません: {image_path}")

image = Image.open(image_path).convert("RGB")
width, height = image.size

# チラシを3つの範囲に分割
regions = [
    ("左側", 0.02, 0.05, 0.34, 0.94),
    ("中央", 0.33, 0.05, 0.65, 0.94),
    ("右上カタログ", 0.65, 0.05, 0.87, 0.52),
]

all_results = []

for name, left, top, right, bottom in regions:
    crop = image.crop((
        int(width * left),
        int(height * top),
        int(width * right),
        int(height * bottom)
    ))

    # 画像を拡大して文字を見やすくする
    crop = crop.resize((crop.width * 2, crop.height * 2))
    crop = ImageOps.grayscale(crop)
    crop = ImageOps.autocontrast(crop)
    crop = ImageEnhance.Contrast(crop).enhance(1.5)
    crop = crop.filter(ImageFilter.SHARPEN)

    processed_path = region_dir / f"{name}.png"
    crop.save(processed_path)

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

    text_file = output_dir / f"{name}.txt"
    text_file.write_text(text, encoding="utf-8")

    for line in text.splitlines():
        if line.strip():
            all_results.append([name, line.strip()])

# 3つの範囲の結果をCSVに保存
csv_file = output_dir / "harashin_meike.csv"

with csv_file.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["読み取り範囲", "読み取り結果"])
    writer.writerows(all_results)

print("範囲別OCRが完了しました")
print(f"CSV保存先: {csv_file}")

for name, line in all_results:
    print(f"[{name}] {line}")
