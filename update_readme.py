import re, datetime
import pandas as pd

df = pd.read_csv("predictions.csv")
table = df.to_markdown(index=False)  # butuh package 'tabulate'
now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

content = f"_Update terakhir: {now}_\n\n{table}\n\n![chart](prediction.png)"

with open("README.md", encoding="utf-8") as f:
    readme = f.read()

readme = re.sub(
    r"<!-- PREDICTION:START -->.*?<!-- PREDICTION:END -->",
    f"<!-- PREDICTION:START -->\n{content}\n<!-- PREDICTION:END -->",
    readme, flags=re.S,
)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
