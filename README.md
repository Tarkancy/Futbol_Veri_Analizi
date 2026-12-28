# FC StreamAnalytics Pro ⚽

A football analytics application built with Python and Streamlit on StatsBomb open event data.
It covers 262 matches from five tournaments: World Cup 2018 and 2022, EURO 2020 and 2024, and Copa América 2024.
The interface is in Turkish.

## Pages

| Page | What it shows |
|---|---|
| Genel bakış | Tournament totals, xG created against xG conceded per team, leaders, finishing against xG |
| Maç | xG flow, result probabilities from the shots, shot map with player positions, goal-mouth map, the attack behind each goal, pass network for any part of the match, pitch maps, line-ups |
| Oyuncular | Filterable list, percentile profile by position, PDF report, comparison within or across tournaments, similar players, watch list with notes (kept in `~/.futbol_analiz`) |
| Taktik | Scatter plots per position, or any two measures you pick |
| Takımlar | Two-team comparison, expected points, pressing intensity (PPDA) and possession |
| Turnuvalar | Tournaments side by side, and one team or player across tournaments |
| Yöntem | How every number is calculated and how well the xG model performs |

## Running

Python 3.12 or newer is required.

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

`python desktop_app.py` (or `Baslat.bat` on Windows) opens the same application in its own window.
Tournament tables are included in the repository. A match is downloaded the first time it is opened and
kept in `.onbellek/`, so it opens without internet afterwards.

## xG model

Logistic regression on 6,347 non-penalty shots (570 goals). Each tournament was predicted by a model
trained only on the other four:

| Model | AUC | Log loss | Brier |
|---|---|---|---|
| Distance and angle only | 0.731 | 0.2725 | 0.0758 |
| This model | 0.783 | 0.2533 | 0.0708 |
| StatsBomb xG (reference) | 0.798 | 0.2444 | 0.0678 |

Besides distance and angle, the model uses the body part, pressure, the type of attempt, and the positions of the
goalkeeper and defenders. Penalties receive the conversion rate measured in the same tournaments (0.69).
Shoot-out penalties are not counted in any statistic.

### Post-shot xG

A second logistic regression uses the shot's xG and where the ball crossed the goal line. On 1,990 on-target
non-penalty shots, evaluated the same way:

| Model | AUC | Log loss | Brier |
|---|---|---|---|
| xG only | 0.736 | 0.5232 | 0.1735 |
| xG and placement | 0.831 | 0.4570 | 0.1479 |

For saved shots the data gives the point where the ball was stopped, so the path is extended to the goal line. That is an
estimate and may flatter the result. World Cup 2018 appears to record these points differently; it is excluded from
training and only used for testing. In the application, values are shifted so that each tournament's total equals its goals.

## Project structure

| Path | Purpose |
|---|---|
| `app.py`, `sayfalar/` | Navigation and pages |
| `futbol/` | Tables, charts, xG and xT models, PDF report, tournament definitions |
| `data_loader.py` | Downloads and caches StatsBomb data |
| `feature_engineering.py` | Shot features, player and team statistics |
| `train_xg_model.py` | Trains and evaluates the xG and post-shot xG models |
| `desktop_app.spec` | PyInstaller recipe: `python -m PyInstaller desktop_app.spec` |
| `veri_hazirla.py` | Rebuilds everything in `veri/` and `modeller/` |
| `tests/` | `python -m pytest` |
| `docs/` | Project website |
| `xg_model.pkl` | Previous distance and angle model, no longer used |

## Data source

StatsBomb open data, through `statsbombpy`. Results from a single tournament rest on few matches and should be
read as estimates.

## License

No open-source license has been selected yet.
