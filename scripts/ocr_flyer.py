from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import subprocess

input_file = Path("data/flyers/harashin_meike.jpg")
output_dir = Path("data/ocr")
region_dir = output_dir / "regions"

region_dir.mkdir(parents=True, exist_ok=True)

if not input_file.exists():
    raise FileNotFoundError(f"チラシ画像がありません: {input_file}")

image = Image.open(input_file).convert("RGB")
width, height = image.size

regions = [
    ("左上", 0.00, 0.00, 0.50, 0.50),
    ("左下", 0.00, 0.50, 0.50, 1.00),
    ("中央上", 0.33, 0.00, 0.70, 0.50),
    ("中央下", 0.33, 0.50, 0.70, 1.00),
    ("右上", 0.65, 0.00, 1.00, 0.50),
    ("右下", 0.65, 0.50, 1.00, 1.00),
]

all_text = []

for name, x1, y1, x2, y2 in regions:
    crop = image.crop((
        int(width * x1),
        int(height * y1),
        int(width * x2),
        int(height * y2)
    ))

    crop = crop.resize(
        (crop.width * 3, crop.height * 3),
        Image.Resampling.LANCZOS
    )

    # 1. カラー画像でOCR
    color_path = region_dir / f"{name}_カラー.png"
    crop.save(color_path)

    color_result = subprocess.run(
        [
            "tesseract",
            str(color_path),
            "stdout",
            "-l", "jpn+eng",
            "--psm", "11"
        ],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    # 2. 白黒画像でOCR
    gray = ImageOps.grayscale(crop)
    gray = ImageOps.autocontrast(gray)
    gray = ImageEnhance.Contrast(gray).enhance(2.0)
    gray = gray.filter(ImageFilter.SHARPEN)

    gray_path = region_dir / f"{name}_白黒.png"
    gray.save(gray_path)

    gray_result = subprocess.run(
        [
            "tesseract",
            str(gray_path),
            "stdout",
            "-l", "jpn+eng",
            "--psm", "11"
        ],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    # 3. 結果を保存
    (output_dir / f"{name}_カラー.txt").write_text(
        color_result.stdout,
        encoding="utf-8"
    )

    (output_dir / f"{name}_白黒.txt").write_text(
        gray_result.stdout,
        encoding="utf-8"
    )

    all_text.append(
        f"\n===== {name} カラー =====\n{color_result.stdout}"
        f"\n===== {name} 白黒 =====\n{gray_result.stdout}"
    )

    print(f"{name}: カラー・白黒の読み取り完了")

(output_dir / "all_regions.txt").write_text(
    "\n".join(all_text),
    encoding="utf-8"
)

print("カラー・白黒の比較OCRが完了しました")
