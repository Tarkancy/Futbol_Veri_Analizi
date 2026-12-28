"""Futbol Analiz Stüdyosu: sayfa düzeni, turnuva seçimi ve gezinme."""
import streamlit as st

from futbol.bicim import STYLE, html
from futbol.gezinme import take
from futbol.turnuvalar import COMPETITIONS

st.set_page_config(page_title='Futbol Analiz Stüdyosu', page_icon=':material/sports_soccer:', layout='wide')
html(STYLE)

page = st.navigation([
    st.Page('sayfalar/genel.py', title='Genel bakış', icon=':material/dashboard:', default=True),
    st.Page('sayfalar/mac.py', title='Maç', icon=':material/scoreboard:'),
    st.Page('sayfalar/oyuncular.py', title='Oyuncular', icon=':material/person_search:'),
    st.Page('sayfalar/taktik.py', title='Taktik', icon=':material/scatter_plot:'),
    st.Page('sayfalar/takimlar.py', title='Takımlar', icon=':material/groups:'),
    st.Page('sayfalar/turnuvalar.py', title='Turnuvalar', icon=':material/compare_arrows:'),
    st.Page('sayfalar/yontem.py', title='Yöntem', icon=':material/functions:'),
])

tournament = take('turnuva')
if tournament:
    st.session_state['turnuva'] = tournament
with st.sidebar:
    st.selectbox('Turnuva', list(COMPETITIONS), format_func=lambda k: COMPETITIONS[k]['ad'], key='turnuva')
    st.caption('Veri: StatsBomb açık veri. Seri penaltılar hiçbir sayıya girmez.')

page.run()
