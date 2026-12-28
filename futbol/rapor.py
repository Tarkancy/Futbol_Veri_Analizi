"""Tek sayfalık PDF oyuncu raporu."""
import io
from datetime import date

import numpy as np
from matplotlib.backends.backend_pdf import FigureCanvasPdf
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from futbol.bicim import number

BLUE, BROWN, INK, MUTED, TRACK, SURFACE = '#2F5597', '#B5622A', '#242938', '#6B6152', '#EBE2D3', '#FBF8F3'


def _clean(ax):
    ax.set_facecolor(SURFACE)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(length=0, labelsize=8.5, colors=INK)


def _title(ax, text):
    ax.set_title(text, loc='left', fontsize=11, color='#162447', pad=10)


def player_report(info, tournament, position, profile, history, shots, similar):
    """PDF dosyasının baytları.

    profile: [(ölçü, yüzdelik, 90 dakikalık değer metni)]
    """
    fig = Figure(figsize=(8.27, 11.69), facecolor=SURFACE)
    FigureCanvasPdf(fig)
    fig.add_artist(Rectangle((0, .885), 1, .115, transform=fig.transFigure, color='#162447'))
    fig.text(.07, .945, info['oyuncu'], fontsize=22, color='#F5EFE6')
    fig.text(.07, .912, f"{info['takim']}, {position.lower()}   |   {tournament}", fontsize=11, color='#D6C7AE')

    goalkeeper = info['mevki_grubu'] == 'GK'
    facts = [('Puan', number(info['puan'], 2)), ('Maç', number(info['mac'])), ('Dakika', number(info['dakika']))]
    facts += ([('Kurtarış', number(info['kurtaris'])), ('Yenen gol', number(info['yenen_gol'])),
               ('Önlenen gol', number(info['onlenen_gol'], 2))] if goalkeeper else
              [('Gol / xG', f"{number(info['gol'])} / {number(info['xg'], 2)}"),
               ('Asist / xA', f"{number(info['asist'])} / {number(info['xa'], 2)}"), ('xT', number(info['xt'], 2))])
    for i, (name, value) in enumerate(facts):
        fig.text(.07 + i * .148, .847, name, fontsize=8.5, color=MUTED)
        fig.text(.07 + i * .148, .823, value, fontsize=14, color=INK)

    ax = fig.add_axes([.29, .5, .53, .27])
    _clean(ax)
    y = np.arange(len(profile))
    ax.barh(y, 100, height=.36, color=TRACK)
    ax.barh(y, [p[1] for p in profile], height=.36, color=BLUE)
    for i, (_, rank, text) in enumerate(profile):
        ax.text(103, i, f'{number(rank)}', va='center', fontsize=9, color=INK)
        ax.text(114, i, text, va='center', fontsize=9, color=MUTED)
    ax.set_yticks(y, [p[0] for p in profile])
    ax.set_xticks([])
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    fig.text(.07, .79, 'Mevkisine göre yüzdelik (100 = en iyi) ve 90 dakika başına değer', fontsize=11, color='#162447')

    ax = fig.add_axes([.09, .28, .5, .15])
    _clean(ax)
    _title(ax, 'Maç maç puanı')
    ax.grid(axis='y', color=TRACK, linewidth=.8)
    ax.set_axisbelow(True)
    x = np.arange(len(history))
    ax.plot(x, history['puan'], color=BLUE, linewidth=1.8, marker='o', markersize=6, markeredgecolor=SURFACE)
    ax.set_xticks(x, [t.replace(' ', '\n') for t in history['etiket']], fontsize=7.5)
    ax.set_ylim(min(5, history['puan'].min() - .3), max(8, history['puan'].max() + .3))

    ax = fig.add_axes([.64, .235, .3, .205])
    _clean(ax)
    _title(ax, 'Şutları (dolu: gol)')
    for x0, y0, w, h in ((0, 60, 80, 60), (18, 102, 44, 18), (30, 114, 20, 6), (36, 120, 8, 2)):
        ax.add_patch(Rectangle((x0, y0), w, h, fill=False, edgecolor='#CDBFA8', linewidth=1))
    if len(shots):
        goal = (shots['outcome'] == 'Goal').to_numpy()
        size = 20 + 260 * shots['xg'].to_numpy()
        for mask, face in ((~goal, 'none'), (goal, BROWN)):
            ax.scatter(shots['y'][mask], shots['x'][mask], s=size[mask], facecolor=face, edgecolor=BROWN, linewidth=1.2)
    else:
        ax.text(40, 90, 'Turnuvada şutu yok', ha='center', fontsize=9, color=MUTED)
    ax.set_xlim(-1, 81)
    ax.set_ylim(59, 123)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])

    fig.text(.07, .185, 'Profili en benzer oyuncular', fontsize=11, color='#162447')
    for i, row in enumerate(similar.itertuples()):
        fig.text(.07, .162 - i * .019, f'{row.oyuncu} ({row.takim})', fontsize=9.5, color=INK)
        fig.text(.5, .162 - i * .019, f'benzerlik {number(row.benzerlik)}', fontsize=9.5, color=MUTED)

    fig.text(.07, .035, 'Yüzdelikler, aynı mevkide en az 180 dakika oynayan oyuncular içindedir. Bir turnuva az maç demektir; '
             'sonuçları temkinli oku.\nVeri: StatsBomb açık veri. Futbol Analiz Stüdyosu, '
             f'{date.today().strftime("%d.%m.%Y")}', fontsize=7.5, color=MUTED, linespacing=1.6)
    buffer = io.BytesIO()
    fig.savefig(buffer, format='pdf', facecolor=SURFACE)
    return buffer.getvalue()
