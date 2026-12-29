"""Rakit halaman GitHub Pages ke _site/ dari history.csv, predictions.csv, backtest.csv (stdlib saja)."""
import calendar, csv, datetime, json, pathlib, re, shutil

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "site", ROOT / "_site"
BULAN = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
HARI = "Senin Selasa Rabu Kamis Jumat Sabtu Minggu".split()
TARGETS = {"abs": "Perubahan harga penutupan", "hl": "Rentang High-Low dalam sehari"}

def read(name):
    with open(ROOT / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def num(v, d=2):
    return f"{float(v):.{d}f}".replace(".", ",")

def load_days():
    days = {}
    for r in read("history.csv"):
        d = {}
        for k in TARGETS:
            a = r[f"{k}_aktual"]
            v = {s: float(r[f"{k}_{s}"]) for s in ("pred", "lo", "hi")}
            v["a"] = float(a) if a else None
            v["s"] = "tunggu" if not a else "masuk" if v["lo"] <= v["a"] <= v["hi"] else "meleset"
            d[k] = v
        days[r["Tanggal"]] = d
    return dict(sorted(days.items()))

def load_prices(latest):
    """Kisaran harga dari predictions.csv, hanya kalau tanggalnya sama dengan hari terakhir di riwayat."""
    out = {}
    for r in read("predictions.csv"):
        for k, name in TARGETS.items():
            if r["Target"] == name and r["Prediksi untuk"] == latest:
                out[k] = [p.replace(",", ".") for p in re.findall(r"\$[\d,]+", r["Kisaran harga (USD)"])]
    return out

def cell(date, d, scale):
    if not d:
        return f'<td><span class="day none"><b>{date.day}</b></span></td>'
    parts, cls = [], []
    for k in TARGETS:
        v, m = d[k], scale[k]
        x = lambda n: f"{min(n / m, 1) * 100:.1f}%"
        cls.append(f"{k}-{v['s']}")
        dot = f'<i class="dot" style="left:{x(v["a"])}"></i>' if v["a"] is not None else ""
        val = f'{num(v["a"])}<small>%</small>' if v["a"] is not None else ""
        word = {"tunggu": "menunggu"}.get(v["s"], v["s"])
        parts.append(f'<span class="t-{k} val">{val}</span>'
                     f'<span class="t-{k} bar" aria-hidden="true"><i class="rng" style="left:{x(v["lo"])};width:{(min(v["hi"], m) - v["lo"]) / m * 100:.1f}%"></i>{dot}</span>'
                     f'<span class="t-{k} word">{word}</span>')
    return (f'<td><button class="day {" ".join(cls)}" type="button" data-d="{date}">'
            f'<b>{date.day}</b>{"".join(parts)}</button></td>')

def month(y, m, days, scale):
    rows = ""
    for week in calendar.Calendar().monthdatescalendar(y, m):
        rows += "<tr>" + "".join(cell(d, days.get(str(d)), scale) if d.month == m else "<td></td>" for d in week) + "</tr>"
    head = "".join(f'<th scope="col"><abbr title="{h}">{h[:3]}</abbr></th>' for h in HARI)
    return (f'<table class="month" data-m="{BULAN[m - 1]} {y}"><caption>{BULAN[m - 1]} {y}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>")

def build():
    days = load_days()
    latest = max(days)
    scale = {k: max(max(d[k]["hi"], d[k]["a"] or 0) for d in days.values()) * 1.04 for k in TARGETS}
    prices = load_prices(latest)
    months = sorted({(int(d[:4]), int(d[5:7])) for d in days})
    bt = {r["Target"]: r for r in read("backtest.csv")}

    count = {k: (sum(d[k]["s"] == "masuk" for d in days.values()), sum(d[k]["s"] != "tunggu" for d in days.values())) for k in TARGETS}
    heads = "".join(f'<span class="t-{k}">{h} dari {n} hari masuk kisaran</span>' for k, (h, n) in count.items())

    def row(label, below, inside, above, note):
        seg = "".join(f'<i class="{c}" style="width:{v:.2f}%"></i>' for c, v in (("lo", below), ("in", inside), ("hi", above)))
        return (f'<tr><th scope="row">{label}<small>{note}</small></th><td class="n in">{num(inside, 1)}%</td>'
                f'<td class="g" aria-hidden="true"><div class="cov">{seg}</div></td><td class="n">{num(below, 1)}%</td><td class="n">{num(above, 1)}%</td></tr>')

    cov = ""
    for k, name in TARGETS.items():
        cov += f'<tbody><tr class="grp"><th colspan="5" scope="rowgroup">{name}</th></tr>'
        done = [d[k] for d in days.values() if d[k]["a"] is not None]
        if done:
            pct = lambda f: sum(map(f, done)) / len(done) * 100
            cov += row("Langsung", pct(lambda v: v["a"] < v["lo"]), pct(lambda v: v["s"] == "masuk"), pct(lambda v: v["a"] > v["hi"]), f"{len(done)} hari")
        b = bt[name]
        cov += row("Backtest", *(float(b[c]) for c in ("Di bawah batas (%)", "Masuk kisaran (%)", "Di atas batas (%)")), "365 hari") + "</tbody>"

    a, z = (datetime.date.fromisoformat(s) for s in bt[TARGETS["abs"]]["Periode"].split(" s/d "))
    tgl = lambda d: f"{d.day} {BULAN[d.month - 1]} {d.year}"
    n = count["abs"][1]
    caveat = (f"Rekam jejak langsung baru {n} hari, jadi persentasenya masih mudah bergeser jauh. "
              "Backtest 365 hari lebih layak dijadikan pegangan." if n < 100 else
              f"Rekam jejak langsung sudah {n} hari dan bisa dibandingkan dengan backtest.")
    data = {"days": days, "prices": prices, "latest": latest, "scale": scale}
    repl = {
        "HEADLINE": heads,
        "MONTHS": "".join(month(y, m, days, scale) for y, m in reversed(months)),
        "COVERAGE": cov,
        "PERIODE": f"{tgl(a)} sampai {tgl(z)}",
        "CAVEAT": caveat,
        "UPDATED": tgl(datetime.date.fromisoformat(latest)),
        "DATA": json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"),
    }
    page = (SRC / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: repl[m[1]], page)

    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("template.html"))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(f"_site/index.html: {len(days)} hari, terakhir {latest}")

if __name__ == "__main__":
    build()
