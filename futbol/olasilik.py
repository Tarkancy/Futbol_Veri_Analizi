"""Atılan şutların xG'sinden maç sonucunun olasılığı ve beklenen puan."""
import numpy as np


def goal_distribution(shots):
    """Takımın 0, 1, 2, ... gol atma olasılıkları.

    Aynı hücumdaki şutlardan en fazla biri gol sayılır: dönen topa atılan ikinci şut,
    ancak ilki gol olmadıysa vardır.
    """
    attacks = 1 - (1 - shots['xg']).groupby(shots['possession']).prod()
    distribution = np.array([1.0])
    for p in attacks:
        distribution = np.convolve(distribution, [1 - p, p])
    return distribution


def result_probabilities(home_shots, away_shots):
    """(ilk takım kazanır, beraberlik, ikinci takım kazanır)"""
    table = np.outer(goal_distribution(home_shots), goal_distribution(away_shots))
    return np.tril(table, -1).sum(), np.trace(table), np.triu(table, 1).sum()


def expected_points(win, draw):
    return 3 * win + draw
