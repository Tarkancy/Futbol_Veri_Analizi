import pandas as pd
import streamlit as st

from futbol import grafik, tablolar
from futbol.bicim import number
from futbol.gezinme import clicked_point, clicked_row, go, player_list
from futbol.turnuvalar import COMPETITIONS

key = st.session_state['turnuva']
info = COMPETITIONS[key]
matches, teams, players = tablolar.matches(key), tablolar.teams(key), tablolar.players(key)

st.title(info['ad'])
st.write(f"{info['yer']}, {info['tarih']}. {info['ozet']}")

goals = matches['ev_gol'].sum() + matches['deplasman_gol'].sum()
cards = st.columns(4)
cards[0].metric('Maç', len(matches))
cards[1].metric('Gol', number(goals))
cards[2].metric('Maç başına gol', number(goals / len(matches), 2))
cards[3].metric('Maç başına xG', number(tablolar.shots(key)['xg'].sum() / len(matches), 2))

left, right = st.columns([1.7, 1], gap='large')
with left:
    st.subheader('Kim üretti, kim izin verdi')
    st.caption('Maç başına xG. Sağ üstteki takımlar çok pozisyon üretip az pozisyon verdi. '
               'Takım sayfası için bir noktaya tıkla.')
    clicked = clicked_point(grafik.show(
        grafik.scatter(teams.reset_index(), 'xg', 'rakip_xg', 'Üretilen xG', 'Rakibe verilen xG (yukarısı az)',
                       'takim', name_extremes=32, height=520, width=520, reverse_y=True),
        key='genel_takimlar', on_select='rerun', selection_mode='points'))
    if clicked is not None:
        go('takimlar', takim=teams.index[clicked])
with right:
    st.subheader('Öne çıkan oyuncular')
    options = {
        'Gol': ('gol', 0), 'Puan': ('puan', 2), 'xG': ('xg', 2),
        'Asist': ('asist', 0), 'xA': ('xa', 2), 'xT': ('xt', 2),
    }
    choice = st.segmented_control('Sıralama', list(options), default='Gol', label_visibility='collapsed') or 'Gol'
    column, digits = options[choice]
    pool = players[players['dakika'] >= tablolar.MIN_MINUTES] if column == 'puan' else players
    top = pool.sort_values([column, 'xg'], ascending=False).head(10)
    player_list([(r.Index, r.oyuncu, r.takim, getattr(r, column), number(getattr(r, column), digits))
                 for r in top.itertuples()], 'one_cikan')
    if column == 'puan':
        st.caption(f'En az {tablolar.MIN_MINUTES} dakika oynayanlar, dakikayla ağırlıklı maç ortalaması.')

st.subheader('Beklenenden çok ve az gol atanlar')
st.caption('Penaltısız gol eksi penaltısız xG. Tek turnuvada şansın payı büyüktür.')
finishing = players.assign(fark=players['gol'] - players['penalti_golu'] - players['penaltisiz_xg'])
over, under = st.columns(2, gap='large')
with over:
    best = finishing.nlargest(5, 'fark')
    player_list([(r.Index, r.oyuncu, r.takim, r.fark, '+' + number(r.fark, 2)) for r in best.itertuples()], 'cok')
with under:
    worst = finishing.nsmallest(5, 'fark')
    player_list([(r.Index, r.oyuncu, r.takim, -r.fark, '−' + number(-r.fark, 2)) for r in worst.itertuples()], 'az')

st.subheader('Maçlar')
st.caption('Maç sayfası için bir satıra tıkla.')
latest = matches.iloc[::-1].reset_index(drop=True)
score = latest['ev_gol'].astype(str) + '-' + latest['deplasman_gol'].astype(str)
shootout = latest['ev_penalti'] + latest['deplasman_penalti'] > 0
score = score.where(~shootout, score + ' (pen. ' + latest['ev_penalti'].astype(str) + '-' + latest['deplasman_penalti'].astype(str) + ')')
clicked = clicked_row(st.dataframe(
    {'Tarih': pd.to_datetime(latest['tarih']), 'Aşama': latest['asama'], 'Ev': latest['ev'], 'Skor': score,
     'Deplasman': latest['deplasman']},
    hide_index=True, height=320, key='genel_maclar', on_select='rerun', selection_mode='single-cell',
    column_config={'Tarih': st.column_config.DateColumn(format='DD.MM.YYYY')}))
if clicked is not None:
    go('mac', mac=int(latest.at[clicked, 'match_id']))
