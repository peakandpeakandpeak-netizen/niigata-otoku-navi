from pathlib import Path
import csv
import re

input_dir = Path("data/ocr")
output_file = input_dir / "product_candidates.csv"

rows = []

# OCRで作成されたテキストファイルをすべて読み込む
files = sorted(input_dir.glob("*.txt"))

price_pattern = re.compile(
    r"([0-9,]{2,7})\s*円"
)

for file_path in files:
    text = file_path.read_text(encoding="utf-8")

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        price = ""

        match = price_pattern.search(line)

        if match:
            candidate = match.group(1).replace(",", "")

            try:
                value = int(candidate)

                if 50 <= value <= 99999:
                    price = candidate

            except ValueError:
                pass

        rows.append([
            file_path.stem,
            line,
            price,
            "要確認"
        ])

with output_file.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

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
