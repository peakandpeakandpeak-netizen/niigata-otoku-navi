from pathlib import Path
import csv
import re

input_dir = Path("data/ocr")
output_file = input_dir / "product_candidates.csv"

files = [
    ("左側", input_dir / "左側.txt"),
    ("中央", input_dir / "中央.txt"),
    ("右上カタログ", input_dir / "右上カタログ.txt"),
]

rows = []

# 価格表示の後にある数字を探す
price_after_label = re.compile(
    r"(?:本体価格|税込価格|税抜価格|価格)\s*[:：]?\s*([0-9,]{2,7})"
)

# 数字の後ろに円がある場合
price_before_yen = re.compile(
    r"([0-9,]{2,7})\s*円"
)

for area, file_path in files:
    if not file_path.exists():
        print(f"ファイルがありません: {file_path}")
        continue

    text = file_path.read_text(encoding="utf-8")

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        price = ""

        # 価格表示の後ろの数字を優先
        match = price_after_label.search(line)

        if match:
            price = match.group(1).replace(",", "")
        else:
            match = price_before_yen.search(line)
            if match:
                price = match.group(1).replace(",", "")

        # 価格候補として妥当な範囲か確認
        if price:
            try:
                value = int(price)
                if not 50 <= value <= 99999:
                    price = ""
            except ValueError:
                price = ""

        rows.append([
            area,
            line,
            price,
            "要確認"
        ])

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
