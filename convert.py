import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

HOST = "://githubusercontent.com"
PATH = "/hproxy-com/free-proxy-list/main/by-country/US.txt"
SOURCE_URL = "https://" + HOST + PATH

TEST_URL = "https://cloudflare.com"
TIMEOUT = (2.0, 2.5)
MAX_THREADS = 150
MAX_PROXIES = 100


def check_proxy(proxy):
    # Проверяем только SOCKS5 и SOCKS4 — Happ поддерживает их по схеме socks://
    for proto in ("socks5h", "socks4"):
        proxies_dict = {
            "http": f"{proto}://{proxy}",
            "https": f"{proto}://{proxy}",
        }
        try:
            start = time.time()
            resp = requests.get(TEST_URL, proxies=proxies_dict, timeout=TIMEOUT)
            if resp.status_code == 204 and len(resp.content) == 0:
                latency = int((time.time() - start) * 1000)
                return (latency, proxy.split(":"), f"socks://{proxy}")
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

    # Максимум 2 порта на один IP, чтобы список не забивался одним сервером
    filtered = []
    ip_counts = {}
    for latency, ip, link in working:
        if ip_counts.get(ip, 0) < 2:
            ip_counts[ip] = ip_counts.get(ip, 0) + 1
            filtered.append((latency, link))
        if len(filtered) >= MAX_PROXIES:
            break

    happ_links = [
        "#profile-title: US SOCKS Live",
        "#profile-update-interval: 6"
    ]

    for i, (latency, link) in enumerate(filtered, 1):
        happ_links.append(f"{link}#US_{i}_{latency}ms")

    with open("sub.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(happ_links))


if __name__ == "__main__":
    main()
