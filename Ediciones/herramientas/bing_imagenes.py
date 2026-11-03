"""Bing image search from a script, no browser needed (async endpoint + cookie warm-up, en-US) -> {query: [url,...]}.
Usage: python bing_imagenes.py out.json queries.txt   (one query per line; '@p ' prefix adds the word "pinterest")"""
import html, http.cookiejar, json, re, sys, time, urllib.parse, urllib.request
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 Edg/124.0",
      "Accept-Language": "en-US,en;q=0.9", "Accept": "text/html,application/xhtml+xml"}
op.open(urllib.request.Request("https://www.bing.com/?mkt=en-US", headers=UA), timeout=20).read()
out = {}
for line in open(sys.argv[2], encoding="utf-8"):
    q = line.strip()
    if not q or q.startswith("#"):
        continue
    qq = q[3:] + " pinterest" if q.startswith("@p ") else q
    try:
        u = "https://www.bing.com/images/async?" + urllib.parse.urlencode({"q": qq, "first": "0", "count": "35", "mmasync": "1",
            "mkt": "en-US", "setlang": "en", "qft": "+filterui:imagesize-large"})
        h = op.open(urllib.request.Request(u, headers=UA), timeout=25).read().decode("utf-8", "ignore")
        mu = [json.loads(html.unescape(m))["murl"] for m in re.findall(r'class="iusc"[^>]*\sm="([^"]+)"', h)]
    except Exception as e:
        print("ERR", q, e); mu = []
    WM = ("alamy.", "dreamstime.", "shutterstock.", "istockphoto.", "gettyimages.", "freepik.", "vecteezy.", "depositphotos.", "123rf.", "stock.adobe", "canstockphoto.", "bigstock")
    mu = [m for m in dict.fromkeys(mu) if not any(d in m for d in WM)]
    mu.sort(key=lambda m: 0 if "pinimg.com" in m else 1)
    out[q] = mu[:20]
    print(f"{len(out[q]):3d}  {q}", flush=True)
    time.sleep(1.0)
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
