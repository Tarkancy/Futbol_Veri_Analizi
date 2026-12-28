import streamlit as st

from futbol import grafik, tablolar
from futbol.bicim import number, ranked_list
from futbol.rapor import player_report
from futbol.tablolar import MIN_MINUTES, PERCENTAGES, PROFILES, label
from futbol.turnuvalar import COMPETITIONS, POSITION_NAMES

key = st.session_state['turnuva']
totals, per90, ranks = tablolar.players(key), tablolar.players_per_90(key), tablolar.percentiles(key)
names = {i: f'{r.oyuncu} ({r.takim})' for i, r in zip(totals.index, totals.itertuples())}
eligible = [i for i in names if i in ranks.index]
# İlk açılışta gösterilecek oyuncu: turnuvaya toplamda en çok katkı veren saha oyuncusu
outfield = totals.loc[eligible].query("mevki_grubu != 'GK'")
favourite = ((outfield['puan'] - 6) * outfield['dakika']).idxmax()

st.title('Oyuncular')
list_tab, profile_tab, compare_tab, similar_tab, watch_tab = st.tabs(
    ['Liste', 'Profil', 'Karşılaştır', 'Benzer oyuncu', 'İzleme listesi'])


def value_text(player_id, column):
    """90 dakikalık değer; yüzdeler olduğu gibi."""
    value = per90.at[player_id, column]
    if column in PERCENTAGES:
        return f'%{number(value)}'
    return number(value, 2)


def percentile_row(player_id, columns):
    return [float(v) for v in ranks.loc[player_id, columns].fillna(0)]


with list_tab:
    f1, f2, f3, f4 = st.columns([1.4, 1, 1, 1])
    query = f1.text_input('Oyuncu ara')
    group = f2.selectbox('Mevki', ['Tümü', *POSITION_NAMES], format_func=lambda g: POSITION_NAMES.get(g, g))
    team = f3.selectbox('Takım', ['Tümü', *sorted(totals['takim'].unique())])
    minutes = f4.number_input('En az dakika', 0, 900, MIN_MINUTES, 30)
    g1, g2, g3, g4 = st.columns([1.4, 1, 1, 1])
    mode = g1.segmented_control('Değerler', ['Toplam', '90 dakika başına'], default='Toplam') or 'Toplam'
    least_rating = g2.number_input('En az puan', 1.0, 10.0, 1.0, 0.1)
    least_xg = g3.number_input('En az xG', 0.0, 10.0, 0.0, 0.1)
    least_pass = g4.number_input('En az pas isabeti %', 0, 100, 0, 5)

    source = totals if mode == 'Toplam' else per90
    keep = (source['dakika'] >= minutes) & (source['puan'] >= least_rating) & (source['xg'] >= least_xg)
    if least_pass:
        keep &= source['pas_yuzdesi'] >= least_pass
    if query:
        keep &= source['oyuncu'].str.casefold().str.contains(query.casefold(), regex=False)
    if group != 'Tümü':
        keep &= source['mevki_grubu'] == group
    if team != 'Tümü':
        keep &= source['takim'] == team
    shown = source[keep].sort_values('puan', ascending=False).assign(
        mevki_grubu=lambda t: t['mevki_grubu'].map(POSITION_NAMES))
    fixed = {'oyuncu': 'Oyuncu', 'takim': 'Takım', 'mevki_grubu': 'Mevki', 'mac': 'Maç', 'dakika': 'Dakika', 'puan': 'Puan'}
    metric_labels = {c: label(c) for c in [*tablolar.METRICS, *PERCENTAGES]}
    decimals = {'xg', 'penaltisiz_xg', 'xa', 'xt', 'onlenen_gol'}
    config = {metric_labels[c]: st.column_config.NumberColumn(
        format='%.2f' if c in decimals or (mode != 'Toplam' and c not in PERCENTAGES) else '%.0f') for c in metric_labels}
    config |= {'Dakika': st.column_config.NumberColumn(format='%.0f'), 'Puan': st.column_config.NumberColumn(format='%.2f'),
               'Oyuncu': st.column_config.TextColumn(pinned=True)}
    result = shown[[*fixed, *metric_labels]].rename(columns=fixed | metric_labels)
    st.caption(f'{len(result)} oyuncu. Sütun başlığına tıklayarak sıralayabilirsin.')
    st.dataframe(result, hide_index=True, height=560, column_config=config)
    st.download_button('Tabloyu CSV olarak indir', result.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig'),
                       f'oyuncular_{key}.csv', 'text/csv', icon=':material/download:')

with profile_tab:
    player = st.selectbox('Oyuncu', list(names), index=list(names).index(favourite), format_func=names.get, key=f'profil_{key}')
    row = totals.loc[player]
    columns = PROFILES[row['mevki_grubu']]
    st.subheader(row['oyuncu'])
    st.write(f"{row['takim']}, {POSITION_NAMES[row['mevki_grubu']].lower()}")
    cells = st.columns(5)
    cells[0].metric('Puan', number(row['puan'], 2))
    cells[1].metric('Dakika', number(row['dakika']), f"{row['mac']} maç", delta_color='off', delta_arrow='off')
    if row['mevki_grubu'] == 'GK':
        cells[2].metric('Kurtarış', number(row['kurtaris']))
        cells[3].metric('Yenen gol', number(row['yenen_gol']))
        cells[4].metric('Önlenen gol', number(row['onlenen_gol'], 2))
    else:
        cells[2].metric('Gol / xG', f"{number(row['gol'])} / {number(row['xg'], 2)}")
        cells[3].metric('Asist / xA', f"{number(row['asist'])} / {number(row['xa'], 2)}")
        cells[4].metric('xT', number(row['xt'], 2))

    history = tablolar.player_matches(key).query('oyuncu_id == @player').merge(
        tablolar.matches(key)[['match_id', 'tarih', 'ev', 'deplasman']], on='match_id').sort_values('tarih')
    history['rakip'] = history['deplasman'].where(history['ev'] == history['takim'], history['ev'])
    # Aynı rakiple iki kez oynanabilir (grup ve eleme)
    repeat = history.groupby('rakip').cumcount()
    history['etiket'] = history['rakip'] + repeat.map(lambda n: f' ({n + 1})' if n else '')

    left, right = st.columns([1.2, 1], gap='large')
    with left:
        st.markdown('**Mevkisine göre yüzdelik**')
        if player in ranks.index:
            peers = int((per90.loc[ranks.index, 'mevki_grubu'] == row['mevki_grubu']).sum())
            st.caption(f'90 dakika başına değerler, en az {MIN_MINUTES} dakika oynayan {peers} oyuncu içinde. '
                       '100 en iyi, kesikli çizgi orta sıra.')
            grafik.show(grafik.percentile_bars([label(c) for c in columns], percentile_row(player, columns),
                                               [value_text(player, c) for c in columns]))
        else:
            st.caption(f'Yüzdelik için en az {MIN_MINUTES} dakika gerekir.')
    own_shots = tablolar.shots(key).query('player_id == @player')
    with right:
        st.markdown('**Şutları**')
        if own_shots.empty:
            st.caption('Turnuvada şutu yok.')
        else:
            fig = grafik.pitch(330, half=True)
            grafik.add_shots(fig, own_shots)
            grafik.show(fig, key='oyuncu_sutlari')
    st.markdown('**Maç maç puanı**')
    grafik.show(grafik.form(history))

    if player in ranks.index:
        peers_list = tablolar.similar_players(per90, player).head(5)
        report = player_report(
            info=row, tournament=COMPETITIONS[key]['ad'], position=POSITION_NAMES[row['mevki_grubu']],
            profile=[(label(c), v, value_text(player, c)) for c, v in zip(columns, percentile_row(player, columns))],
            history=history, shots=own_shots, similar=peers_list)
        st.download_button('PDF raporu indir', report, f"rapor_{row['oyuncu'].replace(' ', '_')}.pdf",
                           'application/pdf', icon=':material/picture_as_pdf:', type='primary')

with compare_tab:
    c1, c2 = st.columns(2)
    first = c1.selectbox('Birinci oyuncu', eligible, index=eligible.index(favourite), format_func=names.get, key=f'k1_{key}')
    group = totals.at[first, 'mevki_grubu']
    others = [i for i in eligible if i != first]
    same = totals.loc[[i for i in others if totals.at[i, 'mevki_grubu'] == group], 'puan']
    second = c2.selectbox('İkinci oyuncu', others, index=others.index(same.idxmax()) if len(same) else 0,
                          format_func=names.get, key=f'k2_{key}_{first}')
    columns = PROFILES[group]
    if totals.at[second, 'mevki_grubu'] != group:
        st.caption('Oyuncular farklı mevkilerde. Her yüzdelik oyuncunun kendi mevkisine göre hesaplanır.')
    left, right = st.columns([1.2, 1], gap='large')
    with left:
        grafik.show(grafik.radar([label(c) for c in columns], [
            (totals.at[i, 'oyuncu'], percentile_row(i, columns)) for i in (first, second)]))
    with right:
        st.markdown('**90 dakika başına**')
        st.dataframe(
            {'Ölçü': ['Puan', 'Dakika', *(label(c) for c in columns)],
             **{totals.at[i, 'oyuncu']: [number(totals.at[i, 'puan'], 2), number(totals.at[i, 'dakika']),
                           *(value_text(i, c) for c in columns)] for i in (first, second)}},
            hide_index=True, height=35 * (len(columns) + 3))

with similar_tab:
    target = st.selectbox('Kime benzeyenler aransın?', eligible, index=eligible.index(favourite),
                          format_func=names.get, key=f'benzer_{key}')
    group = totals.at[target, 'mevki_grubu']
    st.caption(f'{POSITION_NAMES[group]} oyuncuları, 90 dakika başına değerlerle karşılaştırılır. '
               '100 aynı profil, 0 ilgisiz profil. Kullanılan ölçüler: ' + ', '.join(label(c) for c in PROFILES[group]) + '.')
    found = tablolar.similar_players(per90, target).head(8)
    left, right = st.columns([1, 1.2], gap='large')
    with left:
        ranked_list([(r.oyuncu, r.takim, r.benzerlik, number(r.benzerlik)) for r in found.itertuples()], top=100)
    with right:
        if len(found):
            columns = PROFILES[group]
            grafik.show(grafik.radar([label(c) for c in columns], [
                (totals.at[i, 'oyuncu'], percentile_row(i, columns)) for i in (target, found.index[0])]), key='benzer_radar')

with watch_tab:
    st.caption('Liste uygulama açık kaldığı sürece saklanır.')
    watched = st.multiselect('Oyuncular', eligible, format_func=names.get, key=f'izleme_{key}',
                             placeholder='Oyuncu ekle')
    if watched:
        metric = st.selectbox('Ölçü (90 dakika başına)', ['puan', *tablolar.METRICS],
                              format_func=lambda c: 'Puan' if c == 'puan' else label(c))
        chosen = per90.loc[watched].sort_values(metric, ascending=False)
        grafik.show(grafik.bars(chosen['oyuncu'], chosen[metric], 'Puan' if metric == 'puan' else label(metric)))
