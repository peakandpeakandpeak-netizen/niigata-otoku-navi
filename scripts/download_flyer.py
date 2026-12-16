
from pathlib import Path
from urllib.request import Request, urlopen

# 原信・女池店のチラシ画像（動作確認用）
FLYER_URL = (
    "https://www.harashinnarus.jp/hnhp_wp/wp-content/"
    "uploads/2026/12/%E5%90%84%E5%BA%97261215%E9%80%9Aqwert.jpg"
)

# 保存先
SAVE_PATH = Path("data/flyers/harashin_meike.jpg")


def main():
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)

    request = Request(
        FLYER_URL,
        headers={"User-Agent": "NiigataOtokuNavi/1.0"}
    )

    with urlopen(request, timeout=30) as response:
        image_data = response.read()

    if not image_data.startswith(b"\xff\xd8\xff"):
        raise ValueError("画像形式を確認できませんでした。")

    SAVE_PATH.write_bytes(image_data)

    print("チラシ画像のダウンロードに成功しました。")
    print(f"保存先：{SAVE_PATH}")


if __name__ == "__main__":
    main()
