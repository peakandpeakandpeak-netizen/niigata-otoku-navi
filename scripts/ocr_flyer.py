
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

# 商品と価格が近くなるよう、チラシを細かく分割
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

    # 文字を拡大して読みやすくする
    crop = crop.resize(
        (crop.width * 3, crop.height * 3),
        Image.Resampling.LANCZOS
    )

    # グレースケール・コントラスト調整
    crop = ImageOps.grayscale(crop)
    crop = ImageOps.autocontrast(crop)
    crop = ImageEnhance.Contrast(crop).enhance(2.0)
    crop = crop.filter(ImageFilter.SHARPEN)

    image_path = region_dir / f"{name}.png"
    text_path = output_dir / f"{name}.txt"

    crop.save(image_path)

    # 日本語OCR
    result = subprocess.run(
        [
            "tesseract",
            str(image_path),
            "stdout",
            "-l", "jpn+eng",
            "--psm", "11"
        ],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    text_path.write_text(result.stdout, encoding="utf-8")
    all_text.append(f"\n===== {name} =====\n{result.stdout}")

    print(f"{name}: 読み取り完了")

(output_dir / "all_regions.txt").write_text(
    "\n".join(all_text),
    encoding="utf-8"
)

print("細分化OCRが完了しました")
