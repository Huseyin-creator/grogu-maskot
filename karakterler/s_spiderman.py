"""Spider-Man: cizimi degismez; yalniz uzaga atis efektleri ve cok soz eklenir."""
from uret import *

M = (60, 55)


def atis(k, q, i=0):
    """Thwip: kol geri, sonra ileri uzanir; bilekten ag cikar (q=0.5)."""
    geri = q < 0.4
    z = q / 0.4 if geri else min(1, (q - 0.4) / 0.2)
    sag = (6 - 8 * z, -10) if geri else (-2 + 27 * z, -10 - 4 * z)
    f, el = figur(k, x=56, goz='kisik', bakis=(2.4, 0), aci=-4 * z if not geri else 3 * z, sag_el=sag, sag_tur='thwip' if not geri else 'yumruk', on=('sag',), sol_el=(-12, -2),
                  sol_ayak=(-7, 17), sag_ayak=(7, 17))
    return f, el


def ag_dokusu(t, m, r, q, kol=10, halka=5, aci0=0.0, yay=1.0, kalin=1):
    """Merkezden isinlar ve sarkan halkalar: klasik orumcek agi."""
    nok = lambda j, rr: (m[0] + rr * q * math.cos(aci0 + j * yay * 2 * math.pi / kol), m[1] + rr * q * math.sin(aci0 + j * yay * 2 * math.pi / kol))
    son = kol + (0 if yay >= 1 else 1)
    for j in range(son):
        t.cizgi(m, nok(j, r), AGG, kalin=kalin + 1)
        t.cizgi(m, nok(j, r), AG, kalin=kalin)
    for h in range(1, halka + 1):
        rr = r * h / halka
        for j in range(kol if yay >= 1 else kol):
            a, b = nok(j, rr), nok(j + 1, rr)
            t.cizgi(a, b, AGG, sarkma=rr * 0.06)
            t.cizgi((a[0], a[1] - 0.5), (b[0], b[1] - 0.5), AG, sarkma=rr * 0.06)


def m_top(i, n):
    """Ag topu: beyaz yumak, arkasinda titreyen lifler."""
    t = Tuval()
    rnd = random.Random(i)
    for j in range(7):
        a = math.pi + rnd.uniform(-0.6, 0.6)
        t.cizgi(M, (M[0] + 22 * math.cos(a), M[1] + 22 * math.sin(a)), AG if j % 2 else AGG)
    daire(t, M, 9, [AGG, '#C9D6EE', '#E2EAF8', AG, '#FFFFFF'], '#7F94BC')
    for j in range(5):
        a = j / 5 * 2 * math.pi + i
        t.cizgi((M[0] + 3 * math.cos(a), M[1] + 3 * math.sin(a)), (M[0] + 8 * math.cos(a + 0.5), M[1] + 8 * math.sin(a + 0.5)), AGG)
    return t


def e_yapisma(i, n):
    """Ag topu carpar, acilir: yapiskan ag lekesi, hafif titrer ve kalir."""
    t = Tuval()
    q = min(1, (i + 1) / 4)
    ag_dokusu(t, M, 40 + 2 * math.sin(i), q, kol=12, halka=5, aci0=0.13)
    daire(t, M, 6 * q, [AGG, '#C9D6EE', '#E2EAF8', AG, '#FFFFFF'], '#7F94BC')
    if i < 4:
        for j in range(8):
            a = j / 8 * 2 * math.pi
            t.koy(M[0] + 50 * q * math.cos(a), M[1] + 50 * q * math.sin(a), '#FFFFFF')
    return t


def e_kose(i, n):
    """Ekran kosesine dev orumcek agi (sag ust kose; sola atilinca aynalanir)."""
    t = Tuval()
    q = min(1, (i + 1) / 6)
    kose = (119, 0)
    ag_dokusu(t, kose, 128, q, kol=7, halka=7, aci0=math.pi / 2, yay=0.25 * 7 / 7, kalin=1)
    if i >= 6:  # agda sallanan minik orumcek
        y = 40 + 4 * math.sin(i)
        t.cizgi((86, 18), (86, y), AG)
        daire(t, (86, y + 3), 3, '#2A1638', '#120A18')
        for s in (-1, 1):
            for d in (0, 2):
                t.cizgi((86, y + 2 + d), (86 + 5 * s, y + d + (1 if d else -1)), '#2A1638')
    return t


def e_bag(i, n):
    """Uzun ag ipi hedefe yapisir: kucuk yildiz ag, ucta titresim."""
    t = Tuval()
    q = min(1, (i + 1) / 3)
    ag_dokusu(t, M, 18, q, kol=8, halka=2)
    if i < 5:
        for r in (24, 30):
            cember(t, M, r * q, '#FFFFFF' if i < 3 else '#FFFFFF88', 0.8)
    return t


def m_ag_ag(i, n):
    """Donen ag agi (net): kare ag, koselerde agirlik."""
    t = Tuval()
    e = Eksen(*M, i / n * 360)
    for u in range(-3, 4):
        cizgi_l(t, e, (u * 6, -18), (u * 6, 18), AG)
        cizgi_l(t, e, (-18, u * 6), (18, u * 6), AG)
    for a, b in ((-18, -18), (18, -18), (18, 18), (-18, 18)):
        daire(t, e.dunya(a, b), 2.4, [AGG, '#C9D6EE', '#E2EAF8', AG, '#FFFFFF'], '#7F94BC')
    return t


def e_tuzak(i, n):
    """Ag agi acilir ve hedefi sarar: kubbe gibi ag, kenarlari yere yapisir."""
    t = Tuval()
    q = min(1, (i + 1) / 5)
    taban = M[1] + 26
    for j in range(9):
        x = M[0] - 40 * q + j * 10 * q
        t.cizgi((M[0], M[1] - 30 * q), (x, taban), AGG, sarkma=-6 * q, kalin=2)
        t.cizgi((M[0], M[1] - 30 * q), (x, taban), AG, sarkma=-6 * q)
    for h in range(1, 5):
        y = M[1] - 30 * q + (taban - M[1] + 30 * q) * h / 5
        w = 40 * q * (h / 5) ** 0.7
        t.cizgi((M[0] - w, y), (M[0] + w, y), AG, sarkma=2)
    for x in (M[0] - 40 * q, M[0] + 40 * q, M[0]):
        daire(t, (x, taban), 2.6 * q, [AGG, '#C9D6EE', '#E2EAF8', AG, '#FFFFFF'])
    return t


def sarkma(k, p, i):
    """Ekranin ustunden ipe asili, bas asagi: el sallar, hafifce salinir. Ip kanvasin tepesinden ayaklara."""
    n = sin(p)
    x = 59.5 + 1.2 * n
    w = 3 * sin(p * 2)
    f, el = figur(k, x=x, y=46, aci=180 - 4 * n, goz='mutlu' if i % 12 < 6 else 'acik', bakis=(0, 1), sol_ayak=(-1.3, 19.5), sag_ayak=(1.3, 19.5), ayak_yon=(1, -1),
                  sag_el=(14 + w, 12), sag_tur='acik', sol_el=(-9, 6), kafa_aci=4 * n)
    t = Tuval()
    ip(t, (59.5, 0), (x, 26))
    return birlestir(t, f)


def sallan(k, p, i=0):
    """Sehir sallanmasi: sag el yukarida agi tutar, dizler karna cekik, govde one egik."""
    n = sin(p)
    f, el = figur(k, x=58, aci=12 + 4 * n, goz='kisik', bakis=(2.4, -1), kafa_aci=-6, sag_el=(13, -44), sag_dirsek=1, on=('sag',), sol_el=(-15, -6 + 2 * n), sol_tur='acik',
                  sol_ayak=(-9, 11 + 2 * n), sag_ayak=(5, 9 - 2 * n), sol_diz=1, sag_diz=1, faz=p)
    return f, el


def durumlar(k):
    return {
        'sallan': (8, 90, True, lambda k, p, i: sallan(k, p, i)[0]),
        'sarkma': (12, 110, True, sarkma),
        'atis': (9, 55, False, lambda k, p, i: atis(k, p, i)[0]),
        'mermi-1': (4, 60, True, lambda k, p, i: m_top(i, 4)),
        'efekt-1': (10, 70, False, lambda k, p, i: e_yapisma(i, 10)),
        'efekt-2': (8, 70, False, lambda k, p, i: e_bag(i, 8)),
        'efekt-3': (12, 80, False, lambda k, p, i: e_kose(i, 12)),
        'mermi-4': (8, 50, True, lambda k, p, i: m_ag_ag(i, 8)),
        'efekt-4': (10, 75, False, lambda k, p, i: e_tuzak(i, 10)),
    }


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round((el[0] + 4) / W, 3), round(el[1] / H, 3)]
    at = dict(poz='atis', birakma=0.3, el=elk)
    agiz = dict(renk='#F4F8FF', ic='#A9BBDC', kalin=1.4, kalis=1.4)
    se = sallan(k, 0.0)[1]['sag']
    return dict(
        sallanEl=[round(se[0] / W, 3), round(se[1] / H, 3)],
        efektler=[
            dict(ad='efekt-1', mermi='mermi-1', mermiBoy=0.3, iz=dict(agiz, kalis=0.5), hiz=1500, yay=0.35, boy=1.5, replik=['Thwip!', 'Ağ topu!', 'Yapıştı mı? Yapıştı!'], **at),
            dict(ad='efekt-2', iz=agiz, hiz=2600, boy=0.9, replik=['Uzun atış!', 'Thwip! Tuttum!', 'Menzil: ekran!'], **at),
            dict(ad='efekt-3', hedef='kose', iz=dict(agiz, kalis=0.6), hiz=2400, boy=2.6, sure=4.4, replik=['Köşeye ağ!', 'Burası artık benim', 'Dekorasyon!'], **at),
            dict(ad='efekt-4', mermi='mermi-4', mermiBoy=0.45, hiz=1100, yay=0.6, boy=1.6, replik=['Ağ tuzağı!', 'Yakaladım!', 'Kaçış yok!'], **at),
            dict(ad='efekt', hedef='yakin', iz=dict(agiz, kalis=0.5), hiz=2000, boy=1.6, replik=['Thwip!', 'Ağ atıldı!'], **at),
        ],
        replik=dict(
            done=['Mahallenin dostu görevde!', 'İş tamam!', 'Ağ gibi ördüm!', 'Bir kötü adam daha az', 'Kolay oldu… sayılır', 'Ödevden zordu ama bitti', 'Bunu Bay Stark\'a anlatmalıyım'],
            question=['Bir sorum var!', 'Hey, bakar mısın?', 'Bunu bilmiyorum, sen söyle', 'Soru! Örümcek hissim cevabı bilmiyor', 'Hangisini seçeyim?'],
            permission=['İznin lazım!', 'Onay verir misin lütfen?', 'Büyük güç, büyük sorumluluk: izin?', 'Bunu yapmadan önce sorayım dedim', 'Evet mi, hayır mı?'],
            tool_failure=['Örümcek hissim uyarmıştı…', 'Tüh, ağ koptu!', 'Bu iyi gitmedi', 'Hop! Tamam, tamam, düzeltirim', 'Ağ kartuşu bitti galiba', 'Ah, yine mi?'],
            auth_success=['Selam komşu!', 'Döndüm!', 'Mahallene hoş geldin', 'Spidey burada!', 'Hazırım!'],
            subagent_running=['Örümcekler iş başında!', 'Küçük yardımcılarım çalışıyor', 'Sekiz bacak, sekiz kat hız', 'Ekip kuruldu!', 'Ağ ağı genişliyor'],
            thinking=['Baş aşağı daha iyi düşünürüm', 'Hmm, bir dakika…', 'Örümcek hissim bir şey diyor…', 'Kafa çalışıyor', 'Bilim zamanı'],
            tiklama=['Hey!', 'Thwip!', 'Selam komşu!', 'Gıdıklanıyorum!', 'Örümcek hissim seni fark etti', 'Kostüm yeni, dikkat!'],
            tutma=['Hop! Ağım nerede?', 'Vuhuu!', 'Uçmayı bilmem ki!', 'Bırakınca ağ atarım', 'Yükseklik sorun değil'],
            efekt=['Thwip!'],
            bosta=['Burası sakin… fazla sakin', 'Kötü adam yok mu bugün?', 'May Hala\'ya kek almalıyım', 'Bir pizza olsa…', 'Ağ kartuşlarım dolu',
                   'Duvara tırmansam mı?', 'Örümcek hissim rahat', 'Kodun iyi görünüyor'],
        ),
    )
