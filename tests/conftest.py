import pytest


@pytest.fixture(autouse=True)
def private_watch_list(tmp_path, monkeypatch):
    """Testler kullanıcının gerçek izleme listesine dokunmasın."""
    monkeypatch.setenv('FUTBOL_ANALIZ_KLASORU', str(tmp_path))
