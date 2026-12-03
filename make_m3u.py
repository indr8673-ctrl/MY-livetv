from urllib.parse import urlencode
import cloudscraper

BASE_URL = "https://bdixbd.net"
LIST_URL = f"{BASE_URL}/watch/list"
OUTPUT_FILE = "bdixbd_playlist.m3u"
DEVICE_ID = "web-python01"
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
    print(f"Site: {data.get('name')} | Channels found: {len(channels)} | Token: {bool(token)}")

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

        query = {"device": DEVICE_ID}
        if token:
            query["token"] = token
        stream_url = f"{BASE_URL}/play/{ch_id}/web.m3u8?{urlencode(query)}"

        extinf = (
            f'#EXTINF:-1 tvg-id="{ch_id}" tvg-name="{name}" '
            f'tvg-logo="{logo}" group-title="{GROUP_PREFIX} - {group}",{name}\n'
        )
        entries.append(f"{extinf}{stream_url}\n")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        f.writelines(entries)

    print(f"Saved {len(entries)} channels to {OUTPUT_FILE}")


if __name__ == "__main__":
    build_playlist()
