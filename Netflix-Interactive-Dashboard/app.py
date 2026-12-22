from pathlib import Path
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

DATA = Path("dataset/netflix_titles.csv")
if not DATA.exists():
    raise FileNotFoundError("Download netflix_titles.csv from the Kaggle link in README.md and place it in dataset/.")
df = pd.read_csv(DATA)
df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
df["duration_value"] = pd.to_numeric(df["duration"].astype("string").str.extract(r"(\\d+)")[0], errors="coerce")
df["duration_unit"] = df["duration"].astype("string").str.extract(r"([A-Za-z]+)$")[0]

COLORS = {"Movie": "#2878B5", "TV Show": "#2A9D8F"}
app = Dash(__name__)
app.title = "Netflix Content Explorer"

def style(fig, height=350):
    fig.update_layout(template="plotly_white", height=height,
        margin=dict(l=45, r=20, t=35, b=50),
        font=dict(family="Arial", size=12, color="#14213D"),
        paper_bgcolor="white")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E8EDF3")
    return fig

def panel(title, subtitle, graph):
    return html.Div([html.H3(title), html.P(subtitle, className="sub"), graph], className="panel")

app.layout = html.Div([
    html.Header([
        html.Div("STREAMING CATALOGUE • DATA EXPLORER", className="eyebrow"),
        html.H1("Netflix Content Explorer"),
        html.P("Explore the catalogue by format, release year, audience rating, country and runtime."),
        html.Label("Filter all charts by content type"),
        dcc.Dropdown(id="type-filter", options=[
            {"label": "All content", "value": "All"},
            {"label": "Movies", "value": "Movie"},
            {"label": "TV Shows", "value": "TV Show"}],
            value="All", clearable=False)
    ]),
    html.Div(id="kpis", className="kpis"),
    html.Div([
        panel("01 · Catalogue mix", "How is the catalogue split by format?", dcc.Graph(id="type-chart")),
        panel("02 · Release timeline", "How many titles were released in each year?", dcc.Graph(id="year-chart")),
        panel("03 · Audience ratings", "Which ratings occur most frequently?", dcc.Graph(id="rating-chart")),
        panel("04 · Country footprint", "Which countries appear most often in metadata?", dcc.Graph(id="country-chart")),
        panel("05 · Movie runtime", "How are movie durations distributed in minutes?", dcc.Graph(id="duration-chart")),
        panel("06 · Duration values by format", "Caution: movie values are minutes; TV values are seasons.", dcc.Graph(id="box-chart"))
    ], className="grid"),
    html.Footer("Source: Kaggle Netflix Movies and TV Shows dataset. Country counts are mentions; one title may list multiple countries.")
], className="page")

@app.callback(
    Output("kpis", "children"), Output("type-chart", "figure"),
    Output("year-chart", "figure"), Output("rating-chart", "figure"),
    Output("country-chart", "figure"), Output("duration-chart", "figure"),
    Output("box-chart", "figure"), Input("type-filter", "value"))
def update_dashboard(selected):
    d = df if selected == "All" else df[df["type"] == selected]
    movies = int((d["type"] == "Movie").sum())
    shows = int((d["type"] == "TV Show").sum())
    runtime = d.loc[(d["type"] == "Movie") & (d["duration_unit"].str.lower() == "min"), "duration_value"].median()
    metrics = [("TITLES", f"{len(d):,}"), ("MOVIES", f"{movies:,}"),
               ("TV SHOWS", f"{shows:,}"), ("MEDIAN MOVIE RUNTIME", f"{runtime:.0f} min" if pd.notna(runtime) else "—")]
    kpis = [html.Div([html.Small(k), html.H2(v)], className="kpi") for k, v in metrics]

    counts = d["type"].value_counts().rename_axis("type").reset_index(name="titles")
    f1 = px.pie(counts, names="type", values="titles", hole=.55, color="type", color_discrete_map=COLORS)
    f1.update_traces(textinfo="percent+label", hovertemplate="%{label}<br>Titles: %{value:,}<br>Share: %{percent}<extra></extra>")
    f1 = style(f1)

    years = d.dropna(subset=["release_year"]).groupby("release_year").size().reset_index(name="titles")
    f2 = px.line(years, x="release_year", y="titles", markers=True, color_discrete_sequence=["#2878B5"])
    f2.update_traces(hovertemplate="Release year: %{x:.0f}<br>Titles: %{y:,}<extra></extra>")
    f2 = style(f2)

    ratings = d["rating"].dropna().value_counts().head(12).sort_values().reset_index()
    ratings.columns = ["rating", "titles"]
    f3 = px.bar(ratings, x="titles", y="rating", orientation="h", color_discrete_sequence=["#2A9D8F"])
    f3.update_traces(hovertemplate="Rating: %{y}<br>Titles: %{x:,}<extra></extra>")
    f3 = style(f3)

    countries = d["country"].dropna().str.split(",").explode().str.strip()
    countries = countries[countries.ne("")]
    countries = countries.value_counts().head(12).sort_values().reset_index()
    countries.columns = ["country", "mentions"]
    f4 = px.bar(countries, x="mentions", y="country", orientation="h", color_discrete_sequence=["#E9C46A"])
    f4.update_traces(hovertemplate="Country: %{y}<br>Title mentions: %{x:,}<extra></extra>")
    f4 = style(f4)

    movie_minutes = d.loc[(d["type"] == "Movie") & (d["duration_unit"].str.lower() == "min"), "duration_value"].dropna()
    f5 = px.histogram(movie_minutes, x=movie_minutes, nbins=30,
        labels={"x": "Duration (minutes)", "count": "Movies"}, color_discrete_sequence=["#E76F51"])
    f5.update_traces(hovertemplate="Duration: %{x}<br>Movies: %{y}<extra></extra>")
    f5 = style(f5)

    box_data = d.dropna(subset=["duration_value", "type"])
    f6 = px.box(box_data, x="type", y="duration_value", color="type", color_discrete_map=COLORS, points="outliers")
    f6.update_traces(hovertemplate="Type: %{x}<br>Duration number: %{y}<extra></extra>")
    f6 = style(f6)
    return kpis, f1, f2, f3, f4, f5, f6

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)
