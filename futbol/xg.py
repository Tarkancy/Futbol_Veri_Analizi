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


def on_target_probability(xg_values):
    """Kaleyi bulduğu bilinen bir şutun gol olma olasılığı."""
    params = load_model()['on_target']
    p = np.clip(np.asarray(xg_values, float), 1e-4, 1 - 1e-4)
    return _sigmoid(params['intercept'] + params['slope'] * np.log(p / (1 - p)))
