"""xG modelini eğitir, turnuva dışarıda bırakarak ölçer ve modeller/ klasörüne yazar.

Ölçüm: her turnuva için model diğer dört turnuvayla eğitilir ve yalnız o turnuvada
denenir. Kaydedilen model beş turnuvanın tamamıyla eğitilir.
"""
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data_loader import get_match_events, get_matches
from feature_engineering import ON_TARGET, shot_features
from futbol.turnuvalar import COMPETITIONS
from futbol.xg import FEATURES, MODEL_PATH

BASELINE = ['distance', 'angle']


def new_model():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000))


def collect_shots():
    """Seri penaltılar dışındaki bütün şutlar."""
    jobs = [(key, m['match_id']) for key, c in COMPETITIONS.items()
            for m in get_matches(c['comp_id'], c['season_id'])]

    def match_shots(job):
        key, match_id = job
        return [
            {**shot_features(e), 'turnuva': key, 'match_id': match_id,
             'gol': int(e['shot']['outcome']['name'] == 'Goal'),
             'isabetli': e['shot']['outcome']['name'] in ON_TARGET,
             'penalti': e['shot']['type']['name'] == 'Penalty',
             'statsbomb_xg': e['shot']['statsbomb_xg']}
            for e in get_match_events(match_id) if e['type']['name'] == 'Shot' and e['period'] < 5
        ]

    with ThreadPoolExecutor(8) as pool:
        return pd.DataFrame([row for rows in pool.map(match_shots, jobs) for row in rows])


def held_out_predictions(shots, features):
    """Her turnuvayı, onu hiç görmemiş bir modelle tahmin eder."""
    predictions = pd.Series(0.0, index=shots.index)
    for key in shots['turnuva'].unique():
        test = shots['turnuva'] == key
        model = new_model().fit(shots.loc[~test, features], shots.loc[~test, 'gol'])
        predictions[test] = model.predict_proba(shots.loc[test, features])[:, 1]
    return predictions


def scores(y, p):
    return {'auc': round(roc_auc_score(y, p), 3), 'log_loss': round(log_loss(y, p), 4),
            'brier': round(brier_score_loss(y, p), 4), 'toplam_xg': round(float(p.sum()), 1)}


def calibration(y, p, bins=8):
    """Şutları tahmine göre eşit gruplara böler: tahmin edilen ve gerçekleşen gol oranı."""
    groups = pd.qcut(p, bins, labels=False)
    table = pd.DataFrame({'tahmin': p, 'gercek': y}).groupby(groups).agg(
        tahmin=('tahmin', 'mean'), gercek=('gercek', 'mean'), sut=('gercek', 'size'))
    return table.round(4).to_dict('records')


def train_xg_model():
    shots = collect_shots()
    open_play = shots[~shots['penalti']].reset_index(drop=True)
    y = open_play['gol']

    baseline = held_out_predictions(open_play, BASELINE)
    full = held_out_predictions(open_play, FEATURES)

    pipeline = new_model().fit(open_play[FEATURES], y)
    scaler, regression = pipeline[0], pipeline[1]
    coefficients = regression.coef_[0] / scaler.scale_
    intercept = regression.intercept_[0] - (scaler.mean_ * coefficients).sum()

    # Kaleyi bulan şutlar için: aynı xG'nin gole dönüşme oranı daha yüksektir
    on_target = open_play['isabetli']
    p = full[on_target].clip(1e-4, 1 - 1e-4)
    log_odds = np.log(p / (1 - p)).to_numpy()[:, None]
    adjust = LogisticRegression(C=1e6).fit(log_odds, y[on_target])

    penalties = shots.loc[shots['penalti'], 'gol']
    model = {
        'intercept': float(intercept),
        'coefficients': dict(zip(FEATURES, map(float, coefficients))),
        'standardized': dict(zip(FEATURES, map(float, regression.coef_[0]))),
        'penalty_rate': round(float(penalties.mean()), 4),
        'penalty_count': int(len(penalties)),
        'on_target': {'intercept': float(adjust.intercept_[0]), 'slope': float(adjust.coef_[0][0])},
        'evaluation': {
            'sut': int(len(open_play)), 'gol': int(y.sum()),
            'modeller': {
                'Yalnız mesafe ve açı': scores(y, baseline),
                'Yeni model': scores(y, full),
                'StatsBomb xG': scores(y, open_play['statsbomb_xg']),
            },
            'turnuvalar': {
                key: {'sut': int(m.sum()), 'gol': int(y[m].sum()), **scores(y[m], full[m])}
                for key in COMPETITIONS for m in [open_play['turnuva'] == key]
            },
            'kalibrasyon': calibration(y, full),
        },
    }
    MODEL_PATH.parent.mkdir(exist_ok=True)
    MODEL_PATH.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding='utf-8')
    return model


if __name__ == '__main__':
    result = train_xg_model()
    print(json.dumps(result['evaluation']['modeller'], ensure_ascii=False, indent=2))
    print('Penaltı gol oranı:', result['penalty_rate'], f"({result['penalty_count']} penaltı)")
