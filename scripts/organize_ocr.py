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

# 円表示や価格らしい数字を探す
price_pattern = re.compile(
    r"(?:[¥￥]\s*|)(\d{1,2},?\d{3})(?:\s*円)?"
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

        # 日付や商品番号らしい行は除外
        if re.search(r"20\d{2}|商品番号|JAN|TEL", line):
            continue

        matches = price_pattern.findall(line)

        price = ""
        if matches:
            candidate = matches[-1].replace(",", "")

            # 50円～99999円の範囲だけ候補にする
            if candidate.isdigit() and 50 <= int(candidate) <= 99999:
                price = candidate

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
