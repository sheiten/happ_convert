import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

HOST = "raw.githubusercontent.com"
PATH = "/hproxy-com/free-proxy-list/main/by-country/US.txt"
SOURCE_URL = "https://" + HOST + PATH

TEST_URL = "http://cloudflare.com"
TIMEOUT = (1.5, 2.0)
MAX_THREADS = 150
MAX_PROXIES = 100


def check_proxy(proxy):
    port = proxy.split(":")[-1]
    protocols = ["socks5h", "http"] if port in ("1080", "4145", "10808", "9050") else ["http", "socks5h"]

    for proto in protocols:
        proxies_dict = {
            "http": f"{proto}://{proxy}",
            "https": f"{proto}://{proxy}",
        }
        try:
            start = time.time()
            resp = requests.get(TEST_URL, proxies=proxies_dict, timeout=TIMEOUT)
            if resp.status_code in (200, 204):
                latency = int((time.time() - start) * 1000)
                scheme = "socks" if proto.startswith("socks") else "http"
                return (latency, f"{scheme}://{proxy}")
        except Exception:
            continue
    return None


def main():
    resp = requests.get(SOURCE_URL, timeout=15)
    resp.raise_for_status()
    raw_lines = list(set(
        line.strip()
        for line in resp.text.splitlines()
        if ":" in line
    ))

    working = []
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = {executor.submit(check_proxy, p): p for p in raw_lines}
        for future in as_completed(futures):
            result = future.result()
            if result:
                working.append(result)

    working.sort(key=lambda x: x)
    working = working[:MAX_PROXIES]

    happ_links = [
        "#profile-title: US Live Proxies",
        "#profile-update-interval: 6"
    ]

    for i, (latency, link) in enumerate(working, 1):
        happ_links.append(f"{link}#US_{i}_{latency}ms")

    with open("sub.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(happ_links))


if __name__ == "__main__":
    main()
