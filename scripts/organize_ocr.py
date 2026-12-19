
from pathlib import Path
import csv
import re

input_dir = Path("data/ocr")
output_file = input_dir / "product_candidates.csv"

# 3つのOCR結果を読み込む
files = [
    ("左側", input_dir / "左側.txt"),
    ("中央", input_dir / "中央.txt"),
    ("右上カタログ", input_dir / "右上カタログ.txt"),
]

rows = []

for area, file_path in files:
    if not file_path.exists():
        print(f"ファイルがありません: {file_path}")
        continue

    text = file_path.read_text(encoding="utf-8")

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # 価格らしい数字を探す
        prices = re.findall(
            r"(?<!\d)(\d{1,3}(?:,\d{3})+|\d{2,5})(?:円)?",
            line
        )

        # 商品名らしい文字列と価格候補を保存
        price = prices[-1] if prices else ""

        if price:
            price = price.replace(",", "")

        rows.append([
            area,
            line,
            price,
            "要確認"
        ])

# CSVに保存
with output_file.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([
        "読み取り範囲",
        "商品名候補・OCR原文",
        "価格候補（円）",
        "確認状態"
    ])
    writer.writerows(rows)

print(f"整理完了: {output_file}")
print(f"候補件数: {len(rows)}")
