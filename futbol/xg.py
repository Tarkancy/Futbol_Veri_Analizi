"""Gol beklentisi (xG) modeli.

Model bir lojistik regresyondur. Katsayıları train_xg_model.py üretir ve
modeller/xg_model.json dosyasına yazar; tahmin için scikit-learn gerekmez.
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

MODEL_PATH = Path(__file__).resolve().parent.parent / 'modeller' / 'xg_model.json'

FEATURES = [
    'distance', 'log_distance', 'angle', 'header', 'under_pressure', 'first_time',
    'volley', 'one_on_one', 'free_kick', 'counter', 'defenders_in_line',
    'defenders_near', 'keeper_to_goal', 'keeper_to_shot', 'keeper_in_line',
]


@lru_cache(maxsize=1)
def load_model():
    return json.loads(MODEL_PATH.read_text(encoding='utf-8'))


def _sigmoid(z):
    return 1 / (1 + np.exp(-z))


def predict(features, penalty):
    """Şutların gol olma olasılığı. Penaltılara sabit, ölçülmüş oran verilir."""
    model = load_model()
    coefficients = np.array([model['coefficients'][f] for f in FEATURES])
    z = model['intercept'] + features[FEATURES].to_numpy(float) @ coefficients
    return np.where(penalty, model['penalty_rate'], _sigmoid(z))


def log_odds(p):
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def post_shot_features(xg_values, goal_y, goal_z):
    """Şut sonrası xG'nin girdileri: şutun xG'si ve kalede gittiği yer."""
    off_center = np.abs(np.asarray(goal_y, float) - 40)
    height = np.asarray(goal_z, float)
    return np.column_stack([log_odds(xg_values), off_center, off_center ** 2, height, height ** 2])


def predict_post_shot(xg_values, goal_y, goal_z, penalty, tournament=None):
    """Kaleyi bulan şutun, gittiği yere göre gol olma olasılığı (PSxG).

    Turnuva düzeltmesi, turnuvanın toplam PSxG'sini attığı gole eşitler; böylece önlenen gol
    o turnuvanın ortalama kalecisine göre okunur. Penaltılara sabit, ölçülmüş oran verilir.
    """
    model = load_model()['post_shot']
    z = model['intercept'] + post_shot_features(xg_values, goal_y, goal_z) @ np.array(model['coefficients'])
    return np.where(penalty, model['penalty_rate'], _sigmoid(z + model['shifts'].get(tournament, 0)))
