import streamlit as st

from futbol import grafik, tablolar
from futbol.bicim import number, ranked_list, versus
from futbol.gezinme import clicked_row, go, take

key = st.session_state['turnuva']
teams = tablolar.teams(key)
names = list(teams.index)

# Sütun: (etiket, basamak, düşük olan mı iyi)
MEASURES = {
    'gol': ('Gol', 2, False), 'xg': ('xG', 2, False), 'sut': ('Şut', 1, False),
    'sut_kalitesi': ('Şut başına xG', 2, False), 'xt': ('Beklenen tehdit (xT)', 2, False),
    'ceza_sahasina_pas': ('Ceza sahasına pas', 1, False), 'ilerletici_pas': ('İlerletici pas', 1, False),
    'pas_payi': ('Pasların payı (%)', 0, False), 'pas_yuzdesi': ('Pas isabeti (%)', 0, False),
    'yenen_gol': ('Yenen gol', 2, True), 'rakip_xg': ('Rakibe verilen xG', 2, True),
    'ppda': ('PPDA', 1, True), 'pres': ('Pres', 0, False), 'top_kazanma': ('Top kazanma', 0, False),
}
RADAR = ['xg', 'sut_kalitesi', 'xt', 'ilerletici_pas', 'pas_payi', 'ppda', 'top_kazanma', 'rakip_xg']

ranks = teams[list(MEASURES)].rank(method='average')
ranks = 100 * (ranks - 1) / max(len(teams) - 1, 1)
for column, (_, _, lower) in MEASURES.items():
    if lower:
        ranks[column] = 100 - ranks[column]

st.title('Takımlar')
c1, c2 = st.columns(2)
ordered = teams.sort_values(['mac', 'xg'], ascending=False).index.tolist()
target = take('takim')
if target in names:
    st.session_state[f't1_{key}'] = target
first = c1.selectbox('Birinci takım', names, index=names.index(ordered[0]), key=f't1_{key}')
rest = [n for n in names if n != first]
second = c2.selectbox('İkinci takım', rest, index=rest.index(next(n for n in ordered if n != first)), key=f't2_{key}_{first}')

best = ranks.loc[first, RADAR].nlargest(2).index
weak = ranks.loc[first, RADAR].idxmin()
st.write(f"{first} için {len(teams)} takım arasındaki en güçlü iki ölçü: {MEASURES[best[0]][0]} ve {MEASURES[best[1]][0]}. "
         f"En zayıf ölçü: {MEASURES[weak][0]}.")

left, right = st.columns([1.2, 1], gap='large')
with left:
    st.caption('Yüzdelik: 100 turnuvanın en iyisi. PPDA ve rakibe verilen xG’de düşük değer iyi sayılır.')
    grafik.show(grafik.radar([MEASURES[c][0] for c in RADAR],
                             [(t, ranks.loc[t, RADAR].tolist()) for t in (first, second)]))
with right:
    st.markdown(f'**Maç başına:** {first} ({teams.at[first, "mac"]} maç) ve {second} ({teams.at[second, "mac"]} maç)')
    for column, (title, digits, lower) in MEASURES.items():
        versus(title, teams.at[first, column], teams.at[second, column], digits, lower_is_better=lower)
    st.caption('Yenen gol, rakibe verilen xG ve PPDA’da az olan iyidir: orada da uzun çubuk iyi tarafı gösterir.')

played = tablolar.matches(key)
played = played[(played['ev'] == first) | (played['deplasman'] == first)]
st.subheader(f'{first} maçları')
st.caption('Maç sayfası için bir satıra tıkla. Beklenen puan, atılan şutların xG’sinden hesaplanır.')
own = tablolar.team_matches(key).query('takim == @first').set_index('match_id').loc[played['match_id']]
clicked = clicked_row(st.dataframe(
    {'Aşama': played['asama'].tolist(), 'Rakip': own['rakip'].tolist(),
     'Skor': [f'{int(g)}-{int(y)}' for g, y in zip(own['gol'], own['yenen_gol'])],
     'xG': own['xg'].tolist(), 'Rakip xG': own['rakip_xg'].tolist(), 'Beklenen puan': own['beklenen_puan'].tolist()},
    hide_index=True, key=f'takim_maclari_{key}_{first}', on_select='rerun', selection_mode='single-cell',
    column_config={c: st.column_config.NumberColumn(format='%.2f') for c in ('xG', 'Rakip xG', 'Beklenen puan')}))
if clicked is not None:
    go('mac', mac=int(played['match_id'].iloc[clicked]))

st.subheader('Grup aşamasında puan ve beklenen puan')
st.caption('Alınan puan eksi, atılan ve yenen şutların xG’sinden beklenen puan. Üç maçta şansın payı büyüktür.')
points = tablolar.group_stage_points(key)
points['fark'] = points['alinan_puan'] - points['beklenen_puan']
detail = lambda r: f'{number(r.alinan_puan)} puan, beklenen {number(r.beklenen_puan, 1)}'
over, under = st.columns(2, gap='large')
with over:
    st.markdown('**Şutlarına göre fazla puan alanlar**')
    ranked_list([(r.Index, detail(r), r.fark, '+' + number(r.fark, 1)) for r in points.nlargest(5, 'fark').itertuples()])
with under:
    st.markdown('**Şutlarına göre az puan alanlar**')
    ranked_list([(r.Index, detail(r), -r.fark, '−' + number(-r.fark, 1)) for r in points.nsmallest(5, 'fark').itertuples()])

st.subheader('Pres yoğunluğu ve top')
st.caption('PPDA, rakibin savunma hareketi başına yaptığı pastır: soldaki takımlar daha yoğun pres yaptı.')
grafik.show(grafik.scatter(teams.reset_index().set_index('takim', drop=False), 'ppda', 'pas_payi', 'PPDA', 'Pasların payı (%)', 'takim',
                           highlight=[first, second], digits=1, name_extremes=10))

table = teams[['mac', *MEASURES]].rename(columns={'mac': 'Maç', **{c: m[0] for c, m in MEASURES.items()}})
table.index.name = 'Takım'
st.dataframe(table, column_config={m[0]: st.column_config.NumberColumn(format=f'%.{m[1]}f') for m in MEASURES.values()})
