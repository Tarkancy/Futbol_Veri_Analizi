"""Hazır tabloları okur; turnuva toplamı, 90 dakika başına değer ve yüzdelikleri hesaplar."""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from data_loader import get_lineups, get_match_events
from feature_engineering import clock, display_names, per_90, player_match_table, prepare_match, team_match_table
from futbol.turnuvalar import CHRONOLOGICAL

DATA_DIR = Path(__file__).resolve().parent.parent / 'veri'

MIN_MINUTES = 180  # sıralama, yüzdelik ve benzerlik için en az süre (iki maç)

# Sütun: (etiket, ondalık basamak)
METRICS = {
    'gol': ('Gol', 2), 'xg': ('xG', 2), 'penaltisiz_xg': ('Penaltısız xG', 2),
    'psxg': ('Şut sonrası xG', 2),
    'sut': ('Şut', 1), 'isabetli_sut': ('İsabetli şut', 1),
    'asist': ('Asist', 2), 'xa': ('Beklenen asist (xA)', 2), 'kilit_pas': ('Kilit pas', 1),
    'xt': ('Beklenen tehdit (xT)', 2),
    'basarili_pas': ('İsabetli pas', 1), 'ilerletici_pas': ('İlerletici pas', 1),
    'son_bolgeye_pas': ('Son bölgeye pas', 1), 'ceza_sahasina_pas': ('Ceza sahasına pas', 1),
    'basarili_uzun_pas': ('İsabetli uzun pas', 1),
    'ilerletici_tasima': ('İlerletici top sürme', 1),
    'ceza_sahasinda_top': ('Ceza sahasında topla buluşma', 1),
    'basarili_calim': ('Başarılı çalım', 1),
    'kazanilan_mudahale': ('Kazanılan müdahale', 1), 'pas_arasi': ('Pas arası', 1),
    'kazanilan_hava_topu': ('Kazanılan hava topu', 1),
    'top_kazanma': ('Top kazanma', 1), 'uzaklastirma': ('Uzaklaştırma', 1), 'blok': ('Blok', 1),
    'pres': ('Pres', 1), 'top_kaybi': ('Top kaybı', 1),
    'kazanilan_faul': ('Kazanılan faul', 1), 'faul': ('Yapılan faul', 1),
    'kurtaris': ('Kurtarış', 1), 'yenen_gol': ('Yenen gol', 2),
    'onlenen_gol': ('Önlenen gol', 2),
}
PERCENTAGES = {
    'pas_yuzdesi': ('Pas isabeti %', 'basarili_pas', 'pas'),
    'mudahale_yuzdesi': ('Müdahale başarısı %', 'kazanilan_mudahale', 'top_mudahalesi'),
    'hava_yuzdesi': ('Hava topu başarısı %', 'kazanilan_hava_topu', 'hava_topu'),
    'calim_yuzdesi': ('Çalım başarısı %', 'basarili_calim', 'calim'),
}
LOWER_IS_BETTER = {'top_kaybi', 'yenen_gol', 'faul'}

# Mevkiye göre profil başlıkları
PROFILES = {
    'GK': ['onlenen_gol', 'kurtaris', 'yenen_gol', 'pas_yuzdesi', 'basarili_uzun_pas'],
    'CB': ['ilerletici_pas', 'pas_yuzdesi', 'ilerletici_tasima', 'kazanilan_mudahale', 'pas_arasi',
           'hava_yuzdesi', 'uzaklastirma', 'top_kazanma'],
    'FB': ['xa', 'ceza_sahasina_pas', 'ilerletici_pas', 'ilerletici_tasima', 'basarili_calim',
           'kazanilan_mudahale', 'pas_arasi', 'pres'],
    'MID': ['xa', 'kilit_pas', 'ilerletici_pas', 'son_bolgeye_pas', 'xt', 'pas_yuzdesi',
            'kazanilan_mudahale', 'top_kazanma', 'pres'],
    'WG': ['penaltisiz_xg', 'sut', 'xa', 'kilit_pas', 'xt', 'basarili_calim', 'ilerletici_tasima',
           'ceza_sahasinda_top', 'pres'],
    'ST': ['gol', 'penaltisiz_xg', 'sut', 'xa', 'ceza_sahasinda_top', 'basarili_calim',
           'kazanilan_hava_topu', 'pres'],
}


def label(column):
    if column in PERCENTAGES:
        return PERCENTAGES[column][0]
    return METRICS[column][0]


@st.cache_data
def read(name):
    return pd.read_parquet(DATA_DIR / f'{name}.parquet')


def matches(tournament):
    table = read('maclar')
    return table[table['turnuva'] == tournament].reset_index(drop=True)


def player_matches(tournament):
    table = read('oyuncu_mac')
    return table[table['turnuva'] == tournament]


def shots(tournament):
    table = read('sutlar')
    return table[table['turnuva'] == tournament]


def team_matches(tournament):
    table = read('takim_mac')
    return table[table['turnuva'] == tournament]


def add_rates(table):
    """Yüzdeleri ve önlenen golü ekler."""
    table = table.copy()
    for column, (_, won, total) in PERCENTAGES.items():
        table[column] = 100 * table[won] / table[total].where(table[total] > 0)
    table['onlenen_gol'] = table['beklenen_yenen_gol'] - table['yenen_gol']
    return table


def summarize_players(rows):
    """Oyuncu-maç satırlarından turnuva toplamı. Puan, dakikayla ağırlıklı maç ortalamasıdır."""
    rows = rows.assign(_agirlik=rows['puan'] * rows['dakika'])
    counts = [c for c in rows.columns if c not in (
        'turnuva', 'match_id', 'oyuncu_id', 'oyuncu', 'takim', 'mevki', 'mevki_grubu', 'puan')]
    total = rows.groupby('oyuncu_id')[counts].sum()
    # Mevki: en uzun süre oynadığı yer
    main = rows.sort_values('dakika', ascending=False).groupby('oyuncu_id')
    group = (rows.groupby(['oyuncu_id', 'mevki_grubu'])['dakika'].sum().reset_index()
             .sort_values('dakika').groupby('oyuncu_id')['mevki_grubu'].last())
    total.insert(0, 'oyuncu', main['oyuncu'].first())
    total.insert(1, 'takim', main['takim'].first())
    total.insert(2, 'mevki_grubu', group)
    total.insert(3, 'mac', main.size())
    total['puan'] = (total.pop('_agirlik') / total['dakika']).round(2)
    return add_rates(total)


@st.cache_data
def players(tournament):
    """Turnuva toplamları; satır anahtarı oyuncu_id."""
    return summarize_players(player_matches(tournament)).sort_values('oyuncu')


@st.cache_data
def players_per_90(tournament):
    """Yüzdeler aynen, diğer sayılar 90 dakika başına."""
    table = players(tournament).copy()
    table[list(METRICS)] = per_90(table, list(METRICS))
    return table


def percentile_ranks(per90, min_minutes=MIN_MINUTES):
    """Aynı mevkide yeterince oynamış oyuncular içindeki yüzdelik (100 = en iyi)."""
    eligible = per90[per90['dakika'] >= min_minutes]
    columns = list(METRICS) + list(PERCENTAGES)
    ranks = eligible.groupby('mevki_grubu')[columns].rank(pct=True, method='average')
    sizes = eligible.groupby('mevki_grubu')['oyuncu'].transform('size')
    # En düşük 0, en yüksek 100 olacak şekilde
    ranks = ranks.mul(sizes, axis=0).sub(1).div((sizes - 1).clip(lower=1), axis=0) * 100
    for column in LOWER_IS_BETTER:
        ranks[column] = 100 - ranks[column]
    return ranks.clip(0, 100)


@st.cache_data
def percentiles(tournament):
    return percentile_ranks(players_per_90(tournament))


def similar_players(per90, player_id, min_minutes=MIN_MINUTES):
    """Aynı mevkide, 90 dakikalık profili en benzer oyuncular.

    Her ölçü mevki ortalamasına göre standartlaştırılır, sonra kosinüs benzerliği alınır:
    100 aynı yönde, 0 ilgisiz bir profil demektir.
    """
    group = per90.at[player_id, 'mevki_grubu']
    pool = per90[(per90['mevki_grubu'] == group) & (per90['dakika'] >= min_minutes)]
    values = pool[PROFILES[group]].astype(float)
    values = values.fillna(values.mean())
    z = ((values - values.mean()) / values.std().replace(0, 1)).fillna(0)
    norms = np.linalg.norm(z, axis=1)
    target = z.loc[player_id].to_numpy()
    cosine = z.to_numpy() @ target / np.maximum(norms * np.linalg.norm(target), 1e-9)
    result = pool[['oyuncu', 'takim', 'dakika', 'puan']].assign(
        benzerlik=(100 * np.clip(cosine, 0, 1)).round(0))
    return result.drop(index=player_id).sort_values('benzerlik', ascending=False)


@st.cache_data
def teams(tournament):
    """Takımların maç başına ortalamaları."""
    table = team_matches(tournament)
    numeric = table.select_dtypes('number').columns.drop('match_id')
    total = table.groupby('takim')[numeric].sum()
    result = table.groupby('takim')[numeric].mean()
    result['mac'] = table.groupby('takim').size()
    result['ppda'] = total['ppda_pas'] / total['ppda_hareket'].clip(lower=1)
    result['pas_yuzdesi'] = 100 * total['basarili_pas'] / total['pas']
    result['sut_kalitesi'] = total['xg'] / total['sut'].clip(lower=1)
    return result


@st.cache_data
def tournament_averages():
    """Her turnuvada bir takımın maç başına ortalaması; oranlar toplamlardan hesaplanır."""
    table = read('takim_mac')
    groups = table.groupby('turnuva')
    result = groups[table.select_dtypes('number').columns.drop('match_id').tolist()].mean()
    result['ppda'] = result['ppda_pas'] / result['ppda_hareket']
    result['pas_yuzdesi'] = 100 * result['basarili_pas'] / result['pas']
    result['sut_kalitesi'] = result['xg'] / result['sut']
    return result


@st.cache_data
def careers():
    """En az iki turnuvada yeterince oynayanların turnuva satırları, tarih sırasıyla."""
    rows = pd.concat([players_per_90(key).assign(turnuva=key) for key in CHRONOLOGICAL])
    rows = rows[rows['dakika'] >= MIN_MINUTES]
    return rows[rows.groupby(level=0)['turnuva'].transform('size') > 1]


@st.cache_data
def group_stage_points(tournament):
    """Grup aşamasında alınan puan ve şutların xG'sine göre beklenen puan."""
    group = matches(tournament).query("asama == 'Grup aşaması'")['match_id']
    table = team_matches(tournament)
    return table[table['match_id'].isin(group)].groupby('takim')[['alinan_puan', 'beklenen_puan']].sum()


@st.cache_data(show_spinner='Maç yükleniyor', max_entries=12)
def match(match_id, tournament):
    """Tek maçın olayları, oyuncu ve takım tabloları, ham şutları ve ilk on birleri."""
    events = get_match_events(match_id)
    lineups = get_lineups(match_id)
    names = display_names(lineups)
    df = prepare_match(events, names, tournament)
    df['time'] = clock(df)
    numbers = {p['player_id']: p['jersey_number'] for t in lineups for p in t['lineup']}
    starters = [
        {'takim': df['team'].iloc[i], 'dizilis': str(e['tactics']['formation']),
         'oyuncular': [{'id': p['player']['id'], 'ad': names.get(p['player']['id'], p['player']['name']),
                        'no': p['jersey_number'], 'mevki': p['position']['name']}
                       for p in e['tactics']['lineup']]}
        for i, e in enumerate(events) if e['type']['name'] == 'Starting XI'
    ]
    frames = {
        e['id']: [{'x': p['location'][0], 'y': p['location'][1], 'takim_arkadasi': p['teammate'],
                   'kaleci': p['position']['name'] == 'Goalkeeper',
                   'ad': names.get(p['player']['id'], p['player']['name'])}
                  for p in e['shot'].get('freeze_frame', [])]
        for e in events if e['type']['name'] == 'Shot'
    }
    return {
        'olaylar': df.drop(columns=['features', 'related']),
        'oyuncular': add_rates(player_match_table(events, df)),
        'takimlar': team_match_table(df).set_index('takim'),
        'ilk_on_bir': starters, 'sut_anlari': frames, 'numaralar': numbers,
    }
