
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

        # 日付・内容量・商品番号らしい行は価格候補にしない
        excluded = re.search(
            r"\d{4}[./年]|"
            r"\d{1,2}/\d{1,2}|"
            r"までこの価格|"
            r"商品番号|"
            r"\d+\s*(?:g|kg|ml|L|個|袋|本|缶|枚)",
            line,
            re.IGNORECASE
        )

        # 円・税込・税別・円記号がある場合だけ価格候補にする
        if not excluded:
            match = re.search(
                r"(?:¥|￥)\s*([\d,]{3,})|"
                r"([\d,]{3,})\s*円|"
                r"([\d,]{3,})\s*(?:税込|税別)",
                line
            )

            if match:
                number = next(
                    (value for value in match.groups() if value),
                    ""
                )
                number = number.replace(",", "")

                if number.isdigit():
                    amount = int(number)
                    if 10 <= amount <= 99999:
                        price = str(amount)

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
