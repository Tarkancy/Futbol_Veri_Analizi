"""Beklenen tehdit (xT): sahadaki her bölgenin, topa orada sahip olmanın gole ne kadar yaklaştırdığı.

Karun Singh'in yöntemi: bölgenin değeri = şut atma olasılığı x şutun gol olasılığı
+ topu taşıma/pas olasılığı x gidilen bölgelerin değeri. Yakınsayana kadar yinelenir.
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

GRID_PATH = Path(__file__).resolve().parent.parent / 'modeller' / 'xt_grid.json'
COLS, ROWS = 16, 12


@lru_cache(maxsize=1)
def load_grid():
    return np.array(json.loads(GRID_PATH.read_text(encoding='utf-8'))['values'])


def zone(x, y):
    col = np.clip((np.asarray(x, float) / 120 * COLS).astype(int), 0, COLS - 1)
    row = np.clip((np.asarray(y, float) / 80 * ROWS).astype(int), 0, ROWS - 1)
    return row, col


def successful_moves(df):
    """Topu yer değiştiren başarılı pas ve top sürmeler."""
    return (df['type'].isin(['Pass', 'Carry']) & df['outcome'].isna()
            & df['end_x'].notna() & (df['period'] < 5))


def move_values(df):
    """Topu daha tehlikeli bir bölgeye götüren hareketin kattığı değer; diğerlerinde 0."""
    values = np.zeros(len(df))
    mask = successful_moves(df).to_numpy()
    if mask.any():
        moves, grid = df[mask], load_grid()
        gain = grid[zone(moves['end_x'], moves['end_y'])] - grid[zone(moves['x'], moves['y'])]
        values[mask] = np.maximum(gain, 0)
    return values


def fit_grid(df, iterations=60):
    """Olay tablosundan (x, y, end_x, end_y, type, outcome, xg) değer ızgarasını öğrenir."""
    df = df[df['period'] < 5]
    moves = df[df['type'].isin(['Pass', 'Carry']) & df['end_x'].notna()]
    done = successful_moves(moves).to_numpy()
    shots = df[(df['type'] == 'Shot') & (df['subtype'] != 'Penalty')]

    size = ROWS * COLS
    index = lambda x, y: np.ravel_multi_index(zone(x, y), (ROWS, COLS))
    start = index(moves['x'], moves['y'])
    end = index(moves['end_x'], moves['end_y'])
    move_count = np.bincount(start, minlength=size)
    shot_zone = index(shots['x'], shots['y'])
    shot_count = np.bincount(shot_zone, minlength=size)
    shot_xg = np.bincount(shot_zone, weights=shots['xg'], minlength=size)

    transition = np.zeros((size, size))
    np.add.at(transition, (start[done], end[done]), 1)
    transition /= np.maximum(move_count, 1)[:, None]
    total = np.maximum(move_count + shot_count, 1)
    values = np.zeros(size)
    for _ in range(iterations):
        values = shot_xg / total + move_count / total * (transition @ values)
    grid = values.reshape(ROWS, COLS)
    return (grid + grid[::-1]) / 2  # sol ve sağ kanat aynı değerde
