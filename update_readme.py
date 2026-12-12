import re, datetime
import pandas as pd

df = pd.read_csv("predictions.csv")
table = df.to_markdown(index=False)  # butuh package 'tabulate'
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

# riwayat 7 hari terakhir yang nilai aktualnya sudah ada (✅ = aktual masuk kisaran 80%)
h = pd.read_csv("history.csv").dropna().tail(7).iloc[::-1]
cek = lambda r, k: f"{r[k+'_pred']:.2f} ({r[k+'_lo']:.2f} - {r[k+'_hi']:.2f}) → {r[k+'_aktual']:.2f} {'✅' if r[k+'_lo'] <= r[k+'_aktual'] <= r[k+'_hi'] else '❌'}"
riwayat = pd.DataFrame({
    "Tanggal": h["Tanggal"],
    "Perubahan penutupan (%): prediksi (80%) → aktual": [cek(r, "abs") for _, r in h.iterrows()],
    "Rentang High-Low (%): prediksi (80%) → aktual":    [cek(r, "hl") for _, r in h.iterrows()],
}).to_markdown(index=False) if len(h) else "_Belum ada (nilai aktual muncul sehari setelah tanggal prediksi)._"

# backtest walk-forward kisaran 80% (dari cell 9 notebook)
bt = pd.read_csv("backtest.csv")
backtest = (f"Periode {bt['Periode'][0]}. Ideal: masuk 80%, di bawah 10%, di atas 10%.\n\n"
            + bt.drop(columns="Periode").to_markdown(index=False))

content = (f"_Update terakhir: {now}_\n\n{table}\n\n![chart](prediction.png)\n\n"
           f"### Riwayat prediksi vs aktual\n\n{riwayat}\n\n"
           f"### Backtest kisaran 80% (365 hari terakhir)\n\n{backtest}")

with open("README.md", encoding="utf-8") as f:
    readme = f.read()

readme = re.sub(
    r"<!-- PREDICTION:START -->.*?<!-- PREDICTION:END -->",
    f"<!-- PREDICTION:START -->\n{content}\n<!-- PREDICTION:END -->",
    readme, flags=re.S,
)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
