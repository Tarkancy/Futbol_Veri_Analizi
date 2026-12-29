"""Turnuva, takım ve mevki tanımları."""

COMPETITIONS = {
    'dk2022': {
        'ad': 'Dünya Kupası 2022', 'kisa': 'DK 2022', 'comp_id': 43, 'season_id': 106,
        'yer': 'Katar', 'tarih': '20 Kasım – 18 Aralık 2022',
        'ozet': 'Arjantin finalde Fransa’yı penaltılarla geçti.',
    },
    'dk2018': {
        'ad': 'Dünya Kupası 2018', 'kisa': 'DK 2018', 'comp_id': 43, 'season_id': 3,
        'yer': 'Rusya', 'tarih': '14 Haziran – 15 Temmuz 2018',
        'ozet': 'Fransa finalde Hırvatistan’ı 4-2 yendi.',
        # Bu turnuvada kurtarılan şutların bitiş yeri zaten kale düzlemine göre yazılmış
        'bitis_kale_cizgisinde': True,
    },
    'euro2024': {
        'ad': 'EURO 2024', 'kisa': 'EURO 2024', 'comp_id': 55, 'season_id': 282,
        'yer': 'Almanya', 'tarih': '14 Haziran – 14 Temmuz 2024',
        'ozet': 'İspanya finalde İngiltere’yi 2-1 yendi.',
    },
    'euro2020': {
        'ad': 'EURO 2020', 'kisa': 'EURO 2020', 'comp_id': 55, 'season_id': 43,
        'yer': '11 Avrupa şehri', 'tarih': '11 Haziran – 11 Temmuz 2021',
        'ozet': 'İtalya finalde İngiltere’yi penaltılarla geçti.',
    },
    'copa2024': {
        'ad': 'Copa América 2024', 'kisa': 'Copa 2024', 'comp_id': 223, 'season_id': 282,
        'yer': 'ABD', 'tarih': '20 Haziran – 14 Temmuz 2024',
        'ozet': 'Arjantin finalde Kolombiya’yı 1-0 yendi.',
    },
}

CHRONOLOGICAL = ['dk2018', 'euro2020', 'dk2022', 'euro2024', 'copa2024']

# StatsBomb adı: (Türkçe ad, flagcdn kodu)
TEAMS = {
    'Albania': ('Arnavutluk', 'al'), 'Argentina': ('Arjantin', 'ar'),
    'Australia': ('Avustralya', 'au'), 'Austria': ('Avusturya', 'at'),
    'Belgium': ('Belçika', 'be'), 'Bolivia': ('Bolivya', 'bo'),
    'Brazil': ('Brezilya', 'br'), 'Cameroon': ('Kamerun', 'cm'),
    'Canada': ('Kanada', 'ca'), 'Chile': ('Şili', 'cl'),
    'Colombia': ('Kolombiya', 'co'), 'Costa Rica': ('Kosta Rika', 'cr'),
    'Croatia': ('Hırvatistan', 'hr'), 'Czech Republic': ('Çekya', 'cz'),
    'Denmark': ('Danimarka', 'dk'), 'Ecuador': ('Ekvador', 'ec'),
    'Egypt': ('Mısır', 'eg'), 'England': ('İngiltere', 'gb-eng'),
    'Finland': ('Finlandiya', 'fi'), 'France': ('Fransa', 'fr'),
    'Georgia': ('Gürcistan', 'ge'), 'Germany': ('Almanya', 'de'),
    'Ghana': ('Gana', 'gh'), 'Hungary': ('Macaristan', 'hu'),
    'Iceland': ('İzlanda', 'is'), 'Iran': ('İran', 'ir'),
    'Italy': ('İtalya', 'it'), 'Jamaica': ('Jamaika', 'jm'),
    'Japan': ('Japonya', 'jp'), 'Mexico': ('Meksika', 'mx'),
    'Morocco': ('Fas', 'ma'), 'Netherlands': ('Hollanda', 'nl'),
    'Nigeria': ('Nijerya', 'ng'), 'North Macedonia': ('Kuzey Makedonya', 'mk'),
    'Panama': ('Panama', 'pa'), 'Paraguay': ('Paraguay', 'py'),
    'Peru': ('Peru', 'pe'), 'Poland': ('Polonya', 'pl'),
    'Portugal': ('Portekiz', 'pt'), 'Qatar': ('Katar', 'qa'),
    'Romania': ('Romanya', 'ro'), 'Russia': ('Rusya', 'ru'),
    'Saudi Arabia': ('Suudi Arabistan', 'sa'), 'Scotland': ('İskoçya', 'gb-sct'),
    'Senegal': ('Senegal', 'sn'), 'Serbia': ('Sırbistan', 'rs'),
    'Slovakia': ('Slovakya', 'sk'), 'Slovenia': ('Slovenya', 'si'),
    'South Korea': ('Güney Kore', 'kr'), 'Spain': ('İspanya', 'es'),
    'Sweden': ('İsveç', 'se'), 'Switzerland': ('İsviçre', 'ch'),
    'Tunisia': ('Tunus', 'tn'), 'Turkey': ('Türkiye', 'tr'),
    'Ukraine': ('Ukrayna', 'ua'), 'United States': ('ABD', 'us'),
    'Uruguay': ('Uruguay', 'uy'), 'Venezuela': ('Venezuela', 've'),
    'Wales': ('Galler', 'gb-wls'),
}
FLAG_CODES = {tr: code for tr, code in TEAMS.values()}

STAGES = {
    'Group Stage': 'Grup aşaması', 'Round of 16': 'Son 16',
    'Quarter-finals': 'Çeyrek final', 'Semi-finals': 'Yarı final',
    '3rd Place Final': 'Üçüncülük maçı', 'Final': 'Final',
}

POSITION_NAMES = {
    'GK': 'Kaleci', 'CB': 'Stoper', 'FB': 'Bek', 'MID': 'Orta saha',
    'WG': 'Kanat / 10 numara', 'ST': 'Santrfor',
}

# Dizilişte takımın kendi yarı sahasındaki yeri (x: kaleden uzaklık, y: sağdan sola)
FORMATION_SPOTS = {
    'Goalkeeper': (5, 40),
    'Right Back': (22, 68), 'Right Center Back': (18, 52), 'Center Back': (17, 40),
    'Left Center Back': (18, 28), 'Left Back': (22, 12),
    'Right Wing Back': (29, 71), 'Left Wing Back': (29, 9),
    'Right Defensive Midfield': (31, 52), 'Center Defensive Midfield': (30, 40),
    'Left Defensive Midfield': (31, 28),
    'Right Midfield': (41, 67), 'Right Center Midfield': (39, 53), 'Center Midfield': (39, 40),
    'Left Center Midfield': (39, 27), 'Left Midfield': (41, 13),
    'Right Attacking Midfield': (47, 56), 'Center Attacking Midfield': (47, 40),
    'Left Attacking Midfield': (47, 24),
    'Right Wing': (51, 66), 'Left Wing': (51, 14), 'Secondary Striker': (50, 40),
    'Center Forward': (56, 40), 'Right Center Forward': (56, 52), 'Left Center Forward': (56, 28),
}


def team_tr(name):
    return TEAMS.get(name, (name, None))[0]


def flag_url(team):
    """Türkçe takım adından bayrak adresi; tanınmayan takımda None."""
    code = FLAG_CODES.get(team)
    return f'https://flagcdn.com/w80/{code}.png' if code else None


def position_group(position):
    """StatsBomb mevkisini kıyas grubuna çevirir."""
    p = (position or '').lower()
    if 'goalkeeper' in p:
        return 'GK'
    if 'center back' in p:
        return 'CB'
    if 'back' in p:
        return 'FB'
    if 'forward' in p or 'striker' in p:
        return 'ST'
    if 'wing' in p or 'attacking' in p or p in ('right midfield', 'left midfield'):
        return 'WG'
    return 'MID'
