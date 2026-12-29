"""İzleme listesi: kullanıcının klasöründe tutulur, uygulama kapanınca silinmez."""
import json
import os
from pathlib import Path


def list_path():
    folder = os.environ.get('FUTBOL_ANALIZ_KLASORU')
    return (Path(folder) if folder else Path.home() / '.futbol_analiz') / 'izleme_listesi.json'


def load():
    """{turnuva: {oyuncu_id: not}}"""
    try:
        data = json.loads(list_path().read_text(encoding='utf-8'))
        return {key: {int(p): str(note) for p, note in players.items()} for key, players in data.items()}
    except (OSError, ValueError, AttributeError):
        return {}


def save(tournament, players):
    """Turnuvanın listesini yazar; diğer turnuvalara dokunmaz."""
    data = load() | {tournament: {int(p): note for p, note in players.items()}}
    path = list_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix('.tmp')
    partial.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    partial.replace(path)
