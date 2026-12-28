"""Sayı biçimi, sayfa stili ve küçük HTML parçaları."""
from html import escape

import pandas as pd
import streamlit as st

from futbol.turnuvalar import flag_url

STYLE = '''
<style>
.block-container { max-width: 1240px; padding-top: 3rem; padding-bottom: 4rem; }
.skor { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 24px;
  padding: 24px; margin: 8px 0 16px; background: #162447; color: #F5EFE6; border-radius: 12px; }
.skor .takim { display: flex; align-items: center; gap: 12px; font-size: 1.25rem; }
.skor .takim:last-child { flex-direction: row-reverse; }
.skor .sayi { font-family: Newsreader, Georgia, serif; font-size: 2.75rem; line-height: 1; text-align: center;
  font-variant-numeric: lining-nums tabular-nums; white-space: nowrap; }
.skor .alt { margin-top: 8px; font-size: .875rem; color: #C9CEDD; text-align: center; }
.skor img { width: 40px; border-radius: 3px; }
.liste { display: grid; gap: 12px; margin: 4px 0 12px; }
.liste .satir { display: grid; grid-template-columns: 1fr auto; column-gap: 12px; row-gap: 4px; font-size: .9375rem; }
.liste .deger { font-variant-numeric: tabular-nums; }
.liste .takim { color: #6B6152; }
.liste .iz { grid-column: 1 / -1; height: 4px; border-radius: 2px; background: #EBE2D3; }
.liste .iz i { display: block; height: 4px; border-radius: 2px; background: #2F5597; }
.karsi { display: grid; grid-template-columns: 5rem 1fr 5rem; gap: 4px 12px; padding: 8px 0;
  border-bottom: 1px solid #EBE2D3; font-variant-numeric: tabular-nums; }
.karsi span { text-align: center; color: #5C5346; }
.karsi b { font-weight: 500; } .karsi b:last-of-type { text-align: right; }
.karsi .iki { grid-column: 1 / -1; display: flex; gap: 2px; height: 6px; }
.karsi .iki i { background: #2F5597; border-radius: 3px 0 0 3px; }
.karsi .iki i + i { background: #B5622A; border-radius: 0 3px 3px 0; }
.akis { display: grid; grid-template-columns: 1fr 3.5rem 1fr; gap: 8px 12px; align-items: baseline; }
.akis .ev { text-align: right; } .akis .dk { text-align: center; color: #6B6152; font-variant-numeric: tabular-nums; }
.akis .gol { font-weight: 600; } .akis small { color: #6B6152; }
@media (max-width: 640px) {
  .skor { grid-template-columns: 1fr; gap: 12px; } .skor .takim, .skor .takim:last-child { flex-direction: row; justify-content: center; }
}
</style>
'''


def number(value, digits=0):
    """Türkçe sayı: 1.234,5"""
    if value is None or pd.isna(value):
        return '–'
    text = f'{value:,.{digits}f}'
    return text.replace(',', ' ').replace('.', ',').replace(' ', '.')


def minute_label(event):
    """Olayın dakikası; uzatma dakikaları 45+2′ biçiminde."""
    end = {1: 45, 2: 90, 3: 105, 4: 120}.get(getattr(event, 'period', None))
    minute = event.minute + 1
    return f'{end}+{minute - end}′' if end and minute > end else f'{minute}′'


def short_name(name):
    """Sahada yazılacak kısa ad: Ángel Di María -> Di María."""
    return name.split(maxsplit=1)[-1]


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def flag(team):
    url = flag_url(team)
    return f'<img src="{url}" alt="">' if url else ''


def ranked_list(rows, top=None):
    """[(ad, takım, değer, gösterilen metin)] listesini ince çubuklarla yazar."""
    top = top or max((r[2] for r in rows), default=0) or 1
    items = ''.join(
        f'<div class="satir"><div>{escape(name)} <span class="takim">{escape(team)}</span></div>'
        f'<div class="deger">{text}</div>'
        f'<div class="iz"><i style="width:{max(0, 100 * value / top):.0f}%"></i></div></div>'
        for name, team, value, text in rows)
    html(f'<div class="liste">{items}</div>')


def versus(title, home, away, digits=0, suffix=''):
    """İki takımın aynı sayısını karşılıklı gösterir."""
    total = home + away
    share = 100 * home / total if total else 50
    html(f'<div class="karsi"><b>{number(home, digits)}{suffix}</b><span>{escape(title)}</span>'
         f'<b>{number(away, digits)}{suffix}</b>'
         f'<div class="iki"><i style="width:{share:.1f}%"></i><i style="width:{100 - share:.1f}%"></i></div></div>')
