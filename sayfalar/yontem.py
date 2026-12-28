import pandas as pd
import streamlit as st

from futbol import grafik, xg, xt
from futbol.bicim import number
from futbol.turnuvalar import COMPETITIONS

model = xg.load_model()
evaluation = model['evaluation']

st.title('Yöntem')
st.write('Uygulamadaki sayıların nasıl hesaplandığı ve modelin ne kadar tuttuğu.')

st.subheader('Gol beklentisi (xG) modeli')
st.write(
    f"Lojistik regresyon, beş turnuvadaki {number(evaluation['sut'])} penaltı dışı şut ve {number(evaluation['gol'])} golle "
    'eğitildi. Ölçüm için her turnuva, onu hiç görmemiş bir modelle tahmin edildi: model diğer dört turnuvayla '
    'eğitilip beşincide denendi.')
rows = pd.DataFrame(evaluation['modeller']).T.rename(columns={
    'auc': 'AUC', 'log_loss': 'Log kaybı', 'brier': 'Brier', 'toplam_xg': 'Toplam xG'})
st.dataframe(rows, column_config={'AUC': st.column_config.NumberColumn(format='%.3f')})
st.caption('AUC: gol olan şutu olmayandan ayırma başarısı (0,5 rastgele, 1 kusursuz). Log kaybı ve Brier: tahmin '
           f"hatası, düşük olan iyi. Toplam xG, gerçekleşen {number(evaluation['gol'])} gole yakın olmalı.")

left, right = st.columns(2, gap='large')
with left:
    st.markdown('**Verdiği olasılık tutuyor mu?**')
    grafik.show(grafik.calibration(evaluation['kalibrasyon']))
with right:
    names = {
        'distance': 'Mesafe', 'log_distance': 'Mesafe (logaritma)', 'angle': 'Kaleyi görme açısı', 'header': 'Kafa vuruşu',
        'under_pressure': 'Baskı altında', 'first_time': 'Tek vuruş', 'volley': 'Vole', 'one_on_one': 'Kaleciyle karşı karşıya',
        'free_kick': 'Serbest vuruş', 'counter': 'Kontra atak', 'defenders_in_line': 'Şut yolundaki savunmacı',
        'defenders_near': '3 birim içindeki savunmacı', 'keeper_to_goal': 'Kalecinin kaleye uzaklığı',
        'keeper_to_shot': 'Kalecinin şuta uzaklığı', 'keeper_in_line': 'Kaleci şut yolunda',
    }
    weights = pd.Series(model['standardized']).drop(['distance', 'log_distance']).sort_values(key=abs, ascending=False)
    st.markdown('**Neye bakıyor?**')
    grafik.show(grafik.bars([names[c] for c in weights.index], weights.to_numpy(), 'Etki (sağ: gol olasılığını artırır)', height=380))
st.caption('Mesafe grafikte yok: model onu iki ayrı biçimde kullandığı için tek bir çubuk yanıltıcı olur.')

by_tournament = pd.DataFrame(evaluation['turnuvalar']).T
by_tournament.index = [COMPETITIONS[k]['ad'] for k in by_tournament.index]
st.markdown('**Turnuva turnuva**')
st.dataframe(by_tournament.rename(columns={'sut': 'Şut', 'gol': 'Gol', 'auc': 'AUC', 'log_loss': 'Log kaybı',
                                           'brier': 'Brier', 'toplam_xg': 'Toplam xG'}),
             column_config={'Şut': st.column_config.NumberColumn(format='%.0f'), 'Gol': st.column_config.NumberColumn(format='%.0f')})
st.write(f"Penaltılara sabit {number(model['penalty_rate'], 2)} xG verilir; bu, aynı turnuvalardaki {model['penalty_count']} "
         'penaltının gol olma oranıdır.')

st.subheader('Beklenen tehdit (xT)')
st.write('Sahanın her bölgesine, topa orada sahip olmanın birkaç hareket içinde gole dönüşme olasılığı verilir. Oyuncunun xT’si, '
         'başarılı pas ve top sürmelerle topu daha değerli bölgeye taşıyarak kattığı toplamdır.')
grafik.show(grafik.threat_grid(xt.load_grid()))

st.subheader('Diğer tanımlar')
st.markdown('''
- **Maç puanı:** 6’dan başlar. Gol +0,9; asist +0,7; diğer kilit pas +0,25; kazanılan müdahale ve pas arası +0,15; top kaybı −0,1. Kalecide kurtarış +0,2 ve önlenen her gol +0,8. Ağırlıklar uygulamanın kendi seçimidir, bir veriye göre ayarlanmadı.
- **Turnuva puanı:** Maç puanlarının, oynanan dakikayla ağırlıklı ortalaması.
- **xA:** Oyuncunun pasıyla atılan şutların xG toplamı.
- **Önlenen gol:** Kaleyi bulan şutlardan beklenen gol eksi yenen gol. Açık veride şutun kalenin neresine gittiğini kullanan bir değer olmadığı için şutun xG’sinden hesaplanır.
- **İlerletici pas ve top sürme:** Topu, kaleye kalan uzaklığın en az dörtte biri kadar yaklaştıran başarılı hareket.
- **PPDA:** Rakibin kendi yarı sahası ve çevresinde (kendi %60’ı) yaptığı pasın, aynı alandaki müdahale, pas arası ve faullere oranı. Düşük değer daha yoğun pres demektir.
- **Yüzdelik:** Aynı mevkide en az 180 dakika oynayanlar içindeki sıra. 100 en iyi.
- **Benzerlik:** Mevkiye göre standartlaştırılmış 90 dakikalık değerler arasındaki kosinüs benzerliği.
''')
st.caption('Bir turnuvada oyuncu en fazla yedi maç oynar; 90 dakikalık değerler az maçta büyük oynar.')
