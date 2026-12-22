# Netflix Content Explorer — Interactive Dashboard

## Dashboard question
How is the Netflix catalogue distributed across formats, release years, audience ratings, countries and movie runtimes?

## Dataset
Download the Netflix Movies and TV Shows CSV:
https://www.kaggle.com/datasets/shivamb/netflix-shows

Extract `netflix_titles.csv` into `dataset/netflix_titles.csv`. The CSV is not included in this ZIP. Check Kaggle's current licence and attribution terms.

## Project files
- `app.py`: Dash dashboard with a content-type dropdown that filters charts and KPI cards.
- `export_dashboard.py`: exports a standalone `dashboard.html` containing five interactive Plotly charts.
- `assets/style.css`: consistent responsive styling.
- `requirements.txt`: dependencies.

## Charts
1. Donut — catalogue mix.
2. Line — titles by release year.
3. Horizontal bar — audience ratings.
4. Horizontal bar — country mentions.
5. Histogram — movie runtimes.
6. Box plot — duration numbers by format. Note that movie values are minutes and TV-show values are seasons; do not compare these units as equivalent.

Plotly charts support hover, zoom, pan and reset. The Dash app has a working content-type dropdown. The standalone HTML export has interactive charts but not the linked dropdown.

## Run locally
Python 3.9+:
```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8050.

## Export standalone HTML
```bash
python export_dashboard.py
```
Open `dashboard.html` in a browser and test hover, zoom, pan and reset.

## Public deployment
Push this repository to GitHub and create a Render Web Service.
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:server`
- Add `server = app.server` immediately after `app = Dash(__name__)` in `app.py`.
Make sure the dataset is available to the deployed service and that the licence permits your distribution method. Test the public URL in a private browser window.

Alternative: publish `dashboard.html` using GitHub Pages. This gives viewers the interactive charts, but not the Dash dropdown.

## GitHub
```bash
git init
git add .
git commit -m "Build interactive Netflix dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/Netflix-Interactive-Dashboard.git
git push -u origin main
```

## Submission checklist
- [ ] Dataset is at `dataset/netflix_titles.csv`
- [ ] Dash app starts without errors
- [ ] Dropdown updates charts and KPI cards
- [ ] Hover works on at least two charts
- [ ] Zoom, pan and reset work
- [ ] At least five distinct chart types are present
- [ ] Exported `dashboard.html` opens in a fresh browser
- [ ] README and data-source attribution are included
- [ ] Public GitHub or hosted dashboard URL is tested

## Interpretation notes
Release year is not the Netflix date-added year. Country values count mentions because a title can list multiple countries. Missing metadata is excluded from the relevant charts. Movie minutes and TV-show season counts are different units.
