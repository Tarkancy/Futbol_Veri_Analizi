"""xG ve şut sonrası xG (PSxG) modellerini eğitir, turnuva dışarıda bırakarak ölçer ve modeller/ klasörüne yazar.

Ölçüm: her turnuva için model diğer dört turnuvayla eğitilir ve yalnız o turnuvada
denenir. Kaydedilen model beş turnuvanın tamamıyla eğitilir.
"""
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from data_loader import get_match_events, get_matches
from feature_engineering import ON_TARGET, goal_mouth, shot_features
from futbol.turnuvalar import COMPETITIONS
from futbol.xg import FEATURES, MODEL_PATH, post_shot_features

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
             'x': e['location'][0], 'y': e['location'][1],
             **dict(zip(('end_x', 'end_y', 'end_z'), e['shot']['end_location'])),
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


def train_post_shot_model(shots, held_out_xg, final_xg):
    """Kaleyi bulan, penaltı dışı şutlarda gol olasılığı: şutun xG'si ve kaledeki yeri.

    Eğitim ve ölçüm, turnuvayı görmemiş modelin xG'siyle yapılır; turnuva düzeltmesi uygulamanın
    kullandığı son modelin xG'siyle. Kurtarılan şutların bitiş yerini farklı yazan turnuva eğitime girmez, yalnız denenir.
    """
    at_line = shots['turnuva'].map(lambda key: COMPETITIONS[key].get('bitis_kale_cizgisinde', False))
    parts = [goal_mouth(*(part[c] for c in ('x', 'y', 'end_x', 'end_y', 'end_z')), at_goal_line=flag)
             for flag, part in shots.groupby(at_line)]
    goal_y, goal_z = (pd.concat([p[i] for p in parts]).reindex(shots.index) for i in (0, 1))
    y, inputs = shots['gol'], post_shot_features(held_out_xg, goal_y, goal_z)
    predictions = {name: pd.Series(0.0, index=shots.index) for name in ('Yalnız xG', 'xG ve kaledeki yer')}
    for key in shots['turnuva'].unique():
        test = (shots['turnuva'] == key).to_numpy()
        train = ~test & ~at_line.to_numpy()
        for (name, p), columns in zip(predictions.items(), (slice(0, 1), slice(None))):
            model = new_model().fit(inputs[train][:, columns], y[train])
            p[test] = model.predict_proba(inputs[test][:, columns])[:, 1]

    train = ~at_line.to_numpy()
    intercept, coefficients, _ = raw_coefficients(new_model().fit(inputs[train], y[train]))
    base = intercept + post_shot_features(final_xg, goal_y, goal_z) @ coefficients
    shifts = {}
    for key in COMPETITIONS:
        rows = (shots['turnuva'] == key).to_numpy()
        shifts[key] = float(brentq(lambda s: (1 / (1 + np.exp(-base[rows] - s))).sum() - y[rows].sum(), -5, 5))
    return {
        'intercept': float(intercept), 'coefficients': [float(c) for c in coefficients], 'shifts': shifts,
        'evaluation': {
            'sut': len(shots), 'gol': int(y.sum()),
            'modeller': {name: scores(y, p) for name, p in predictions.items()},
            'turnuvalar': {key: {name: scores(y[rows], p[rows]) for name, p in predictions.items()}
                           for key in COMPETITIONS for rows in [shots['turnuva'] == key]},
        },
    }


def raw_coefficients(pipeline):
    """Standartlaştırılmış girdilerle eğitilen modelin ham girdiler için sabiti ve katsayıları."""
    scaler, regression = pipeline[0], pipeline[1]
    coefficients = regression.coef_[0] / scaler.scale_
    return regression.intercept_[0] - (scaler.mean_ * coefficients).sum(), coefficients, regression.coef_[0]


def train_xg_model():
    shots = collect_shots()
    open_play = shots[~shots['penalti']].reset_index(drop=True)
    y = open_play['gol']

    baseline = held_out_predictions(open_play, BASELINE)
    full = held_out_predictions(open_play, FEATURES)

    intercept, coefficients, standardized = raw_coefficients(new_model().fit(open_play[FEATURES], y))
    on_target = open_play['isabetli']
    z = intercept + open_play[FEATURES].to_numpy(float) @ coefficients
    final = pd.Series(1 / (1 + np.exp(-z)), index=open_play.index)
    post_shot = train_post_shot_model(*(t[on_target].reset_index(drop=True) for t in (open_play, full, final)))

    penalties = shots.loc[shots['penalti'], 'gol']
    post_shot['penalty_rate'] = round(float(shots.loc[shots['penalti'] & shots['isabetli'], 'gol'].mean()), 4)
    model = {
        'intercept': float(intercept),
        'coefficients': dict(zip(FEATURES, map(float, coefficients))),
        'standardized': dict(zip(FEATURES, map(float, standardized))),
        'penalty_rate': round(float(penalties.mean()), 4),
        'penalty_count': int(len(penalties)),
        'post_shot': post_shot,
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
    print(json.dumps(result['post_shot']['evaluation'], ensure_ascii=False, indent=2))
    print('Penaltı gol oranı:', result['penalty_rate'], f"({result['penalty_count']} penaltı)")
