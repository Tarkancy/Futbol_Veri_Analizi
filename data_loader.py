import pandas as pd
from statsbombpy import sb

def get_worldcup_2022_matches():
    """Katar 2022 Dünya Kupası maçlarını getirir."""
    # Competition ID 43 = FIFA World Cup, Season ID 106 = 2022
    matches = sb.matches(competition_id=43, season_id=106)
    return matches

def get_match_events(match_id):
    """Seçilen maçın tüm olay (event) verilerini çeker."""
    events = sb.events(match_id=match_id)
    return events

if __name__ == "__main__":
    print("🏆 Katar 2022 Dünya Kupası Maçları Yükleniyor...")
    matches = get_worldcup_2022_matches()
    print(f"Toplam Maç Sayısı: {len(matches)}\n")
    print(matches[['home_team', 'away_team', 'home_score', 'away_score']].head())