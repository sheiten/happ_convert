import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

SOURCE_URL = "https://githubusercontent.com"
TEST_URL = "http://cloudflare.com"  # Легкий эндпоинт для проверки
TIMEOUT = 4  # Максимальное время ожидания ответа в секундах
MAX_THREADS = 50  # Количество потоков для быстрой проверки
MAX_PROXIES = 100  # Максимум живых прокси в итоговой подписке


def check_proxy(proxy):
    # Определяем вероятный порядок проверки протоколов по порту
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
                # Приводим имя схемы к формату Happ
                scheme = "socks" if proto.startswith("socks") else "http"
                return (latency, f"{scheme}://{proxy}")
        except Exception:
            continue
    return None


def main():
    req = urllib.request.urlopen(SOURCE_URL)
    raw_lines = list(set(
        line.decode("utf-8").strip()
        for line in req.readlines()
        if ":" in line.decode("utf-8")
    ))

    working = []
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = {executor.submit(check_proxy, p): p for p in raw_lines}
        for future in as_completed(futures):
            result = future.result()
            if result:
                working.append(result)

    # Сортируем от самых быстрых (меньше мс) к более медленным
    working.sort(key=lambda x: x[0])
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
