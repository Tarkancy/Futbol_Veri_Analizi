"""Uygulamanın kullandığı hazır tabloları üretir (veri/ ve modeller/).

Kullanım: python veri_hazirla.py
Sırasıyla xG modelini eğitir, xT ızgarasını öğrenir ve 262 maçın oyuncu, takım ve
şut tablolarını yazar. İlk çalıştırmada maçlar indirilir (~800 MB trafik).
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from data_loader import get_lineups, get_match_events, get_matches
from feature_engineering import (
    add_shot_values, display_names, events_to_frame, in_play, player_match_table,
    prepare_match, team_match_table)
from futbol import xt
from futbol.turnuvalar import COMPETITIONS, STAGES, team_tr
from train_xg_model import train_xg_model

DATA_DIR = Path(__file__).resolve().parent / 'veri'
MOVE_COLUMNS = ['period', 'type', 'subtype', 'outcome', 'x', 'y', 'end_x', 'end_y', 'xg']


def match_list():
    rows = []
    for key, c in COMPETITIONS.items():
        for m in get_matches(c['comp_id'], c['season_id']):
            stage = m['competition_stage']['name']
            rows.append({
                'turnuva': key, 'match_id': m['match_id'], 'tarih': m['match_date'],
                'asama': STAGES.get(stage, stage),
                'ev': team_tr(m['home_team']['home_team_name']),
                'deplasman': team_tr(m['away_team']['away_team_name']),
                'ev_gol': m['home_score'], 'deplasman_gol': m['away_score'],
            })
    return pd.DataFrame(rows)


def match_moves(match_id):
    df = events_to_frame(get_match_events(match_id))
    add_shot_values(df)
    return df.loc[df['type'].isin(['Pass', 'Carry', 'Shot']), MOVE_COLUMNS]


def match_tables(job):
    match_id, tournament = job
    events = get_match_events(match_id)
    df = prepare_match(events, display_names(get_lineups(match_id)), tournament)
    shootout = df[(df['period'] == 5) & (df['type'] == 'Shot') & (df['outcome'] == 'Goal')]
    shots = in_play(df)
    shots = shots[shots['type'] == 'Shot'][
        ['id', 'player_id', 'player', 'team', 'period', 'minute', 'x', 'y', 'outcome', 'subtype', 'body_part', 'xg',
         'goal_y', 'goal_z', 'psxg', 'keeper_id']]
    tables = player_match_table(events, df), team_match_table(df), shots
    for table in tables:
        table.insert(0, 'match_id', match_id)
    return (*tables, shootout.groupby('team').size().to_dict())


def main():
    model = train_xg_model()
    print('xG modeli:', model['evaluation']['modeller']['Yeni model'])

    matches = match_list()
    ids = matches['match_id'].tolist()
    with ProcessPoolExecutor() as pool:
        grid = xt.fit_grid(pd.concat(pool.map(match_moves, ids, chunksize=8), ignore_index=True))
    xt.GRID_PATH.write_text(json.dumps({'values': grid.round(5).tolist()}), encoding='utf-8')
    xt.load_grid.cache_clear()
    print('xT ızgarası: en yüksek değer', grid.max().round(3))

    with ProcessPoolExecutor() as pool:
        results = list(pool.map(match_tables, matches[['match_id', 'turnuva']].itertuples(index=False, name=None), chunksize=8))
    players, teams, shots = (pd.concat([r[i] for r in results], ignore_index=True) for i in range(3))
    matches['ev_penalti'] = [r[3].get(t, 0) for r, t in zip(results, matches['ev'])]
    matches['deplasman_penalti'] = [r[3].get(t, 0) for r, t in zip(results, matches['deplasman'])]

    # Oyuncunun adı maçtan maça değişmesin
    names = players.groupby('oyuncu_id')['oyuncu'].agg(lambda s: s.mode().iat[0])
    players['oyuncu'] = players['oyuncu_id'].map(names)
    key = matches.set_index('match_id')['turnuva']
    DATA_DIR.mkdir(exist_ok=True)
    for name, table in {'oyuncu_mac': players, 'takim_mac': teams, 'sutlar': shots}.items():
        table.insert(0, 'turnuva', table['match_id'].map(key))
        floats = table.select_dtypes('float').columns
        table[floats] = table[floats].round(4).astype('float32')
        table.to_parquet(DATA_DIR / f'{name}.parquet', index=False)
    matches.to_parquet(DATA_DIR / 'maclar.parquet', index=False)
    print(f'{len(matches)} maç, {len(players)} oyuncu-maç satırı, {len(shots)} şut yazıldı.')


if __name__ == '__main__':
    main()
