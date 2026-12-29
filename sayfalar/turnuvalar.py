import pandas as pd
import streamlit as st

from futbol import grafik, tablolar
from futbol.bicim import number
from futbol.gezinme import go
from futbol.tablolar import MIN_MINUTES, METRICS, PERCENTAGES, PROFILES, label
from futbol.turnuvalar import CHRONOLOGICAL, COMPETITIONS, POSITION_NAMES

# Takım başına maç ortalaması: (başlık, basamak)
TEAM_MEASURES = {
    'gol': ('Gol', 2), 'xg': ('xG', 2), 'sut': ('Şut', 1), 'sut_kalitesi': ('Şut başına xG', 2),
    'rakip_xg': ('Rakibe verilen xG', 2), 'xt': ('Beklenen tehdit (xT)', 2),
    'pas_yuzdesi': ('Pas isabeti (%)', 0), 'pas_payi': ('Pasların payı (%)', 0), 'ppda': ('PPDA', 1),
}
TOURNAMENT_MEASURES = [c for c in TEAM_MEASURES if c not in ('rakip_xg', 'pas_payi', 'sut_kalitesi')]

short = {key: COMPETITIONS[key]['kisa'] for key in CHRONOLOGICAL}
averages = tablolar.tournament_averages().loc[CHRONOLOGICAL]

st.title('Turnuvalar')
overall_tab, team_tab, player_tab = st.tabs(['Genel', 'Takım', 'Oyuncu'])

with overall_tab:
    st.caption('Maç başına, bir takımın ortalaması. Turnuvalar tarih sırasında.')
    grafik.small_bars(
        [(TEAM_MEASURES[c][0], averages[c].tolist(), TEAM_MEASURES[c][1], None) for c in TOURNAMENT_MEASURES],
        list(short.values()), 'turnuva')
    rows = []
    for key in CHRONOLOGICAL:
        shots, matches = tablolar.shots(key), tablolar.matches(key)
        goals = shots[shots['outcome'] == 'Goal']
        rows.append({
            'Turnuva': COMPETITIONS[key]['ad'], 'Maç': len(matches),
            'Gol': int(matches['ev_gol'].sum() + matches['deplasman_gol'].sum()),
            'Kafa golü %': 100 * (goals['body_part'] == 'Head').mean(),
            'Ceza sahası dışından gol %': 100 * (~((goals['x'] >= 102) & goals['y'].between(18, 62))).mean(),
            'Penaltı': int((shots['subtype'] == 'Penalty').sum()),
            'Uzatmaya giden': int((shots.groupby('match_id')['period'].max() > 2).sum()),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, column_config={
        c: st.column_config.NumberColumn(format='%.0f') for c in ('Kafa golü %', 'Ceza sahası dışından gol %')})

with team_tab:
    seen = {}
    for key in CHRONOLOGICAL:
        for name in tablolar.teams(key).index:
            seen.setdefault(name, []).append(key)
    several = sorted(name for name, keys in seen.items() if len(keys) > 1)
    team = st.selectbox('Takım', several, index=several.index('Arjantin'), key='turnuvalar_takim')
    keys = seen[team]
    table = pd.DataFrame([tablolar.teams(key).loc[team] for key in keys])
    st.caption('Maç başına değerler. Kahverengi çizgi o turnuvadaki takımların ortalaması. '
               + ', '.join(f"{short[k]}: {int(n)} maç" for k, n in zip(keys, table['mac'])) + '.')
    grafik.small_bars(
        [(title, table[c].tolist(), digits, averages.loc[keys, c].tolist()) for c, (title, digits) in TEAM_MEASURES.items()],
        [short[k] for k in keys], 'takim')

with player_tab:
    history = tablolar.careers()
    names = {i: f"{r['oyuncu'].iloc[-1]} ({r['takim'].iloc[-1]})" for i, r in history.groupby(level=0)}
    options = sorted(names, key=names.get)
    favourite = next((i for i in options if names[i].startswith('Lionel Messi')), options[0])
    player = st.selectbox('Oyuncu', options, index=options.index(favourite), format_func=names.get, key='turnuvalar_oyuncu')
    rows = history.loc[[player]].set_index('turnuva')
    group = rows['mevki_grubu'].iloc[-1]
    columns = PROFILES[group]
    st.caption(f'En az iki turnuvada {MIN_MINUTES} dakika oynayan {len(options)} oyuncu. {POSITION_NAMES[group]} ölçüleri, '
               '90 dakika başına. Kahverengi çizgi o turnuvada aynı mevkide oynayanların ortalaması.')
    peers = {key: tablolar.players_per_90(key).query('dakika >= @MIN_MINUTES and mevki_grubu == @group')[columns].mean()
             for key in rows.index}
    panels = [('Puan', rows['puan'].tolist(), 2, None)]
    for c in columns:
        digits = 0 if c in PERCENTAGES else METRICS[c][1]
        panels.append((label(c), rows[c].fillna(0).tolist(), digits, [peers[k][c] for k in rows.index]))
    grafik.small_bars(panels, [short[k] for k in rows.index], 'oyuncu')
    with st.container(horizontal=True):
        for key in rows.index:
            text = f"{short[key]} profili ({number(rows.at[key, 'dakika'])} dakika)"
            if st.button(text, key=f'profil_ac_{key}', icon=':material/person:'):
                go('oyuncular', turnuva=key, oyuncu=player)
