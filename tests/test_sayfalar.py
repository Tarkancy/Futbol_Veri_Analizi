"""Her sayfa her turnuvada hatasız açılıyor mu? Maç sayfası ilk seferde internet ister."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from futbol.turnuvalar import COMPETITIONS

APP = str(Path(__file__).resolve().parent.parent / 'app.py')


@pytest.mark.parametrize('page', ['genel', 'mac', 'oyuncular', 'taktik', 'takimlar', 'yontem'])
@pytest.mark.parametrize('tournament', COMPETITIONS)
def test_page_opens(page, tournament):
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.sidebar.selectbox[0].select(tournament).run()
    if page != 'genel':
        app.switch_page(f'sayfalar/{page}.py').run()
    assert not app.exception
    assert not app.error
