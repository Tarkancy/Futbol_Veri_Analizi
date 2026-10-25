import numpy as np
import pandas as pd

def extract_shot_features(events):
    """
    Ham olay (event) verisinden sadece ŞUT'ları filtreler ve 
    xG modeli için gereken matematiksel özellikleri hesaplar.
    """
    # 1. Sadece şut olan olayları seç
    shots = events[events['type'] == 'Shot'].copy()
    
    if shots.empty:
        return pd.DataFrame()

    # 2. x ve y koordinatlarını ayır (StatsBomb sahası: 120x80)
    shots['x'] = shots['location'].apply(lambda loc: loc[0])
    shots['y'] = shots['location'].apply(lambda loc: loc[1])

    # 3. Kale Merkezine Olan Öklid Mesafesi (Kale Merkezi: x=120, y=40)
    shots['distance'] = np.sqrt((120 - shots['x'])**2 + (40 - shots['y'])**2)

    # 4. Kaleyi Gören Açı Calculation (Trigonometri / Arctan)
    dx = 120 - shots['x']
    dy = np.abs(40 - shots['y'])
    
    shots['angle_rad'] = np.arctan2(8 * dx, (dx**2 + dy**2 - 16))
    shots['angle_deg'] = np.degrees(shots['angle_rad'])

    # 5. Hedef Değişken (Target): Gol oldu mu? (1 veya 0)
    shots['is_goal'] = shots['shot_outcome'].apply(lambda x: 1 if x == 'Goal' else 0)

    # Temizlenmiş ve türetilmiş özellikleri içeren veri çerçevesi
    feature_cols = ['player', 'team', 'minute', 'x', 'y', 'distance', 'angle_deg', 'shot_body_part', 'shot_type', 'is_goal']
    return shots[feature_cols]

if __name__ == "__main__":
    from data_loader import get_worldcup_2022_matches, get_match_events

    print("⚽ Örnek Maç Verisi Çekiliyor...")
    matches = get_worldcup_2022_matches()
    
    # İlk maçın ID'sini doğrudan alalım (Hata riskini sıfırlar)
    sample_match_id = matches.iloc[0]['match_id']
    home = matches.iloc[0]['home_team']
    away = matches.iloc[0]['away_team']
    
    print(f"Seçilen Maç: {home} vs {away} (ID: {sample_match_id})")
    events = get_match_events(sample_match_id)

    print("📐 Matematiksel Nitelikler (Features) Türetiliyor...")
    shot_features = extract_shot_features(events)
    
    print("\n--- Türetilen Şut Verileri (İlk 5 Şut) ---")
    print(shot_features[['player', 'distance', 'angle_deg', 'shot_body_part', 'is_goal']].head())