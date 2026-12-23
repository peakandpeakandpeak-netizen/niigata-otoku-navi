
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

# 食品の特売が掲載されている左側を9分割
regions = []

x_start = 0.02
x_end = 0.65
y_start = 0.05
y_end = 0.96

for row in range(3):
    for col in range(3):
        x1 = x_start + (x_end - x_start) * col / 3
        x2 = x_start + (x_end - x_start) * (col + 1) / 3
        y1 = y_start + (y_end - y_start) * row / 3
        y2 = y_start + (y_end - y_start) * (row + 1) / 3

        regions.append((
            f"食品_{row + 1}_{col + 1}",
            x1, y1, x2, y2
        ))

all_text = []

for name, x1, y1, x2, y2 in regions:
    crop = image.crop((
        int(width * x1),
        int(height * y1),
        int(width * x2),
        int(height * y2)
    ))

    crop = crop.resize(
        (crop.width * 4, crop.height * 4),
        Image.Resampling.LANCZOS
    )

    gray = ImageOps.grayscale(crop)
    gray = ImageOps.autocontrast(gray)
    gray = ImageEnhance.Contrast(gray).enhance(1.8)
    gray = gray.filter(ImageFilter.SHARPEN)

    image_path = region_dir / f"{name}.png"
    gray.save(image_path)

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

    text_path = output_dir / f"{name}.txt"
    text_path.write_text(result.stdout, encoding="utf-8")

    all_text.append(
        f"\n===== {name} =====\n{result.stdout}"
    )

    print(f"{name}: 読み取り完了")

(output_dir / "all_regions.txt").write_text(
    "\n".join(all_text),
    encoding="utf-8"
)

print("9分割のOCR読み取りが完了しました")
