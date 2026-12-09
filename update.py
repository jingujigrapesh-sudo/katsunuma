"""気象庁のアメダス(勝沼 49151)から前日までの日平均気温と日照時間を取得し data.json に追記する。"""
import json, urllib.request, datetime as dt, os

ST = "49151"
JST = dt.timezone(dt.timedelta(hours=9))
BASE = "https://www.jma.go.jp/bosai/amedas/data/point/%s/%s_%02d.json"

def fetch_day(d):
    rec = {}
    for h in range(0, 24, 3):
        url = BASE % (ST, d.strftime("%Y%m%d"), h)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                rec.update(json.load(r))
        except Exception as e:
            print("skip", url, e)
    return rec

def val(rec, key, name):
    v = rec.get(key, {}).get(name)
    return v[0] if v and v[1] == 0 and v[0] is not None else None

def daily(d):
    cur, nxt = fetch_day(d), fetch_day(d + dt.timedelta(days=1))
    temps = []
    for h in range(1, 25):  # 1時〜24時(翌0時)の毎正時値の平均
        t = d + dt.timedelta(hours=h)
        src = nxt if h == 24 else cur
        temps.append(val(src, t.strftime("%Y%m%d%H0000"), "temp"))
    ok = [x for x in temps if x is not None]
    mean = round(sum(ok) / len(ok), 1) if len(ok) >= 20 else None
    sun = [val(cur, k, "sun10m") for k in cur if k.startswith(d.strftime("%Y%m%d"))]
    sun = [x for x in sun if x is not None]
    hours = round(sum(sun) / 60, 1) if len(sun) >= 130 else None
    return [mean, hours]

def main():
    data = json.load(open("data.json")) if os.path.exists("data.json") else {}
    today = dt.datetime.now(JST).date()
    for back in range(1, 4):  # 直近3日分を毎回取り直す（欠けの補充）
        d = dt.datetime.combine(today - dt.timedelta(days=back), dt.time(), JST)
        r = daily(d)
        if r[0] is not None or r[1] is not None:
            data[d.strftime("%Y-%m-%d")] = r
            print(d.date(), r)
    json.dump(dict(sorted(data.items())), open("data.json", "w"), ensure_ascii=False)

main()
