import streamlit as st

from futbol import grafik, tablolar
from futbol.gezinme import clicked_point, go
from futbol.tablolar import METRICS, MIN_MINUTES, PERCENTAGES, label
from futbol.turnuvalar import POSITION_NAMES

key = st.session_state['turnuva']
per90 = tablolar.players_per_90(key)

# Grup: [(başlık, yatay, dikey, açıklama)]
QUESTIONS = {
    'Kaleciler': (['GK'], [
        ('Kurtarış ve önlenen gol', 'kurtaris', 'onlenen_gol', 'Yukarıdakiler, kaleyi bulan şutların kalitesine göre beklenenden az gol yedi.'),
        ('Oyun kurma', 'basarili_uzun_pas', 'pas_yuzdesi', 'Sağdakiler uzun, yukarıdakiler güvenli oynadı.')]),
    'Savunmacılar': (['CB', 'FB'], [
        ('Oyun kurma ve savunma', 'ilerletici_pas', 'uzaklastirma', 'Sağdakiler topu ileri taşıdı, yukarıdakiler tehlikeyi uzaklaştırdı.'),
        ('Top kazanma ve kaybetme', 'top_kaybi', 'top_kazanma', 'Sol üst: çok top kazanıp az kaybedenler.')]),
    'Orta sahalar': (['MID'], [
        ('Yaratıcılık', 'ilerletici_pas', 'xa', 'Sağ üst: hem topu ileri taşıyıp hem pozisyon hazırlayanlar.'),
        ('Pres ve top kapma', 'pres', 'pas_arasi', 'Sağdakiler çok pres yaptı, yukarıdakiler pas kesti.')]),
    'Hücumcular': (['WG', 'ST'], [
        ('Bitiricilik', 'penaltisiz_xg', 'gol', 'Sağdakiler çok pozisyona girdi, yukarıdakiler çok gol attı.'),
        ('Tehdit yaratma', 'xt', 'penaltisiz_xg', 'Sağdakiler topu tehlikeli bölgeye taşıdı, yukarıdakiler oradan şut attı.')]),
}

st.title('Taktik')
st.write(f'Her nokta en az {MIN_MINUTES} dakika oynamış bir oyuncu, değerler 90 dakika başına. '
         'Kesikli çizgiler bu oyuncuların ortalaması. Profili açmak için bir noktaya tıkla.')

c1, c2 = st.columns([1.6, 1])
group = c1.segmented_control('Mevki', [*QUESTIONS, 'Kendi grafiğin'], default='Orta sahalar') or 'Orta sahalar'
groups = QUESTIONS[group][0] if group in QUESTIONS else c1.multiselect(
    'Mevkiler', list(POSITION_NAMES), default=['WG', 'ST'], format_func=POSITION_NAMES.get)
pool = per90[per90['mevki_grubu'].isin(groups) & (per90['dakika'] >= MIN_MINUTES)]
labels = {i: f'{r.oyuncu} ({r.takim})' for i, r in zip(pool.index, pool.itertuples())}
highlight = c2.multiselect('Vurgula', list(labels), format_func=labels.get, placeholder='Oyuncu seç')


def player_scatter(x, y, key, **size):
    """Dağılımı çizer; tıklanan oyuncunun profiline gider."""
    shown = pool.dropna(subset=[x, y])
    clicked = clicked_point(grafik.show(
        grafik.scatter(shown, x, y, label(x), label(y), 'oyuncu', highlight, name_extremes=8, **size),
        key=key, on_select='rerun', selection_mode='points'))
    if clicked is not None:
        go('oyuncular', oyuncu=int(shown.index[clicked]))


if pool.empty:
    st.caption('En az bir mevki seç.')
elif group in QUESTIONS:
    for title, x, y, note in QUESTIONS[group][1]:
        st.subheader(title)
        st.caption(note)
        player_scatter(x, y, title)
else:
    options = [*METRICS, *PERCENTAGES]
    x = c1.selectbox('Yatay eksen', options, index=options.index('xt'), format_func=label)
    y = c2.selectbox('Dikey eksen', options, index=options.index('xa'), format_func=label)
    if x == y:
        st.caption('İki eksen için farklı ölçüler seç.')
    else:
        player_scatter(x, y, 'kendi_grafigin', height=560)
