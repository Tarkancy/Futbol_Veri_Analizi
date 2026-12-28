import streamlit as st

from futbol import grafik, izleme, tablolar
from futbol.bicim import number, ranked_list
from futbol.gezinme import clicked_point, clicked_row, go, take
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



def open_profile(player_id):
    st.session_state[f'profil_{key}'] = player_id
    st.session_state['oyuncu_sekmesi'] = 'Profil'


target = take('oyuncu')
if target in names:
    open_profile(target)

st.title('Oyuncular')
list_tab, profile_tab, compare_tab, similar_tab, watch_tab = st.tabs(
    ['Liste', 'Profil', 'Karşılaştır', 'Benzer oyuncu', 'İzleme listesi'], key='oyuncu_sekmesi', on_change='rerun')


def value_text(player_id, column, table=per90):
    """90 dakikalık değer; yüzdeler olduğu gibi."""
    value = table.at[player_id, column]
    if column in PERCENTAGES:
        return f'%{number(value)}'
    return number(value, 2)


def percentile_row(player_id, columns, table=ranks):
    return [float(v) for v in table.loc[player_id, columns].fillna(0)]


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
    st.caption(f'{len(result)} oyuncu. Sütun başlığına tıklayarak sıralayabilir, bir satıra tıklayarak profili açabilirsin.')

    def open_clicked():
        clicked = clicked_row(st.session_state['oyuncu_listesi'])
        if clicked is not None:
            open_profile(shown.index[clicked])

    st.dataframe(result, hide_index=True, height=560, column_config=config, key='oyuncu_listesi',
                 on_select=open_clicked, selection_mode='single-cell')
    st.download_button('Tabloyu CSV olarak indir', result.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig'),
                       f'oyuncular_{key}.csv', 'text/csv', icon=':material/download:')

with profile_tab:
    player = st.selectbox('Oyuncu', list(names), index=list(names).index(favourite), format_func=names.get, key=f'profil_{key}')
    row = totals.loc[player]
    columns = PROFILES[row['mevki_grubu']]
    st.subheader(row['oyuncu'])
    st.write(f"{row['takim']}, {POSITION_NAMES[row['mevki_grubu']].lower()}")
    saved = izleme.load().get(key, {})
    if player in saved:
        if st.button('İzleme listesinden çıkar', icon=':material/bookmark_remove:'):
            izleme.save(key, {p: note for p, note in saved.items() if p != player})
            st.rerun()
    elif st.button('İzleme listesine ekle', icon=':material/bookmark_add:'):
        izleme.save(key, saved | {player: ''})
        st.rerun()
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
    faced = tablolar.shots(key).query('keeper_id == @player')
    on_target = faced if row['mevki_grubu'] == 'GK' else own_shots[own_shots['goal_y'].notna()]
    if len(on_target):
        st.markdown('**Kalesine gelen şutlar**' if row['mevki_grubu'] == 'GK' else '**Kaleyi bulan şutları**')
        st.caption(f"Şutu atanın gözünden, büyük daire kurtarması zor şut. {len(on_target)} şut, şut sonrası xG toplamı "
                   f"{number(on_target['psxg'].sum(), 2)}, gol {int((on_target['outcome'] == 'Goal').sum())}.")
        grafik.show(grafik.goal_mouth(on_target), key='oyuncu_kale_agzi')
    st.markdown('**Maç maç puanı**')
    st.caption('Maç sayfası için bir noktaya tıkla.')
    clicked = clicked_point(grafik.show(grafik.form(history), key=f'form_{key}_{player}', on_select='rerun', selection_mode='points'))
    if clicked is not None:
        go('mac', mac=int(history['match_id'].iloc[clicked]))

    if player in ranks.index:
        peers_list = tablolar.similar_players(per90, player).head(5)
        report = player_report(
            info=row, tournament=COMPETITIONS[key]['ad'], position=POSITION_NAMES[row['mevki_grubu']],
            profile=[(label(c), v, value_text(player, c)) for c, v in zip(columns, percentile_row(player, columns))],
            history=history, shots=own_shots, similar=peers_list)
        st.download_button('PDF raporu indir', report, f"rapor_{row['oyuncu'].replace(' ', '_')}.pdf",
                           'application/pdf', icon=':material/picture_as_pdf:', type='primary')

with compare_tab:
    st.caption('Oyuncular aynı ya da farklı turnuvalardan olabilir. Her yüzdelik, oyuncunun kendi turnuvasındaki '
               'mevkidaşlarına göredir.')
    keys = list(COMPETITIONS)
    sides = []
    for i, column in enumerate(st.columns(2, gap='large')):
        with column:
            event = st.selectbox('Turnuva', keys, index=keys.index(key), format_func=lambda k: COMPETITIONS[k]['ad'],
                                 key=f'k{i}_turnuva_{key}')
            pool = tablolar.players(event).loc[tablolar.percentiles(event).index]
            options = [p for p in pool.index if not sides or (event, p) != sides[0]]
            if i and event == sides[0][0]:
                # Önerilen ikinci oyuncu: aynı mevkide en yüksek puanlı
                group = pool.at[sides[0][1], 'mevki_grubu']
                start = pool.loc[options].query('mevki_grubu == @group')['puan'].idxmax()
            elif i and sides[0][1] in options:
                start = sides[0][1]  # aynı oyuncunun iki turnuvası
            else:
                start = favourite if favourite in options else pool.loc[options, 'puan'].idxmax()
            player_names = {p: f'{r.oyuncu} ({r.takim})' for p, r in zip(pool.index, pool.itertuples())}
            sides.append((event, st.selectbox('Oyuncu', options, index=options.index(start), format_func=player_names.get,
                                              key=f'k{i}_{event}_{sides[0] if sides else key}')))
    info = [tablolar.players(event).loc[p] for event, p in sides]
    columns = PROFILES[info[0]['mevki_grubu']]
    if info[0]['mevki_grubu'] != info[1]['mevki_grubu']:
        st.caption(f"Oyuncular farklı mevkilerde. {POSITION_NAMES[info[0]['mevki_grubu']]} ölçüleri gösteriliyor.")
    same_event = sides[0][0] == sides[1][0]
    titles = [r['oyuncu'] + ('' if same_event else f", {COMPETITIONS[event]['kisa']}") for r, (event, _) in zip(info, sides)]
    # Aynı oyuncunun iki turnuvasında tablo başlığına turnuva yeter
    heads = [COMPETITIONS[event]['kisa'] for event, _ in sides] if sides[0][1] == sides[1][1] else [r['oyuncu'] for r in info]
    left, right = st.columns([1.2, 1], gap='large')
    with left:
        grafik.show(grafik.radar([label(c) for c in columns], [
            (title, percentile_row(p, columns, tablolar.percentiles(event))) for title, (event, p) in zip(titles, sides)]))
    with right:
        st.markdown('**90 dakika başına**')
        st.dataframe(
            {'Ölçü': ['Puan', 'Dakika', *(label(c) for c in columns)],
             **{head: [number(r['puan'], 2), number(r['dakika']),
                        *(value_text(p, c, tablolar.players_per_90(event)) for c in columns)]
                for head, r, (event, p) in zip(heads, info, sides)}},
            hide_index=True, height=35 * (len(columns) + 3), column_config={'Ölçü': st.column_config.TextColumn(width=190)})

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
            other = st.selectbox('Grafikte karşılaştır', list(found.index), format_func=names.get,
                                 key=f'benzer_diger_{key}_{target}')
            columns = PROFILES[group]
            grafik.show(grafik.radar([label(c) for c in columns], [
                (totals.at[i, 'oyuncu'], percentile_row(i, columns)) for i in (target, other)]), key='benzer_radar')

with watch_tab:
    st.caption('Liste ve notlar bu bilgisayarda saklanır, uygulamayı kapatınca silinmez.')
    saved = {p: note for p, note in izleme.load().get(key, {}).items() if p in names}
    # Dosya esas alınır: profil sayfasındaki düğme de aynı listeyi değiştirir
    st.session_state[f'izleme_{key}'] = list(saved)

    def store_selection():
        izleme.save(key, {p: saved.get(p, '') for p in st.session_state[f'izleme_{key}']})

    watched = st.multiselect('Oyuncular', list(names), format_func=names.get, key=f'izleme_{key}',
                             placeholder='Oyuncu ekle', on_change=store_selection)
    if watched:
        table = per90.loc[watched, ['oyuncu', 'takim', 'dakika', 'puan']].assign(note=[saved[p] for p in watched])
        edited = st.data_editor(
            table.rename(columns={'oyuncu': 'Oyuncu', 'takim': 'Takım', 'dakika': 'Dakika', 'puan': 'Puan', 'note': 'Not'}),
            hide_index=True, disabled=['Oyuncu', 'Takım', 'Dakika', 'Puan'], key=f"notlar_{key}_{'_'.join(map(str, watched))}",
            column_config={'Dakika': st.column_config.NumberColumn(format='%.0f'), 'Puan': st.column_config.NumberColumn(format='%.2f'),
                           'Not': st.column_config.TextColumn(width='large', help='Yazmak için hücreye çift tıkla')})
        notes = {p: note or '' for p, note in zip(watched, edited['Not'])}
        if notes != saved:
            izleme.save(key, notes)
        metric = st.selectbox('Ölçü (90 dakika başına)', ['puan', *tablolar.METRICS],
                              format_func=lambda c: 'Puan' if c == 'puan' else label(c))
        chosen = per90.loc[watched].sort_values(metric, ascending=False)
        grafik.show(grafik.bars(chosen['oyuncu'], chosen[metric], 'Puan' if metric == 'puan' else label(metric)))
