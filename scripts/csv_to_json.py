import csv
import json
from pathlib import Path
from datetime import date

csv_file = Path("data/harashin_meike_candidates.csv")
json_file = Path("data/prices.json")

records = []

with csv_file.open(encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)

    for row in reader:
        # 要確認の商品は公開データに入れない
        if row.get("確認状態") != "確認済み":
            continue

        price = row.get("税込価格（円）") or row.get("本体価格（円）")

        if not price:
            continue

        records.append({
            "area": row.get("地域", ""),
            "store": row.get("店舗名", ""),
            "item": row.get("商品名候補", ""),
            "price": int(price),
            "unit": row.get("規格・単位", ""),
            "tax": "税込" if row.get("税込価格（円）") else "税区分要確認",
            "checked_at": date.today().isoformat(),
            "period": row.get("チラシ期間", "")
        })

data = {
    "updated_at": date.today().isoformat(),
    "records": records
}

json_file.write_text(
    json.dumps(data, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print(f"変換完了：{len(records)}件")
