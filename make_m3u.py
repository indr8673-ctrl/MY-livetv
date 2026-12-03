from urllib.parse import urlencode
import cloudscraper

BASE_URL = "https://bdixbd.net"
LIST_URL = f"{BASE_URL}/watch/list"
OUTPUT_FILE = "bdixbd_720_playlist.m3u"
DEVICE_ID = "web-hhwpfe3f"
GROUP_PREFIX = "EasyISP24"

scraper = cloudscraper.create_scraper()
scraper.headers.update({
    "Referer": f"{BASE_URL}/",
    "Origin": BASE_URL,
})


def build_playlist():
    res = scraper.get(LIST_URL, timeout=15)
    res.raise_for_status()
    data = res.json()

    token = data.get("token", "")
    channels = data.get("channels", [])
    print(f"Total channels in list: {len(channels)}")

    entries = []
    for ch in channels:
        ch_id = str(ch.get("id", "")).strip()
        name = str(ch.get("name", ch_id)).strip()
        group = str(ch.get("group", "Other")).strip() or "Other"
        logo = str(ch.get("logo", "")).strip()
        if logo.startswith("/"):
            logo = f"{BASE_URL}{logo}"

        if not ch_id or not name:
            continue

        query = {"device": DEVICE_ID, "web": "1"}
        if token:
            query["token"] = token

        stream_url = f"{BASE_URL}/play/{ch_id}/720/index.m3u8?{urlencode(query)}"

        # প্রতিটি চ্যানেলের 720/index.m3u8 আলাদাভাবে যাচাই
        try:
            check = scraper.get(stream_url, timeout=10)
            if check.status_code != 200 or "#EXTM3U" not in check.text:
                print(f"Skip {name} ({ch_id}) -> status {check.status_code}")
                continue
        except Exception as e:
            print(f"Error {name} ({ch_id}) -> {e}")
            continue

        extinf = (
            f'#EXTINF:-1 tvg-id="{ch_id}" tvg-name="{name}" '
            f'tvg-logo="{logo}" group-title="{GROUP_PREFIX} - {group}",{name}\n'
        )
        entries.append(f"{extinf}{stream_url}\n")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        f.writelines(entries)

    print(f"Saved {len(entries)} working channels to {OUTPUT_FILE}")


if __name__ == "__main__":
    build_playlist()
