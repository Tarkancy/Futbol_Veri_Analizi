import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from data_loader import get_match_events, get_worldcup_2022_matches
from feature_engineering import extract_shot_features


def train_xg_model():
  print('🏆 Katar 2022 Dünya Kupası Maçlarından Şut Verileri Toplanıyor...')
  matches = get_worldcup_2022_matches()

  all_shots = []
  # Modelin iyi öğrenmesi için turnuvadaki ilk 20 maçın tüm şutlarını toplayalım
  for idx, match in matches.head(20).iterrows():
    try:
      events = get_match_events(match['match_id'])
      shots = extract_shot_features(events)
      if not shots.empty:
        all_shots.append(shots)
    except Exception as e:
      continue

  df_shots = pd.concat(all_shots, ignore_index=True)
  print(f'✅ Toplam {len(df_shots)} adet şut verisi toplandı!')

  # Özellikler (Features) ve Hedef Değişken (Target)
  X = df_shots[['distance', 'angle_deg']]  # Model girdileri
  y = df_shots['is_goal']  # Target (1: Gol, 0: Kaçtı)

  # Veriyi Eğitim ve Test Olarak Böl
  X_train, X_test, y_train, y_test = train_test_split(
      X, y, test_size=0.2, random_state=42
  )

  # Lojistik Regresyon Modeli Eğit
  print('🤖 xG Makine Öğrenmesi Modeli Eğitiliyor...')
  model = LogisticRegression()
  model.fit(X_train, y_train)

  # Modeli Kaydet
  joblib.dump(model, 'xg_model.pkl')
  print("💾 xG Modeli Başarıyla Eğitildi ve 'xg_model.pkl' Olarak Kaydedildi!")


if __name__ == '__main__':
  train_xg_model()