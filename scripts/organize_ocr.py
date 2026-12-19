
from pathlib import Path
import csv
import re

input_dir = Path("data/ocr")
output_file = input_dir / "product_candidates.csv"

regions = [
    "左上",
    "左下",
    "中央上",
    "中央下",
    "右上",
    "右下",
]

rows = []

for region in regions:
    file_path = input_dir / f"{region}.txt"

    if not file_path.exists():
        print(f"読み取りファイルなし: {file_path}")
        continue

    text = file_path.read_text(encoding="utf-8")

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        price = ""

        # 日付、商品番号、内容量などは価格候補から除外
        excluded = re.search(
            r"\d{4}[./年]|"
            r"\d{1,2}/\d{1,2}|"
            r"までこの価格|"
            r"商品番号|"
            r"\d+\s*(?:g|kg|ml|個|袋|本|缶|枚)",
            line,
            re.IGNORECASE
        )

        # 円・円記号・税込・税別が明記された数字を優先
        if not excluded:
            match = re.search(
                r"(?:¥|￥)\s*([\d,]{2,})|"
                r"([\d,]{2,})\s*円|"
                r"([\d,]{2,})\s*(?:税込|税別)",
                line
            )

            if match:
                number = next(
                    (value for value in match.groups() if value),
                    ""
                ).replace(",", "")

                if number.isdigit():
                    amount = int(number)

                    if 10 <= amount <= 99999:
                        price = str(amount)

        rows.append([
            region,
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
