import streamlit as st

from futbol import grafik, tablolar
from futbol.bicim import flag, html, minute_label, number, versus
from futbol.turnuvalar import POSITION_NAMES

key = st.session_state['turnuva']
matches = tablolar.matches(key).iloc[::-1]

stage_col, match_col = st.columns([1, 2.4])
stage = stage_col.selectbox('Aşama', ['Tümü', *matches['asama'].unique()])
listed = matches if stage == 'Tümü' else matches[matches['asama'] == stage]
labels = {r.match_id: f'{r.ev} {r.ev_gol}-{r.deplasman_gol} {r.deplasman} ({r.asama})' for r in listed.itertuples()}
match_id = match_col.selectbox('Maç (takım adı yazarak arayabilirsin)', list(labels), format_func=labels.get)
info = matches.set_index('match_id').loc[match_id]
home, away = info['ev'], info['deplasman']

try:
    data = tablolar.match(int(match_id))
except Exception as error:  # ağ hatası: kaynak türü statsbombpy sürümüne göre değişiyor
    st.error('Maç verisi indirilemedi. İnternet bağlantını denetleyip sayfayı yenile. '
             'Daha önce açtığın maçlar internetsiz de açılır.')
    st.caption(f'{type(error).__name__}')
    st.stop()

events, sides = data['olaylar'], data['takimlar']
played = events[events['period'] < 5]
shots = played[played['type'] == 'Shot']
h, a = sides.loc[home], sides.loc[away]

penalties = ''
if info['ev_penalti'] + info['deplasman_penalti']:
    penalties = f"Penaltılar {info['ev_penalti']}-{info['deplasman_penalti']}, "
html(f"""<div class="skor"><div class="takim">{flag(home)}<span>{home}</span></div>
<div><div class="sayi">{info['ev_gol']} – {info['deplasman_gol']}</div>
<div class="alt">{penalties}xG {number(h['xg'], 2)} – {number(a['xg'], 2)}</div></div>
<div class="takim">{flag(away)}<span>{away}</span></div></div>""")

summary, shot_tab, pass_tab, area_tab, stats_tab, lineup_tab, player_tab = st.tabs(
    ['Akış', 'Şutlar', 'Pas ağı', 'Saha', 'İstatistik', 'Kadro', 'Oyuncular'])


def team_picker(name):
    return st.segmented_control('Takım', [home, away], default=home, key=f'{name}_{match_id}') or home


with summary:
    grafik.show(grafik.xg_flow(shots, home, away, played['time'].max()))
    edge = h['xg'] - a['xg']
    leader = home if edge > 0 else away
    st.write('İki takım yakın kalitede pozisyon üretti.' if abs(edge) < 0.35 else
             f'{leader} rakibinden {number(abs(edge), 2)} xG fazla üretti.')

    st.subheader('Maç akışı')
    cards = {'Yellow Card': 'Sarı kart', 'Second Yellow': 'İkinci sarıdan kırmızı kart', 'Red Card': 'Kırmızı kart'}
    rows = []
    for e in played.sort_values('index').itertuples():
        text = None
        if e.type == 'Shot' and e.outcome == 'Goal':
            text = f'<span class="gol">Gol: {e.player}</span>' + (' (penaltı)' if e.subtype == 'Penalty' else '')
        elif e.type == 'Shot' and e.subtype == 'Penalty':
            text = f'Penaltı kaçtı: {e.player}'
        elif e.type == 'Own Goal For':
            text = '<span class="gol">Gol: rakip kendi kalesine attı</span>'
        elif e.type == 'Substitution':
            text = f'{e.replacement} girdi <small>{e.player} çıktı</small>'
        elif e.card in cards:
            text = f'{cards[e.card]}: {e.player}'
        if text:
            cells = (text, '') if e.team == home else ('', text)
            rows.append(f'<div class="ev">{cells[0]}</div><div class="dk">{minute_label(e)}</div><div>{cells[1]}</div>')
    html(f'<div class="akis">{"".join(rows)}</div>')

with shot_tab:
    st.caption('Dolu daireler gol, boş daireler diğer şutlar; büyük daire yüksek xG. '
               'Bir şuta tıklarsan o andaki oyuncu dizilişi açılır.')
    team = team_picker('sut')
    team_shots = shots[shots['team'] == team].sort_values('time')
    left, right = st.columns(2, gap='medium')
    fig = grafik.pitch(540, half=True)
    grafik.add_shots(fig, team_shots, grafik.BLUE if team == home else grafik.BROWN)
    fig.update_layout(clickmode='event+select')
    with left:
        clicked = grafik.show(fig, key=f'sutlar_{match_id}_{team}', on_select='rerun', selection_mode='points')
    if team_shots.empty:
        right.caption('Bu takım şut atmadı.')
    else:
        points = clicked['selection']['points'] if clicked else []
        ids = team_shots['id'].tolist()
        picked = points[0].get('customdata') if points else None
        picked = picked[0] if isinstance(picked, list) else picked
        # Penaltılarda oyuncu dizilişi tutulmaz; ilk açılışta en iyi akan oyun şutu gösterilir
        open_play = team_shots['xg'].where(team_shots['subtype'] != 'Penalty', 0)
        default = ids.index(picked) if picked in ids else int(open_play.to_numpy().argmax())
        names = {s.id: f"{minute_label(s)} {s.player}, {grafik.SHOT_RESULTS.get(s.outcome, s.outcome).lower()}, "
                       f"xG {number(s.xg, 2)}" for s in team_shots.itertuples()}
        with right:
            shot_id = st.selectbox('Şut anı', ids, index=default, format_func=names.get,
                                   key=f'an_{match_id}_{team}_{picked}')
            moment = data['sut_anlari'].get(shot_id)
            if moment:
                grafik.show(grafik.shot_moment(team_shots.set_index('id').loc[shot_id], moment), key='sut_ani')
            else:
                st.caption('Bu şut için oyuncu dizilişi yok (penaltılarda tutulmuyor).')

with pass_tab:
    team = team_picker('pas')
    subs = played[(played['team'] == team) & (played['type'] == 'Substitution')]
    cutoff = subs['time'].min() if len(subs) else played['time'].max()
    until = f"İlk oyuncu değişikliğine kadar ({minute_label(subs.sort_values('time').iloc[0])})" if len(subs) else 'Maç boyunca'
    st.caption(f'{until} isabetli paslar. '
               'Daire oyuncunun ortalama pas yeri, büyüklüğü pas sayısı.')
    passes = played[(played['team'] == team) & (played['type'] == 'Pass')
                    & played['outcome'].isna() & (played['time'] <= cutoff)]
    if len(passes) < 20:
        st.caption('Pas ağı çizmek için yeterli pas yok.')
    else:
        least = st.slider('En az pas (ikili başına)', 1, 15, 4)
        grafik.show(grafik.pass_network(passes, data['numaralar'], least, grafik.BLUE if team == home else grafik.BROWN))

with area_tab:
    c1, c2, c3 = st.columns([1, 1.2, 1.6])
    with c1:
        team = team_picker('saha')
    team_events = played[(played['team'] == team) & played['x'].notna()]
    names = sorted(team_events['player'].dropna().unique())
    player = c2.selectbox('Oyuncu', ['Tüm takım', *names], key=f'saha_oyuncu_{match_id}_{team}')
    if player != 'Tüm takım':
        team_events = team_events[team_events['player'] == player]
    moves = team_events[team_events['type'].isin(['Pass', 'Carry']) & team_events['outcome'].isna()]
    closer = (((120 - moves['end_x']) ** 2 + (40 - moves['end_y']) ** 2) ** .5
              <= .75 * ((120 - moves['x']) ** 2 + (40 - moves['y']) ** 2) ** .5)
    is_pass = moves['type'] == 'Pass'
    layers = {
        'Isı haritası': None,
        'İlerletici paslar': moves[is_pass & closer],
        'İlerletici top sürmeler': moves[~is_pass & closer & (moves['length_moved'] >= 5)],
        'Kilit paslar': moves[moves['shot_assist'] | moves['goal_assist']],
        'Ceza sahasına paslar': moves[is_pass & (moves['end_x'] >= 102) & moves['end_y'].between(18, 62)
                                      & ~((moves['x'] >= 102) & moves['y'].between(18, 62))],
        'En değerli 20 hareket (xT)': moves.nlargest(20, 'xt'),
    }
    layer = c3.selectbox('Göster', list(layers))
    fig = grafik.pitch(540)
    grafik.add_zones(fig)
    if layers[layer] is None:
        grafik.heatmap(fig, team_events)
    elif len(layers[layer]):
        grafik.add_moves(fig, layers[layer], grafik.BLUE if team == home else grafik.BROWN)
    grafik.show(fig, key='saha')
    if layers[layer] is not None:
        st.caption(f'{len(layers[layer])} hareket')
    zones = {
        '14. bölge': team_events['x'].between(80, 100) & team_events['y'].between(30, 50),
        'Sol yarım koridor': team_events['x'].between(80, 102) & team_events['y'].between(18, 30),
        'Sağ yarım koridor': team_events['x'].between(80, 102) & team_events['y'].between(50, 62),
    }
    for column, (name, mask) in zip(st.columns(3), zones.items()):
        column.metric(f'{name}de hareket' if name == '14. bölge' else f'{name}da hareket', int(mask.sum()),
                      f'toplamın %{number(100 * mask.mean() if len(mask) else 0, 1)}’i', delta_color='off', delta_arrow='off')

with stats_tab:
    left, right = st.columns(2, gap='large')
    with left:
        st.subheader('Hücum')
        versus('xG', h['xg'], a['xg'], 2)
        versus('Penaltısız xG', h['penaltisiz_xg'], a['penaltisiz_xg'], 2)
        versus('Şut', h['sut'], a['sut'])
        versus('İsabetli şut', h['isabetli_sut'], a['isabetli_sut'])
        versus('Ceza sahasına pas', h['ceza_sahasina_pas'], a['ceza_sahasina_pas'])
        versus('Beklenen tehdit (xT)', h['xt'], a['xt'], 2)
        versus('Korner', h['korner'], a['korner'])
        versus('Başarılı çalım', h['basarili_calim'], a['basarili_calim'])
    with right:
        st.subheader('Oyun ve savunma')
        versus('Pasların payı (%)', h['pas_payi'], a['pas_payi'])
        versus('İsabetli pas', h['basarili_pas'], a['basarili_pas'])
        versus('PPDA (düşük = daha yoğun pres)', h['ppda_pas'] / max(h['ppda_hareket'], 1),
               a['ppda_pas'] / max(a['ppda_hareket'], 1), 1)
        versus('Kazanılan müdahale', h['kazanilan_mudahale'], a['kazanilan_mudahale'])
        versus('Pas arası', h['pas_arasi'], a['pas_arasi'])
        versus('Top kazanma', h['top_kazanma'], a['top_kazanma'])
        versus('Kurtarış', h['kurtaris'], a['kurtaris'])
        versus('Faul', h['faul'], a['faul'])

with lineup_tab:
    ordered = sorted(data['ilk_on_bir'], key=lambda t: t['takim'] != home)
    grafik.show(grafik.lineups(ordered))

with player_tab:
    table = data['oyuncular'].copy()
    table['mevki'] = table['mevki_grubu'].map(POSITION_NAMES)
    columns = {
        'oyuncu': 'Oyuncu', 'takim': 'Takım', 'mevki': 'Mevki', 'dakika': 'Dakika', 'puan': 'Puan', 'gol': 'Gol',
        'asist': 'Asist', 'xg': 'xG', 'xa': 'xA', 'xt': 'xT', 'sut': 'Şut', 'kilit_pas': 'Kilit pas',
        'ilerletici_pas': 'İlerletici pas', 'pas_yuzdesi': 'Pas isabeti %', 'kazanilan_mudahale': 'Müdahale',
        'pas_arasi': 'Pas arası', 'pres': 'Pres', 'kurtaris': 'Kurtarış',
    }
    formats = {c: st.column_config.NumberColumn(format='%.2f') for c in ('xG', 'xA', 'xT')}
    formats |= {c: st.column_config.NumberColumn(format='%.0f') for c in
                ('Dakika', 'Gol', 'Asist', 'Şut', 'Kilit pas', 'İlerletici pas', 'Pas isabeti %', 'Müdahale',
                 'Pas arası', 'Pres', 'Kurtarış')}
    formats['Puan'] = st.column_config.NumberColumn(format='%.1f')
    st.dataframe(table.sort_values('puan', ascending=False)[list(columns)].rename(columns=columns),
                 hide_index=True, height=560, column_config=formats)
