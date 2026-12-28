"""Hazır tabloların ve hesap kurallarının denetimi. Çalıştırma: python -m pytest"""
import numpy as np
import pandas as pd
import pytest

from feature_engineering import clock, in_play, match_rating, ppda, shot_geometry
from futbol import tablolar, xg, xt
from futbol.turnuvalar import COMPETITIONS, FLAG_CODES, position_group


def frame(**columns):
    return pd.DataFrame(columns)


def test_every_match_total_equals_official_score():
    teams = tablolar.read('takim_mac').merge(tablolar.read('maclar'), on='match_id')
    official = teams['ev_gol'].where(teams['takim'] == teams['ev'], teams['deplasman_gol'])
    assert len(teams) == 2 * 262
    assert (teams['gol'] == official).all()


def test_shootout_goals_are_not_counted():
    goals = tablolar.players('dk2022').set_index('oyuncu')['gol']
    assert goals['Lionel Messi'] == 7
    assert goals['Kylian Mbappé'] == 8


def test_known_teams_and_tournaments_have_data():
    for key in COMPETITIONS:
        assert len(tablolar.matches(key))
        assert set(tablolar.teams(key).index) <= set(FLAG_CODES)


def test_tournament_rating_is_minutes_weighted_average():
    rows = tablolar.player_matches('dk2022')
    one = rows[rows['oyuncu'] == 'Lionel Messi']
    expected = np.average(one['puan'], weights=one['dakika'])
    assert tablolar.players('dk2022').set_index('oyuncu').at['Lionel Messi', 'puan'] == pytest.approx(expected, abs=.01)


def test_minutes_are_plausible():
    rows = tablolar.read('oyuncu_mac')
    assert rows['dakika'].between(0, 150).all()
    # Kırmızı kart yoksa takım 11 oyuncuyla oynar
    assert rows.groupby(['match_id', 'takim'])['dakika'].sum().max() < 11 * 150


def test_percentiles_stay_in_range_and_reverse_lower_is_better():
    ranks = tablolar.percentiles('euro2024')
    per90 = tablolar.players_per_90('euro2024').loc[ranks.index]
    assert ranks.min().min() >= 0 and ranks.max().max() <= 100
    keepers = per90[per90['mevki_grubu'] == 'GK']
    assert ranks.at[keepers['yenen_gol'].idxmin(), 'yenen_gol'] > ranks.at[keepers['yenen_gol'].idxmax(), 'yenen_gol']


def test_similar_players_share_position_and_exclude_target():
    per90 = tablolar.players_per_90('dk2022')
    messi = per90.index[per90['oyuncu'] == 'Lionel Messi'][0]
    found = tablolar.similar_players(per90, messi)
    assert messi not in found.index
    assert set(per90.loc[found.index, 'mevki_grubu']) == {per90.at[messi, 'mevki_grubu']}
    assert found['benzerlik'].between(0, 100).all()


def test_xg_falls_with_distance_and_penalty_is_fixed():
    def shot(x):
        distance, angle = shot_geometry(x, 40)
        return {**dict.fromkeys(xg.FEATURES, 0), 'distance': distance, 'log_distance': np.log(distance + 1),
                'angle': angle, 'keeper_to_goal': 2, 'keeper_to_shot': distance - 2, 'keeper_in_line': 1}
    values = xg.predict(pd.DataFrame([shot(112), shot(104), shot(90)]), np.array([False] * 3))
    assert values[0] > values[1] > values[2]
    assert xg.predict(pd.DataFrame([shot(108)]), np.array([True]))[0] == xg.load_model()['penalty_rate']


def test_model_beats_distance_and_angle_on_unseen_tournaments():
    models = xg.load_model()['evaluation']['modeller']
    assert models['Yeni model']['log_loss'] < models['Yalnız mesafe ve açı']['log_loss']


def test_threat_is_highest_in_front_of_goal():
    grid = xt.load_grid()
    row, col = np.unravel_index(grid.argmax(), grid.shape)
    assert col == xt.COLS - 1 and row in (5, 6)


def test_ppda_uses_opponent_build_up_area():
    df = frame(
        team=['A', 'A', 'A', 'B', 'B'], type=['Pass', 'Pass', 'Interception', 'Interception', 'Interception'],
        subtype=[None] * 5, x=[30, 100, 60, 60, 20])
    assert ppda(df, 'B') == (1, 1)  # A'nın 30'daki pası, B'nin 60'taki pas arası


def test_clock_adds_stoppage_time_and_shootout_is_excluded():
    df = frame(period=[1, 1, 2, 5], minute=[0, 47, 45, 120], second=[0, 0, 30, 0])
    assert clock(df).tolist()[:3] == [0, 47, 47.5]
    assert len(in_play(df)) == 3


@pytest.mark.parametrize('position, group', [
    ('Right Midfield', 'WG'), ('Center Defensive Midfield', 'MID'), ('Left Wing Back', 'FB'),
    ('Right Center Back', 'CB'), ('Secondary Striker', 'ST'), ('Goalkeeper', 'GK'),
])
def test_position_groups(position, group):
    assert position_group(position) == group


def test_rating_is_bounded():
    row = pd.Series(0.0, dtype=object, index=['gol', 'asist', 'kilit_pas', 'kazanilan_mudahale', 'pas_arasi', 'top_kaybi'])
    row['mevki_grubu'] = 'ST'
    assert match_rating(row) == 6
    row['gol'] = 9
    assert match_rating(row) == 10
