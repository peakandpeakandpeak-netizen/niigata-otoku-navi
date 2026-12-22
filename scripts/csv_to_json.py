import csv
import json
from pathlib import Path
from datetime import date

csv_file = Path("data/harashin_meike_candidates.csv")
json_file = Path("data/prices.json")

records = []

if not csv_file.exists():
    print("CSVファイルがありません。既存データを維持します。")
    raise SystemExit(0)

with csv_file.open(encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)

    for row in reader:
        if row.get("確認状態") != "確認済み":
            continue

        price_text = row.get("税込価格（円）")

        if not price_text:
            print("税込価格が未入力の商品はスキップします。")
            continue

        try:
            price = int(price_text.replace(",", ""))
        except ValueError:
            continue

        if price <= 0:
            continue

        records.append({
            "area": row.get("地域", ""),
            "store": row.get("店舗名", ""),
            "item": row.get("商品名候補", ""),
            "price": price,
            "unit": row.get("規格・単位", ""),
            "tax": "税込",
            "checked_at": date.today().isoformat(),
            "period": row.get("チラシ期間", "")
        })

if not records:
    print("確認済みの商品が0件のため、既存の価格データを変更しません。")
    raise SystemExit(0)

data = {
    "updated_at": date.today().isoformat(),
    "records": records
}

json_file.write_text(
    json.dumps(data, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print(f"変換完了：{len(records)}件")
