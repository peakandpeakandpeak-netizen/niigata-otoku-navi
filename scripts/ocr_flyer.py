
from pathlib import Path
import subprocess
import json

image_path = Path("data/flyers/harashin_meike.jpg")
output_dir = Path("data/ocr")

output_dir.mkdir(parents=True, exist_ok=True)

if not image_path.exists():
    raise FileNotFoundError(f"チラシ画像が見つかりません: {image_path}")

# 日本語と英語を読み取る
result = subprocess.run(
    [
        "tesseract",
        str(image_path),
        "stdout",
        "-l",
        "jpn+eng"
    ],
    capture_output=True,
    text=True,
    check=True
)

text = result.stdout

output_file = output_dir / "harashin_meike.txt"
output_file.write_text(text, encoding="utf-8")

print("OCR読み取り完了")
print(f"読み取り結果を保存しました: {output_file}")
print(text)
