"""Ham StatsBomb olaylarından tablo, şut özelliği ve oyuncu/takım sayısı üretir.

Saha 120 x 80 birimdir; her takım soldan sağa (x = 120'deki kaleye) hücum eder.
Seri penaltılar (5. periyot) hiçbir sayıya girmez.
"""
import math

import numpy as np
import pandas as pd

from futbol import xg, xt
from futbol.turnuvalar import position_group, team_tr

PERIOD_START = {1: 0, 2: 45, 3: 90, 4: 105}
ON_TARGET = ('Goal', 'Saved', 'Saved to Post')
DUEL_WON = ('Won', 'Success', 'Success In Play', 'Success Out')
SAVE_TYPES = ('Shot Saved', 'Shot Saved to Post', 'Penalty Saved', 'Penalty Saved to Post')
CONCEDED_TYPES = ('Goal Conceded', 'Penalty Conceded')
RED_CARDS = ('Red Card', 'Second Yellow')


def _name(value):
    return value.get('name') if isinstance(value, dict) else value


def display_names(lineups):
    """player_id -> bilinen ad (Lionel Messi), yoksa resmî ad."""
    return {
        p['player_id']: p.get('player_nickname') or p['player_name']
        for team in lineups for p in team['lineup']
    }


# --- Şut özellikleri -------------------------------------------------------

def shot_geometry(x, y):
    """Kale merkezine uzaklık ve iki direğin gördüğü açı (derece)."""
    dx, dy = 120 - x, 40 - y
    distance = math.hypot(dx, dy)
    angle = math.degrees(math.atan2(8 * dx, dx ** 2 + dy ** 2 - 16))
    return distance, angle


def _in_shot_triangle(point, x, y):
    """Nokta, top ile iki direk arasındaki üçgenin içinde mi?"""
    corners = [(x, y), (120, 36), (120, 44)]
    signs = []
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        signs.append((x2 - x1) * (point[1] - y1) - (y2 - y1) * (point[0] - x1))
    return all(s >= 0 for s in signs) or all(s <= 0 for s in signs)


def shot_features(event):
    """Tek bir şut olayından xG modelinin girdileri."""
    shot = event['shot']
    x, y = event['location'][:2]
    distance, angle = shot_geometry(x, y)
    opponents = [p for p in shot.get('freeze_frame', []) if not p['teammate']]
    keepers = [p['location'] for p in opponents if _name(p['position']) == 'Goalkeeper']
    defenders = [p['location'] for p in opponents if _name(p['position']) != 'Goalkeeper']
    keeper = keepers[0] if keepers else (118, 40)
    return {
        'distance': distance,
        'log_distance': math.log(distance + 1),
        'angle': angle,
        'header': int(_name(shot['body_part']) == 'Head'),
        'under_pressure': int(event.get('under_pressure', False)),
        'first_time': int(shot.get('first_time', False)),
        'volley': int(_name(shot.get('technique')) in ('Volley', 'Half Volley')),
        'one_on_one': int(shot.get('one_on_one', False)),
        'free_kick': int(_name(shot['type']) == 'Free Kick'),
        'counter': int(_name(event['play_pattern']) == 'From Counter'),
        'defenders_in_line': sum(_in_shot_triangle(p, x, y) for p in defenders),
        'defenders_near': sum(math.dist(p, (x, y)) < 3 for p in defenders),
        'keeper_to_goal': math.hypot(120 - keeper[0], 40 - keeper[1]),
        'keeper_to_shot': math.dist(keeper, (x, y)),
        'keeper_in_line': int(_in_shot_triangle(keeper, x, y)),
    }


# --- Olay tablosu ----------------------------------------------------------

def events_to_frame(events, names=None):
    """Ham olayları, uygulamanın kullandığı düz tabloya çevirir."""
    names = names or {}
    rows = []
    for e in events:
        kind = _name(e['type'])
        detail = e.get(kind.lower().replace(' ', '_').rstrip('*'), {})
        if kind == 'Goal Keeper':
            detail = e.get('goalkeeper', {})
        start = e.get('location') or [np.nan, np.nan]
        end = detail.get('end_location') or [np.nan, np.nan]
        player = e.get('player', {})
        recipient = detail.get('recipient') or {}
        replacement = detail.get('replacement') or {}
        rows.append({
            'id': e['id'], 'index': e['index'], 'period': e['period'],
            'minute': e['minute'], 'second': e['second'],
            'type': kind, 'team': team_tr(_name(e['team'])),
            'player_id': player.get('id'),
            'player': names.get(player.get('id'), player.get('name')),
            'position': _name(e.get('position')),
            'x': start[0], 'y': start[1], 'end_x': end[0], 'end_y': end[1],
            'outcome': _name(detail.get('outcome')),
            'subtype': _name(detail.get('type')),
            'body_part': _name(detail.get('body_part')),
            'recipient_id': recipient.get('id'),
            'recipient': names.get(recipient.get('id'), recipient.get('name')),
            'replacement_id': replacement.get('id'),
            'replacement': names.get(replacement.get('id'), replacement.get('name')),
            'card': _name(detail.get('card')),
            'length': detail.get('length', np.nan),
            'shot_assist': bool(detail.get('shot_assist', False)),
            'goal_assist': bool(detail.get('goal_assist', False)),
            'assisted_shot_id': detail.get('assisted_shot_id'),
            'aerial_won': bool(detail.get('aerial_won', False)),
            'recovery_failure': bool(detail.get('recovery_failure', False)),
            'related': e.get('related_events') or [],
            'features': shot_features(e) if kind == 'Shot' else None,
        })
    df = pd.DataFrame(rows)
    df['player_id'] = df['player_id'].astype('Int64')
    df['length_moved'] = np.hypot(df['end_x'] - df['x'], df['end_y'] - df['y'])
    return df


def prepare_match(events, names=None):
    """Maçın olay tablosu, xG ve xT değerleriyle birlikte."""
    df = events_to_frame(events, names)
    add_shot_values(df)
    df['xt'] = xt.move_values(df)
    return df


def add_shot_values(df):
    """xG ve isabetli şutlar için kaleciye düşen gol beklentisini ekler."""
    df['xg'] = 0.0
    df['xg_on_target'] = 0.0
    shots = df['type'] == 'Shot'
    if shots.any():
        features = pd.DataFrame(df.loc[shots, 'features'].tolist(), index=df.index[shots])
        penalty = df.loc[shots, 'subtype'] == 'Penalty'
        df.loc[shots, 'xg'] = xg.predict(features, penalty)
        on_target = shots & df['outcome'].isin(ON_TARGET)
        df.loc[on_target, 'xg_on_target'] = xg.on_target_probability(df.loc[on_target, 'xg'])


def in_play(df):
    """Seri penaltılar dışındaki olaylar."""
    return df[df['period'] < 5]


def clock(df):
    """Olayın, uzatma süreleri de sayılarak oynanan kaçıncı dakikada olduğu."""
    minute = df['minute'] + df['second'] / 60
    elapsed, offset = pd.Series(0.0, index=df.index), 0.0
    for period, start in PERIOD_START.items():
        mask = df['period'] == period
        if mask.any():
            elapsed[mask] = minute[mask] - start + offset
            offset += minute[mask].max() - start
    elapsed[df['period'] == 5] = offset
    return elapsed


# --- Oyuncu sayıları -------------------------------------------------------

def minutes_played(events, df):
    """player_id -> sahada kaldığı dakika (uzatmalar ve kırmızı kartlar dahil)."""
    time = clock(df)
    end = time.max()
    spells = {}
    for e in events:
        if _name(e['type']) == 'Starting XI':
            for p in e['tactics']['lineup']:
                spells[p['player']['id']] = [0.0, end]
    for i, row in in_play(df).iterrows():
        if row['type'] == 'Substitution':
            spells.setdefault(row['player_id'], [0.0, end])[1] = time[i]
            spells[row['replacement_id']] = [time[i], end]
        elif row['card'] in RED_CARDS and row['player_id'] in spells:
            spells[row['player_id']][1] = time[i]
    return {int(p): off - on for p, (on, off) in spells.items()}


def _in_box(x, y):
    return (x >= 102) & y.between(18, 62)


def event_flags(df):
    """Her olay için, toplandığında oyuncu ve takım sayılarını veren sütunlar."""
    kind, outcome, subtype = df['type'], df['outcome'], df['subtype']
    is_pass, is_shot = kind == 'Pass', kind == 'Shot'
    complete = is_pass & outcome.isna()
    start_left = np.hypot(120 - df['x'], 40 - df['y'])
    end_left = np.hypot(120 - df['end_x'], 40 - df['end_y'])
    # İlerletici: topu kaleye olan uzaklığın en az dörtte biri kadar yaklaştıran hareket
    progressive = end_left <= 0.75 * start_left
    enters_box = _in_box(df['end_x'], df['end_y']) & ~_in_box(df['x'], df['y'])
    tackle = (kind == 'Duel') & (subtype == 'Tackle')
    goal = is_shot & (outcome == 'Goal')
    keeper = kind == 'Goal Keeper'
    save = keeper & subtype.isin(SAVE_TYPES)
    conceded = keeper & subtype.isin(CONCEDED_TYPES)

    shot_xg = df.loc[is_shot].set_index('id')['xg']
    faced = df.loc[is_shot].set_index('id')['xg_on_target']
    related_shot = df['related'].where(save | conceded).map(
        lambda ids: next((i for i in ids if i in faced.index), None) if isinstance(ids, list) else None)

    flags = {
        'gol': goal,
        'penalti_golu': goal & (subtype == 'Penalty'),
        'sut': is_shot,
        'isabetli_sut': is_shot & outcome.isin(ON_TARGET),
        'xg': df['xg'],
        'penaltisiz_xg': df['xg'].where(subtype != 'Penalty', 0),
        'asist': df['goal_assist'],
        'xa': df['assisted_shot_id'].map(shot_xg).fillna(0),
        'kilit_pas': df['shot_assist'] | df['goal_assist'],
        'pas': is_pass,
        'basarili_pas': complete,
        'ilerletici_pas': complete & progressive,
        'son_bolgeye_pas': complete & (df['x'] < 80) & (df['end_x'] >= 80),
        'ceza_sahasina_pas': complete & enters_box,
        'uzun_pas': is_pass & (df['length'] > 35),
        'basarili_uzun_pas': complete & (df['length'] > 35),
        'ilerletici_tasima': (kind == 'Carry') & progressive & (df['length_moved'] >= 5),
        'xt': df['xt'],
        'ceza_sahasinda_top': _in_box(df['x'], df['y'])
        & ((kind == 'Ball Receipt*') & outcome.isna() | (kind == 'Ball Recovery')),
        'calim': kind == 'Dribble',
        'basarili_calim': (kind == 'Dribble') & (outcome == 'Complete'),
        'top_kaybi': kind.isin(['Dispossessed', 'Miscontrol']),
        'top_mudahalesi': tackle,
        'kazanilan_mudahale': tackle & outcome.isin(DUEL_WON),
        'pas_arasi': (kind == 'Interception') & outcome.isin(DUEL_WON),
        'hava_topu': df['aerial_won'] | (subtype == 'Aerial Lost'),
        'kazanilan_hava_topu': df['aerial_won'],
        'top_kazanma': (kind == 'Ball Recovery') & ~df['recovery_failure'],
        'uzaklastirma': kind == 'Clearance',
        'blok': kind == 'Block',
        'pres': kind == 'Pressure',
        'faul': kind == 'Foul Committed',
        'kazanilan_faul': kind == 'Foul Won',
        'korner': is_pass & (subtype == 'Corner'),
        'kurtaris': save,
        'yenen_gol': conceded,
        'beklenen_yenen_gol': related_shot.map(faced).fillna(0),
    }
    return pd.DataFrame({k: v.astype(float) for k, v in flags.items()}, index=df.index)


def match_rating(row):
    """Maç puanı: 6'dan başlar, katkıyla artar, top kaybıyla düşer; 1-10 arasında kalır."""
    if row['mevki_grubu'] == 'GK':
        prevented = row['beklenen_yenen_gol'] - row['yenen_gol']
        rating = 6 + 0.2 * row['kurtaris'] + 0.8 * prevented
    else:
        rating = (
            6 + 0.9 * row['gol'] + 0.7 * row['asist']
            + 0.25 * (row['kilit_pas'] - row['asist'])
            + 0.15 * (row['kazanilan_mudahale'] + row['pas_arasi'])
            - 0.1 * row['top_kaybi']
        )
    return round(min(max(rating, 1.0), 10.0), 2)


# --- Takım sayıları --------------------------------------------------------

def ppda(df, team):
    """Rakibin kendi %60'lık alanındaki pası / o alanda yapılan savunma hareketi."""
    # x her takımın kendi hücum yönüne göredir: rakibin 72'si bizim 48'imizdir.
    opponent_passes = ((df['team'] != team) & (df['type'] == 'Pass') & (df['x'] <= 72)).sum()
    tackle = (df['type'] == 'Duel') & (df['subtype'] == 'Tackle')
    actions = ((df['team'] == team) & (df['x'] >= 48)
               & (tackle | df['type'].isin(['Interception', 'Foul Committed']))).sum()
    return int(opponent_passes), int(actions)


# --- Maç başına tablolar ---------------------------------------------------

def player_match_table(events, df):
    """Maçta oynayan her oyuncu için bir satır."""
    minutes = minutes_played(events, df)
    played = in_play(df)
    played = played[played['player_id'].notna()]
    counts = event_flags(played).groupby(played['player_id']).sum()
    info = played.groupby('player_id').agg(
        oyuncu=('player', 'first'), takim=('team', 'first'),
        mevki=('position', lambda s: s.mode().iat[0] if s.notna().any() else None))
    table = info.join(counts)
    table.insert(3, 'dakika', [minutes.get(int(p), 0.0) for p in table.index])
    table.insert(3, 'mevki_grubu', table['mevki'].map(position_group))
    table['puan'] = table.apply(match_rating, axis=1)
    return table.reset_index().rename(columns={'player_id': 'oyuncu_id'})


def team_match_table(df):
    """Maçtaki iki takım için birer satır."""
    played = in_play(df)
    teams = list(dict.fromkeys(played['team']))
    counts = event_flags(played).groupby(played['team']).sum()
    own_goals = played[played['type'] == 'Own Goal For'].groupby('team').size()
    rows = []
    for team, opponent in (teams, teams[::-1]):
        row = counts.loc[team].to_dict()
        row['takim'], row['rakip'] = team, opponent
        row['gol'] += own_goals.get(team, 0)
        row['kendi_kalesine_lehte'] = int(own_goals.get(team, 0))
        row['yenen_gol'] = counts.loc[opponent, 'gol'] + own_goals.get(opponent, 0)
        row['rakip_xg'] = counts.loc[opponent, 'xg']
        row['pas_payi'] = 100 * row['pas'] / counts['pas'].sum()
        row['ppda_pas'], row['ppda_hareket'] = ppda(played, team)
        rows.append(row)
    return pd.DataFrame(rows)


def per_90(table, columns):
    """Sayıları 90 dakikaya oranlar."""
    minutes = table['dakika'].where(table['dakika'] > 0)
    return table[columns].div(minutes, axis=0).mul(90)
