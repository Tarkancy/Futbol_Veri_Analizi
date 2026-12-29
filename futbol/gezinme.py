"""Sayfalar arası geçiş: bir oyuncuya, maça ya da takıma tıklayınca ilgili sayfa onunla açılır."""
import streamlit as st


def go(page, **target):
    """Sayfayı açar; target, açılan sayfanın take() ile alacağı seçimlerdir."""
    st.session_state['git'] = target
    st.switch_page(f'sayfalar/{page}.py')


def take(name):
    """Başka sayfadan gelen seçimi bir kez verir."""
    return st.session_state.get('git', {}).pop(name, None)


def clicked_row(state):
    """Tabloda tıklanan hücrenin satır sırası, yoksa None."""
    cells = state['selection']['cells'] if state else []
    return cells[0][0] if cells else None


def clicked_point(state):
    """Grafikte tıklanan noktanın sırası, yoksa None."""
    points = state['selection']['points'] if state else []
    return points[0]['point_index'] if points else None


def player_list(rows, key, top=None):
    """[(oyuncu_id, ad, takım, değer, gösterilen metin)] listesi; ada basınca profil açılır."""
    top = top or max((r[3] for r in rows), default=0) or 1
    with st.container(key=f'oyuncu_listesi_{key}', gap=None):
        for player_id, name, team, value, text in rows:
            with st.container(horizontal=True, vertical_alignment='center', gap='small'):
                if st.button(name, key=f'{key}_{player_id}', type='tertiary', help=f'{name} profilini aç'):
                    go('oyuncular', oyuncu=player_id)
                st.markdown(f':gray[{team}]', width='stretch')
                st.markdown(text, width='content')
            width = max(0, min(100, 100 * value / top))
            st.markdown(f'<div class="iz"><i style="width:{width:.0f}%"></i></div>', unsafe_allow_html=True)
