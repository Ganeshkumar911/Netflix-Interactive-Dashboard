from pathlib import Path
import pandas as pd
import plotly.express as px

path = Path("dataset/netflix_titles.csv")
if not path.exists():
    raise FileNotFoundError("Place netflix_titles.csv in dataset/ first.")
df = pd.read_csv(path)
df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
df["duration_value"] = pd.to_numeric(df["duration"].astype("string").str.extract(r"(\\d+)")[0], errors="coerce")
df["duration_unit"] = df["duration"].astype("string").str.extract(r"([A-Za-z]+)$")[0]

charts = []
types = df["type"].value_counts().rename_axis("type").reset_index(name="titles")
charts.append(px.pie(types, names="type", values="titles", hole=.55, title="01 · Catalogue mix",
    color="type", color_discrete_map={"Movie":"#2878B5", "TV Show":"#2A9D8F"}))
years = df.dropna(subset=["release_year"]).groupby("release_year").size().reset_index(name="titles")
charts.append(px.line(years, x="release_year", y="titles", markers=True, title="02 · Titles by release year"))
ratings = df["rating"].dropna().value_counts().head(12).sort_values().reset_index()
ratings.columns = ["rating", "titles"]
charts.append(px.bar(ratings, x="titles", y="rating", orientation="h", title="03 · Audience ratings"))
countries = df["country"].dropna().str.split(",").explode().str.strip()
countries = countries[countries.ne("")].value_counts().head(12).sort_values().reset_index()
countries.columns = ["country", "mentions"]
charts.append(px.bar(countries, x="mentions", y="country", orientation="h", title="04 · Country mentions"))
movies = df.loc[(df["type"] == "Movie") & (df["duration_unit"].str.lower() == "min"), "duration_value"].dropna()
charts.append(px.histogram(movies, x=movies, nbins=30, title="05 · Movie runtime distribution",
    labels={"x":"Duration (minutes)", "count":"Movies"}))
box_data = df.dropna(subset=["duration_value", "type"])
charts.append(px.box(box_data, x="type", y="duration_value", color="type", points="outliers",
    title="06 · Duration values by format (different units)",
    labels={"duration_value":"Duration number", "type":"Content type"}))

sections = []
for i, fig in enumerate(charts):
    fig.update_layout(template="plotly_white", font=dict(family="Arial", size=13, color="#14213D"),
                      height=420, margin=dict(l=45, r=20, t=65, b=55))
    sections.append(fig.to_html(full_html=False, include_plotlyjs=("cdn" if i == 0 else False),
                                config={"displaylogo":False, "responsive":True}))
page = (
    '<!doctype html><html lang="en"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>Netflix Content Explorer</title><style>'
    'body{margin:0;background:#f5f7fa;color:#14213d;font-family:Arial}'
    'header{background:#14213d;color:white;padding:35px 6%}'
    'header p{max-width:750px;line-height:1.5;color:#dce5f1}'
    'main{max-width:1200px;margin:25px auto;padding:0 18px;display:grid;'
    'grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:18px}'
    '.chart{background:white;border-radius:14px;padding:8px;box-shadow:0 4px 18px #14213d12}'
    'footer{max-width:1150px;margin:15px auto 35px;padding:0 18px;color:#526174;font-size:13px}'
    '@media(max-width:480px){main{grid-template-columns:1fr}}</style></head><body>'
    '<header><div>STREAMING CATALOGUE · DATA EXPLORER</div><h1>Netflix Content Explorer</h1>'
    '<p>Explore five interactive Plotly charts. Hover for details and use chart controls to zoom, pan and reset.</p></header><main>'
    + ''.join('<section class="chart">' + section + '</section>' for section in sections)
    + '</main><footer>Source: Kaggle Netflix titles dataset. Country values count mentions; a title may list multiple countries. '
    'Use app.py for the linked content-type dropdown filter.</footer></body></html>'
)
Path("dashboard.html").write_text(page, encoding="utf-8")
print("Created dashboard.html")
