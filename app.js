let rows = [];

async function load() {
  try {
    const r = await fetch("data/prices.json");
    const j = await r.json();
    rows = j.records || [];
    document.getElementById("updated").textContent =
      "更新：" + (j.updated_at || "未設定");
    render();
  } catch (e) {
    document.getElementById("notice").textContent =
      "価格データを読み込めません。";
  }
}

function render() {
  const a = document.getElementById("area").value;
  const i = document.getElementById("item").value;

  document.getElementById("title").textContent =
    i + "の価格ランキング";

  const found = rows
    .filter(x => x.item === i && (a === "全県" || x.area === a))
    .sort((x, y) => x.price - y.price);

  const out = document.getElementById("results");
  out.replaceChildren();

  document.getElementById("notice").textContent = found.length
    ? "掲載情報のある店舗を価格順に表示しています。容量・税込/税抜・特売期間を確認してください。"
    : "この条件の掲載データはまだありません。価格情報が追加されると表示されます。";

  found.forEach((x) => {
    const isBest = Number(x.price) === Number(found[0].price);

    const c = document.createElement("article");
    c.className = "card" + (isBest ? " best" : "");

    if (isBest) {
      const badge = document.createElement("div");
      badge.textContent = "★ 最安値";
      badge.style.cssText =
        "display:inline-block;background:#16784a;color:white;padding:5px 12px;border-radius:20px;font-size:13px;font-weight:bold;margin-bottom:8px;";
      c.append(badge);
    }

    const s = document.createElement("div");
    s.className = "store";
    s.textContent = x.store + "｜" + x.area;

    const p = document.createElement("div");
    p.className = "price";
    p.textContent = "¥" + Number(x.price).toLocaleString("ja-JP");

    const m = document.createElement("div");
    m.className = "meta";
    m.textContent = [
      x.unit,
      x.tax,
      "確認日 " + x.checked_at,
      x.period
    ].filter(Boolean).join("・");

    c.append(s, p, m);
    out.append(c);
  });
}

document.getElementById("search").addEventListener("click", render);
load();
