"""Plotly grafikleri: ortak görünüm, saha çizimi ve sayfaların kullandığı grafikler."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from futbol.bicim import minute_label, number, short_name
from futbol.turnuvalar import FORMATION_SPOTS

BLUE, BROWN = '#2F5597', '#B5622A'
INK, MUTED, GRID, SURFACE, NEUTRAL = '#242938', '#6B6152', '#E6DCCB', '#FBF8F3', '#B9AE9C'
PITCH, PITCH_LINE = '#F5EFE6', '#CDBFA8'
SCALE = [[0, '#F5EFE6'], [0.25, '#DBC19D'], [0.5, '#C2976B'], [0.75, '#9C683C'], [1, '#5E3A20']]


def show(fig, key=None, **kwargs):
    return st.plotly_chart(fig, width='stretch', theme=None, key=key,
                           config={'displayModeBar': False, 'scrollZoom': False}, **kwargs)


def base(height=360, **layout):
    fig = go.Figure()
    fig.update_layout(
        height=height, paper_bgcolor=SURFACE, plot_bgcolor=SURFACE, separators=',.',
        font=dict(family='Source Sans, "Source Sans 3", sans-serif', size=13, color=INK),
        margin=dict(l=8, r=16, t=16, b=8), hoverlabel=dict(bgcolor='#162447', font_color='#F5EFE6'),
        legend=dict(orientation='h', y=1.01, yanchor='bottom', x=0), dragmode=False)
    fig.update_xaxes(gridcolor=GRID, zeroline=False, color=MUTED, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, color=MUTED, automargin=True)
    fig.update_layout(**layout)
    return fig


# --- Saha ------------------------------------------------------------------

def _arc(cx, cy, r, start, end):
    t = np.radians(np.linspace(start, end, 40))
    return 'M ' + ' L '.join(f'{cx + r * np.cos(a):.2f},{cy + r * np.sin(a):.2f}' for a in t)


def pitch(height=520, half=False):
    """120 x 80 saha. half=True yalnız hücum edilen yarıyı gösterir."""
    fig = base(height, margin=dict(l=0, r=0, t=32 if half else 0, b=0), plot_bgcolor=PITCH)
    line = dict(color=PITCH_LINE, width=1.5)
    box = lambda x0, y0, x1, y1: dict(type='rect', x0=x0, y0=y0, x1=x1, y1=y1, line=line, layer='below')
    path = lambda d: dict(type='path', path=d, line=line, layer='below')
    fig.update_layout(shapes=[
        box(0, 0, 120, 80), box(0, 18, 18, 62), box(102, 18, 120, 62), box(0, 30, 6, 50),
        box(114, 30, 120, 50), box(-2, 36, 0, 44), box(120, 36, 122, 44),
        dict(type='line', x0=60, x1=60, y0=0, y1=80, line=line, layer='below'),
        path(_arc(60, 40, 10, 0, 360)), path(_arc(12, 40, 10, -53, 53)), path(_arc(108, 40, 10, 127, 233)),
    ])
    fig.update_xaxes(range=[58 if half else -3, 123], visible=False, constrain='domain')
    fig.update_yaxes(range=[83, -3], visible=False, scaleanchor='x', constrain='domain')
    return fig


def add_zones(fig):
    """14. bölge ile sol ve sağ yarım koridoru işaretler."""
    for x1, y0, y1, name in ((102, 18, 30, 'Sol yarım koridor'), (100, 30, 50, '14. bölge'),
                             (102, 50, 62, 'Sağ yarım koridor')):
        fig.add_shape(type='rect', x0=80, x1=x1, y0=y0, y1=y1, line=dict(color=BROWN, width=1),
                      fillcolor='rgba(181,98,42,.10)', layer='below')
        fig.add_annotation(x=81, y=y0 + 2, text=name, showarrow=False, xanchor='left',
                           font=dict(size=11, color='#7A4E2D'))


def add_shots(fig, shots, color=BLUE, name=None):
    """Goller dolu, diğer şutlar boş daire; büyüklük xG."""
    for goal, suffix in ((False, 'şut'), (True, 'gol')):
        part = shots[(shots['outcome'] == 'Goal') == goal]
        if part.empty:
            continue
        fig.add_trace(go.Scatter(
            x=part['x'], y=part['y'], mode='markers', name=f'{name} {suffix}' if name else suffix.capitalize(),
            marker=dict(size=9 + 30 * np.sqrt(part['xg']), color=color if goal else 'rgba(255,255,255,.55)',
                        line=dict(color=SURFACE if goal else color, width=1.5), opacity=1),
            customdata=part['id'] if 'id' in part else None,
            text=[f"<b>{r.player}</b>, {minute_label(r)}<br>{SHOT_RESULTS.get(r.outcome, r.outcome)}"
                  f"<br>xG {number(r.xg, 2)}" for r in part.itertuples()],
            hovertemplate='%{text}<extra></extra>'))


SHOT_RESULTS = {
    'Goal': 'Gol', 'Saved': 'Kaleci kurtardı', 'Off T': 'Auta gitti', 'Blocked': 'Engellendi',
    'Post': 'Direkten döndü', 'Wayward': 'Çok uzağa gitti', 'Saved Off Target': 'Kaleci dokundu, auta gitti',
    'Saved to Post': 'Kaleciden direğe',
}


def add_moves(fig, moves, color=BLUE):
    """Pas ve top sürmeleri tek çizgi grubu olarak ekler; nokta varış yeridir."""
    n = len(moves)
    gaps = np.full(n, np.nan)
    x = np.column_stack([moves['x'], moves['end_x'], gaps]).ravel()
    y = np.column_stack([moves['y'], moves['end_y'], gaps]).ravel()
    fig.add_trace(go.Scatter(x=x, y=y, mode='lines', line=dict(color=color, width=1.2), opacity=.45,
                             hoverinfo='skip', showlegend=False))
    fig.add_trace(go.Scatter(
        x=moves['end_x'], y=moves['end_y'], mode='markers', marker=dict(size=6, color=color),
        text=[f"<b>{r.player}</b>, {minute_label(r)}" + (f'<br>Alıcı: {r.recipient}' if r.recipient else '')
              for r in moves.itertuples()],
        hovertemplate='%{text}<extra></extra>', showlegend=False))


def heatmap(fig, points):
    counts, _, _ = np.histogram2d(points['y'], points['x'], bins=[12, 18], range=[[0, 80], [0, 120]])
    fig.add_trace(go.Heatmap(
        z=counts, x0=120 / 36, dx=120 / 18, y0=80 / 24, dy=80 / 12, colorscale=SCALE, showscale=False,
        opacity=.75, zsmooth='best', hovertemplate='%{z} hareket<extra></extra>'))


def shot_moment(shot, players):
    """Şut anında oyuncuların yeri."""
    fig = pitch(460, half=True)
    for (x, y) in ((120, 36), (120, 44)):
        fig.add_shape(type='line', x0=shot['x'], y0=shot['y'], x1=x, y1=y, line=dict(color=NEUTRAL, width=1))
    groups = (('Takım arkadaşı', BLUE, lambda p: p['takim_arkadasi']),
              ('Rakip', BROWN, lambda p: not p['takim_arkadasi'] and not p['kaleci']),
              ('Kaleci', '#5E3A20', lambda p: not p['takim_arkadasi'] and p['kaleci']))
    for name, color, test in groups:
        part = [p for p in players if test(p)]
        if part:
            fig.add_trace(go.Scatter(
                x=[p['x'] for p in part], y=[p['y'] for p in part], mode='markers', name=name,
                marker=dict(size=14, color=color, symbol='square' if name == 'Kaleci' else 'circle',
                            line=dict(color=SURFACE, width=2)),
                text=[p['ad'] for p in part], hovertemplate='%{text}<extra></extra>'))
    fig.add_trace(go.Scatter(
        x=[shot['x']], y=[shot['y']], mode='markers+text', name='Şutu atan', text=[shot['player']],
        textposition='bottom left' if shot['x'] > 108 else 'bottom center', marker=dict(size=18, color='#162447', line=dict(color=SURFACE, width=2)),
        hovertemplate='%{text}<extra></extra>'))
    return fig


def goal_mouth(shots, color=BLUE):
    """Kaleyi bulan şutların kalede gittiği yer, şutu atanın gözünden. Büyüklük PSxG."""
    fig = base(250, margin=dict(l=0, r=0, t=32, b=0))
    post = dict(color=INK, width=4)
    fig.update_layout(shapes=[
        dict(type='line', x0=33, x1=47, y0=0, y1=0, line=dict(color=PITCH_LINE, width=1.5)),
        dict(type='path', path='M 36,0 L 36,2.67 L 44,2.67 L 44,0', line=post, layer='below')])
    for goal, name in ((False, 'Kurtarış'), (True, 'Gol')):
        part = shots[(shots['outcome'] == 'Goal') == goal]
        if part.empty:
            continue
        fig.add_trace(go.Scatter(
            x=part['goal_y'], y=part['goal_z'], mode='markers', name=name, cliponaxis=False,
            marker=dict(size=9 + 16 * part['psxg'], color=color if goal else 'rgba(255,255,255,.55)',
                        line=dict(color=SURFACE if goal else color, width=1.5), opacity=1),
            text=[f"<b>{r.player}</b>, {minute_label(r)}<br>xG {number(r.xg, 2)}, şut sonrası {number(r.psxg, 2)}"
                  for r in part.itertuples()],
            hovertemplate='%{text}<extra></extra>'))
    fig.update_xaxes(range=[34.5, 45.5], visible=False, constrain='domain')
    fig.update_yaxes(range=[-.25, 3.1], visible=False, scaleanchor='x', constrain='domain')
    return fig


def attack(moves, shot, color=BLUE):
    """Gole giden hücum: pas düz, top sürme noktalı çizgi; numaralar hareket sırası."""
    fig = pitch(500)
    for kind, name, dash in (('Pass', 'Pas', 'solid'), ('Carry', 'Top sürme', 'dot')):
        part = moves[moves['type'] == kind]
        if part.empty:
            continue
        gaps = np.full(len(part), np.nan)
        fig.add_trace(go.Scatter(
            x=np.column_stack([part['x'], part['end_x'], gaps]).ravel(),
            y=np.column_stack([part['y'], part['end_y'], gaps]).ravel(),
            mode='lines', name=name, line=dict(color=color, width=2, dash=dash), hoverinfo='skip'))
    fig.add_trace(go.Scatter(x=[shot['x'], shot['end_x']], y=[shot['y'], shot['end_y']], mode='lines', name='Şut',
                             line=dict(color=INK, width=3), hoverinfo='skip'))
    if len(moves):
        fig.add_trace(go.Scatter(
            x=moves['x'], y=moves['y'], mode='markers+text', showlegend=False, text=moves['no'].astype(str),
            textfont=dict(color='white', size=11), marker=dict(size=20, color=color, line=dict(color=SURFACE, width=1.5)),
            customdata=moves['player'], hovertemplate='%{customdata}<extra></extra>'))
    fig.add_trace(go.Scatter(
        x=[shot['x']], y=[shot['y']], mode='markers', showlegend=False, customdata=[shot['player']],
        marker=dict(size=20, color=INK, symbol='star', line=dict(color=SURFACE, width=1.5)),
        hovertemplate='Gol: %{customdata}<extra></extra>'))
    fig.update_layout(margin=dict(t=32))
    return fig


def lineups(starters):
    """İki takımın ilk on biri aynı sahada; ikinci takım 180 derece çevrilir."""
    fig = pitch(560)
    for i, team in enumerate(starters):
        x, y = zip(*(FORMATION_SPOTS.get(p['mevki'], (30, 40)) for p in team['oyuncular']))
        x, y = np.array(x, float), np.array(y, float)
        if i:
            x, y = 120 - x, 80 - y
        fig.add_trace(go.Scatter(
            x=x, y=y, mode='markers+text', name=f"{team['takim']} ({'-'.join(team['dizilis'])})",
            marker=dict(size=26, color=[BLUE, BROWN][i], line=dict(color=SURFACE, width=2)),
            text=[str(p['no']) for p in team['oyuncular']], textfont=dict(color='white', size=12),
            customdata=[p['ad'] for p in team['oyuncular']], hovertemplate='%{customdata}<extra></extra>'))
        for px, py, p in zip(x, y, team['oyuncular']):
            fig.add_annotation(x=px, y=py, yshift=-23, text=short_name(p['ad']), showarrow=False, font=dict(size=11))
    fig.update_layout(margin=dict(t=32))
    return fig


def pass_network(passes, numbers, min_passes, color=BLUE):
    """Oyuncular ortalama pas yerinde; çizgi kalınlığı iki yönlü pas sayısı."""
    fig = pitch(540)
    spots = passes.groupby('player_id').agg(x=('x', 'mean'), y=('y', 'mean'), ad=('player', 'first'), n=('x', 'size'))
    pairs = passes.dropna(subset=['recipient_id'])
    pair_ids = np.sort(pairs[['player_id', 'recipient_id']].astype(int).to_numpy(), axis=1)
    links = {}
    for a, b in pair_ids:
        links[a, b] = links.get((a, b), 0) + 1
    top = max(links.values(), default=1)
    for (a, b), n in links.items():
        if n >= min_passes and a in spots.index and b in spots.index:
            fig.add_trace(go.Scatter(
                x=[spots.x[a], (spots.x[a] + spots.x[b]) / 2, spots.x[b]],
                y=[spots.y[a], (spots.y[a] + spots.y[b]) / 2, spots.y[b]], mode='lines',
                line=dict(width=1 + 7 * n / top, color=color), opacity=.35, showlegend=False,
                hovertemplate=f'{spots.ad[a]} – {spots.ad[b]}: {n} pas<extra></extra>'))
    fig.add_trace(go.Scatter(
        x=spots.x, y=spots.y, mode='markers+text', showlegend=False,
        marker=dict(size=16 + 24 * np.sqrt(spots.n / spots.n.max()), color=color, opacity=1, line=dict(color=SURFACE, width=2)),
        text=[str(numbers.get(int(i), '')) for i in spots.index], textfont=dict(color='white', size=12),
        customdata=np.column_stack([spots.ad, spots.n]), hovertemplate='%{customdata[0]}: %{customdata[1]} pas<extra></extra>'))
    for s in spots.itertuples():
        fig.add_annotation(x=s.x, y=s.y, yshift=-26, text=short_name(s.ad), showarrow=False, font=dict(size=11))
    return fig


# --- İstatistik grafikleri -------------------------------------------------

def xg_flow(shots, home, away, end):
    """Maç boyunca biriken xG; goller işaretli."""
    fig = base(340)
    for team, color in ((home, BLUE), (away, BROWN)):
        part = shots[shots['team'] == team].sort_values('time')
        x = [0, *part['time'], end]
        y = [0, *part['xg'].cumsum(), part['xg'].sum()]
        fig.add_trace(go.Scatter(x=x, y=y, mode='lines', name=team, hoverinfo='skip',
                                 line=dict(color=color, width=2, shape='hv')))
        goals = part.assign(total=part['xg'].cumsum())[part['outcome'] == 'Goal']
        fig.add_trace(go.Scatter(
            x=goals['time'], y=goals['total'], mode='markers', showlegend=False,
            marker=dict(size=11, color=color, line=dict(color=SURFACE, width=2)),
            text=[f'<b>Gol: {r.player}</b>, {minute_label(r)}<br>xG {number(r.xg, 2)}' for r in goals.itertuples()],
            hovertemplate='%{text}<extra></extra>'))
        fig.add_annotation(x=end, y=y[-1], text=number(y[-1], 2), showarrow=False, xanchor='left', xshift=6)
    fig.update_xaxes(title='Oynanan dakika', range=[0, end * 1.06], showgrid=False)
    fig.update_yaxes(title='Biriken xG', rangemode='tozero')
    return fig


def percentile_bars(labels, values, texts):
    """Yüzdelikler (0-100) ve yanında 90 dakikalık değer."""
    fig = base(40 * len(labels) + 40, bargap=.5)
    fig.add_trace(go.Bar(
        x=values, y=labels, orientation='h', text=[number(v) for v in values], textposition='outside',
        marker=dict(color=BLUE, cornerradius=4), customdata=texts, cliponaxis=False,
        hovertemplate='%{y}: %{customdata}<br>Yüzdelik %{x:.0f}<extra></extra>'))
    fig.add_vline(x=50, line=dict(color=MUTED, width=1.5, dash='dash'))
    fig.update_xaxes(range=[0, 108], tickvals=[0, 25, 50, 75, 100])
    fig.update_yaxes(autorange='reversed', showgrid=False, color=INK)
    return fig


def radar(labels, series):
    """series: [(ad, yüzdelikler)] en fazla iki oyuncu ya da takım."""
    fig = base(460, margin=dict(l=120, r=120, t=56, b=40))
    labels = ['<br>'.join(t.rsplit(' ', 1)) if len(t) > 22 else t for t in labels]
    for (name, values), color, fill in zip(series, (BLUE, BROWN), ('rgba(47,85,151,.12)', 'rgba(181,98,42,.12)')):
        fig.add_trace(go.Scatterpolar(
            r=[*values, values[0]], theta=[*labels, labels[0]], name=name, fill='toself', fillcolor=fill,
            line=dict(color=color, width=2), hovertemplate='%{theta}: yüzdelik %{r:.0f}<extra>' + name + '</extra>'))
    fig.update_layout(polar=dict(
        bgcolor=SURFACE, radialaxis=dict(range=[0, 100], tickvals=[25, 50, 75], gridcolor=GRID, color=MUTED, showline=False, angle=90, tickangle=90),
        angularaxis=dict(gridcolor=GRID, linecolor=GRID, direction='clockwise', rotation=90)))
    return fig


def _place_labels(xs, ys, texts, order, width=900, height=420):
    """Adları sırayla yerleştirir; dört yönde de başka bir adla ya da noktayla çakışanı yazmaz."""
    span = lambda v: (v - v.min()) / ((v.max() - v.min()) or 1)
    px, py = span(np.asarray(xs, float)) * width, span(np.asarray(ys, float)) * height
    dots = [(a - 5, b - 5, a + 5, b + 5) for a, b in zip(px, py)]
    taken, shown, positions = dots, [''] * len(texts), ['top center'] * len(texts)
    for i in order:
        w = 7 * len(texts[i])
        options = {'top center': (px[i] - w / 2, py[i] + 6), 'bottom center': (px[i] - w / 2, py[i] - 22),
                   'middle right': (px[i] + 8, py[i] - 8), 'middle left': (px[i] - 8 - w, py[i] - 8)}
        for position, (x0, y0) in options.items():
            if all(x0 > c + 4 or x0 + w + 4 < a or y0 > d or y0 + 16 < b for a, b, c, d in taken):
                taken.append((x0, y0, x0 + w, y0 + 16))
                shown[i], positions[i] = texts[i], position
                break
    return shown, positions


def scatter(table, x, y, x_label, y_label, names, highlight=(), digits=2, height=480, name_extremes=5, width=900,
            reverse_y=False):
    """Ortalama çizgili dağılım; seçilenler ve uçtakiler adıyla yazılır."""
    table = table.dropna(subset=[x, y])
    fig = base(height)
    selected = table.index.isin(list(highlight))
    z = ((table[[x, y]] - table[[x, y]].mean()) / table[[x, y]].std().replace(0, 1)).abs().max(axis=1).to_numpy()
    order = [*np.flatnonzero(selected), *[i for i in np.argsort(-z)[:name_extremes] if not selected[i]]]
    labels, positions = _place_labels(table[x], -table[y] if reverse_y else table[y], table[names].tolist(), order, width, height - 60)
    fig.add_trace(go.Scatter(
        x=table[x], y=table[y], mode='markers+text', text=labels, textposition=positions, cliponaxis=False,
        textfont=dict(size=12, color=INK), customdata=table[names],
        marker=dict(size=np.where(selected, 14, 9), color=np.where(selected, BROWN, BLUE), opacity=1,
                    line=dict(color=SURFACE, width=1.5)),
        hovertemplate=f'<b>%{{customdata}}</b><br>{x_label}: %{{x:.{digits}f}}<br>{y_label}: %{{y:.{digits}f}}<extra></extra>'))
    average = dict(color=MUTED, width=1.5, dash='dash')
    note = lambda column: dict(annotation_text='ortalama ' + number(table[column].mean(), digits),
                               annotation_font=dict(size=11, color=MUTED))
    fig.add_vline(x=table[x].mean(), line=average, layer='below', **note(x))
    fig.add_hline(y=table[y].mean(), line=average, layer='below', **note(y))
    fig.update_xaxes(title=x_label)
    fig.update_yaxes(title=y_label, autorange='reversed' if reverse_y else True)
    return fig


def form(rows):
    """Maç maç puan."""
    fig = base(260)
    fig.add_trace(go.Scatter(
        x=rows['etiket'], y=rows['puan'], mode='lines+markers', line=dict(color=BLUE, width=2),
        marker=dict(size=9, line=dict(color=SURFACE, width=2)), customdata=rows[['dakika', 'xg', 'gol']],
        hovertemplate='%{x}<br>Puan %{y:.1f}<br>%{customdata[0]:.0f} dakika, %{customdata[2]:.0f} gol, '
                      'xG %{customdata[1]:.2f}<extra></extra>'))
    fig.update_yaxes(title='Maç puanı', range=[min(5, rows['puan'].min() - .3), max(8, rows['puan'].max() + .3)])
    fig.update_xaxes(showgrid=False, type='category')
    return fig


def calibration(rows):
    top = max(max(r['tahmin'], r['gercek']) for r in rows) * 110
    fig = base(380)
    fig.add_trace(go.Scatter(x=[0, top], y=[0, top], mode='lines', name='Kusursuz tahmin', hoverinfo='skip',
                             line=dict(color=MUTED, width=1.5, dash='dash')))
    fig.add_trace(go.Scatter(
        x=[100 * r['tahmin'] for r in rows], y=[100 * r['gercek'] for r in rows], mode='lines+markers', name='Model',
        line=dict(color=BLUE, width=2), marker=dict(size=10, line=dict(color=SURFACE, width=2)),
        customdata=[r['sut'] for r in rows],
        hovertemplate='Tahmin %%{x:.1f}, gerçekleşen %%{y:.1f}<br>%{customdata} şut<extra></extra>'))
    fig.update_xaxes(title='Modelin verdiği ortalama gol olasılığı (%)')
    fig.update_yaxes(title='Gerçekten gol olan şut (%)')
    return fig


def bars(labels, values, title, digits=2, height=None):
    fig = base(height or max(32 * len(labels) + 60, 140), bargap=.4)
    fig.add_trace(go.Bar(x=values, y=labels, orientation='h', marker=dict(color=BLUE, cornerradius=4),
                         hovertemplate=f'%{{y}}: %{{x:.{digits}f}}<extra></extra>'))
    fig.update_yaxes(autorange='reversed', showgrid=False, color=INK)
    fig.update_xaxes(title=title)
    return fig


def threat_grid(values):
    fig = pitch(480)
    rows, cols = values.shape
    fig.add_trace(go.Heatmap(z=values, x0=60 / cols, dx=120 / cols, y0=40 / rows, dy=80 / rows, colorscale=SCALE,
                             zmax=.15, zmin=0, opacity=.85, showscale=False,
                             hovertemplate='xT %{z:.3f}<extra></extra>'))
    return fig


def small_bars(panels, labels, key, columns=3):
    """Her ölçü için küçük bir çubuk grafik; dar ekranda alt alta dizilir.

    panels: [(başlık, değerler, basamak, ortalamalar ya da None)]; labels: çubukların adları.
    Değer çubuğun altında, adın yanında yazılır; kahverengi çizgi ortalamadır.
    """
    for start in range(0, len(panels), columns):
        for i, column in enumerate(st.columns(columns, gap='medium')):
            if start + i >= len(panels):
                break
            title, values, digits, averages = panels[start + i]
            texts = [number(v, digits) for v in values]
            hover = texts if averages is None else [
                f'{t}<br>ortalama {number(a, digits)}' for t, a in zip(texts, averages)]
            places = list(range(len(labels)))
            fig = base(170, margin=dict(l=0, r=0, t=8, b=8), showlegend=False)
            fig.add_trace(go.Bar(x=places, y=values, width=.55, marker=dict(color=BLUE, cornerradius=4),
                                 text=labels, textposition='none', customdata=hover,
                                 hovertemplate='<b>%{text}</b><br>%{customdata}<extra></extra>'))
            for x, average in zip(places, averages or []):
                fig.add_shape(type='line', x0=x - .36, x1=x + .36, y0=average, y1=average, line=dict(color=BROWN, width=2.5))
            fig.update_xaxes(showgrid=False, range=[-.6, len(labels) - .4], tickvals=places, tickangle=0,
                             ticktext=[f'<b>{t}</b><br>{name}' for t, name in zip(texts, labels)], tickfont=dict(size=11, color=INK))
            fig.update_yaxes(visible=False, range=[0, 1.08 * max([*values, *(averages or [])]) or 1])
            with column:
                st.markdown(f'**{title}**')
                show(fig, key=f'{key}_{start + i}')
