import csv,json
from pathlib import Path
from datetime import datetime,timezone,timedelta
base=Path(__file__).resolve().parents[1]; rows=[]
with (base/"data/prices.csv").open(encoding="utf-8-sig",newline="") as f:
 for r in csv.DictReader(f):
  try: price=float(r["price"])
  except (ValueError,KeyError): continue
  if not all(r.get(k) for k in ("area","store","item")): continue
  rows.append({k:r.get(k,"") for k in ("area","store","item","unit","tax","checked_at","period","source_url")} | {"price":price})
now=datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="minutes")
(base/"data/prices.json").write_text(json.dumps({"updated_at":now,"records":rows},ensure_ascii=False,indent=2),encoding="utf-8")
print(f"{len(rows)} records")
