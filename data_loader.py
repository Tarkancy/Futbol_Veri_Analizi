"""StatsBomb açık verisini ham olay kayıtları olarak getirir.

İndirilen her dosya .onbellek/ klasöründe saklanır; aynı maç ikinci kez internet istemez.
"""
import gzip
import json
from pathlib import Path

from statsbombpy import sb

CACHE_DIR = Path(__file__).resolve().parent / '.onbellek'


def _cached(name, fetch):
    path = CACHE_DIR / f'{name}.json.gz'
    if path.exists():
        try:
            with gzip.open(path, 'rt', encoding='utf-8') as f:
                return json.load(f)
        except (OSError, EOFError, ValueError):
            pass  # yarım kalmış dosya: yeniden indir
    data = fetch()
    try:
        CACHE_DIR.mkdir(exist_ok=True)
        partial = path.with_suffix('.tmp')
        with gzip.open(partial, 'wt', encoding='utf-8', compresslevel=5) as f:
            json.dump(data, f)
        partial.replace(path)
    except OSError:
        pass  # klasöre yazılamıyorsa önbelleksiz devam et
    return data


def get_matches(comp_id, season_id):
    """Turnuvanın maçları, tarih sırasıyla."""
    matches = _cached(
        f'maclar_{comp_id}_{season_id}',
        lambda: list(sb.matches(competition_id=comp_id, season_id=season_id, fmt='dict').values()))
    return sorted(matches, key=lambda m: (m['match_date'], m['kick_off'] or '', m['match_id']))


def get_match_events(match_id):
    """Maçın olayları, oynanış sırasıyla."""
    events = _cached(
        f'olaylar_{match_id}', lambda: list(sb.events(match_id=match_id, fmt='dict').values()))
    return sorted(events, key=lambda e: e['index'])


def get_lineups(match_id):
    """Maç kadroları: [{'team_name': ..., 'lineup': [...]}, ...]"""
    return _cached(f'kadro_{match_id}', lambda: list(sb.lineups(match_id=match_id, fmt='dict').values()))
