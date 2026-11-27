import urllib.request

url = "https://githubusercontent.com"
req = urllib.request.urlopen(url)
lines = [line.decode("utf-8").strip() for line in req.readlines() if line.strip()]

happ_links = [
    "#profile-title: US Proxies Auto",
    "#profile-update-interval: 6"
]

# Фильтруем по типичным портам SOCKS (1080, 4145), так как Happ по URI-ссылке лучше всего ест socks://
socks_ports = ("1080", "4145", "10808")
count = 0

for proxy in lines:
    if ":" not in proxy:
        continue
    ip, port = proxy.split(":", 1)
    if port in socks_ports:
        count += 1
        happ_links.append(f"socks://{ip}:{port}#US_SOCKS_{count}")
    if count >= 150:  # Ограничиваем до 150 штук, чтобы Happ не зависал
        break

with open("sub.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(happ_links))
