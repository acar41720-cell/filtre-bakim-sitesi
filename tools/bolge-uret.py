#!/usr/bin/env python3
# İstanbul ilçe ve mahalle sayfalarını üretir. Çalıştır: python3 tools/bolge-uret.py
# Veri: tools/istanbul-mahalleler.json (turkey-neighbourhoods npm paketi, il kodu 34)
import json, os, re, hashlib, html, datetime
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://filtrebakimveonarim.com'
TEL, TEL_LINK = '0850 307 88 34', 'tel:08503078834'
FORM = 'https://formsubmit.co/de685ffa2ce98a910329b1fe1a10a7a1'
BUGUN = datetime.date.today().isoformat()
VERI = json.load(open(os.path.join(KOK, 'tools', 'istanbul-mahalleler.json'), encoding='utf-8'))

ANADOLU = {'Adalar','Ataşehir','Beykoz','Çekmeköy','Kadıköy','Kartal','Maltepe','Pendik','Sancaktepe','Sultanbeyli','Şile','Tuzla','Ümraniye','Üsküdar'}
KOMSU = {
 'Adalar':['Kartal','Maltepe','Pendik'], 'Arnavutköy':['Başakşehir','Eyüpsultan','Çatalca','Esenyurt','Sultangazi'],
 'Ataşehir':['Kadıköy','Maltepe','Ümraniye','Sancaktepe','Üsküdar'], 'Avcılar':['Küçükçekmece','Esenyurt','Beylikdüzü','Başakşehir'],
 'Bağcılar':['Bahçelievler','Güngören','Esenler','Küçükçekmece','Başakşehir'], 'Bahçelievler':['Bağcılar','Bakırköy','Güngören','Küçükçekmece'],
 'Bakırköy':['Bahçelievler','Zeytinburnu','Güngören','Küçükçekmece'], 'Başakşehir':['Bağcılar','Küçükçekmece','Esenler','Sultangazi','Arnavutköy','Avcılar','Esenyurt'],
 'Bayrampaşa':['Esenler','Gaziosmanpaşa','Eyüpsultan','Zeytinburnu','Fatih','Güngören'], 'Beşiktaş':['Şişli','Beyoğlu','Sarıyer','Kağıthane'],
 'Beykoz':['Üsküdar','Ümraniye','Çekmeköy','Şile'], 'Beylikdüzü':['Büyükçekmece','Esenyurt','Avcılar'],
 'Beyoğlu':['Şişli','Beşiktaş','Fatih','Kağıthane','Eyüpsultan'], 'Büyükçekmece':['Beylikdüzü','Esenyurt','Çatalca','Silivri'],
 'Çatalca':['Silivri','Büyükçekmece','Arnavutköy','Esenyurt'], 'Çekmeköy':['Ümraniye','Sancaktepe','Beykoz','Şile'],
 'Esenler':['Bağcılar','Bayrampaşa','Güngören','Gaziosmanpaşa','Başakşehir','Sultangazi'], 'Esenyurt':['Avcılar','Beylikdüzü','Büyükçekmece','Başakşehir','Arnavutköy'],
 'Eyüpsultan':['Gaziosmanpaşa','Bayrampaşa','Kağıthane','Sarıyer','Sultangazi','Arnavutköy','Fatih','Beyoğlu'], 'Fatih':['Beyoğlu','Zeytinburnu','Bayrampaşa','Eyüpsultan'],
 'Gaziosmanpaşa':['Eyüpsultan','Sultangazi','Bayrampaşa','Esenler'], 'Güngören':['Bağcılar','Bahçelievler','Esenler','Bayrampaşa','Zeytinburnu','Bakırköy'],
 'Kadıköy':['Üsküdar','Ataşehir','Maltepe'], 'Kağıthane':['Şişli','Beşiktaş','Sarıyer','Eyüpsultan','Beyoğlu'],
 'Kartal':['Maltepe','Pendik','Sancaktepe','Sultanbeyli','Adalar'], 'Küçükçekmece':['Avcılar','Bağcılar','Bahçelievler','Bakırköy','Başakşehir'],
 'Maltepe':['Kadıköy','Ataşehir','Kartal','Sancaktepe','Adalar'], 'Pendik':['Kartal','Tuzla','Sultanbeyli','Sancaktepe','Adalar'],
 'Sancaktepe':['Ümraniye','Ataşehir','Maltepe','Kartal','Sultanbeyli','Çekmeköy','Pendik'], 'Sarıyer':['Beşiktaş','Kağıthane','Eyüpsultan','Şişli'],
 'Silivri':['Çatalca','Büyükçekmece'], 'Sultanbeyli':['Sancaktepe','Kartal','Pendik'], 'Sultangazi':['Gaziosmanpaşa','Eyüpsultan','Esenler','Başakşehir','Arnavutköy'],
 'Şile':['Beykoz','Çekmeköy'], 'Şişli':['Beşiktaş','Beyoğlu','Kağıthane','Sarıyer','Eyüpsultan'], 'Tuzla':['Pendik','Sultanbeyli'],
 'Ümraniye':['Üsküdar','Ataşehir','Sancaktepe','Çekmeköy','Beykoz'], 'Üsküdar':['Kadıköy','Ataşehir','Ümraniye','Beykoz'],
 'Zeytinburnu':['Fatih','Bakırköy','Güngören','Bayrampaşa'],
}

def slug(s):
    s = s.replace('İ','i').replace('I','ı').lower()
    for a,b in (('ç','c'),('ğ','g'),('ı','i'),('ö','o'),('ş','s'),('ü','u'),('â','a'),('î','i'),('û','u')): s = s.replace(a,b)
    return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',s)).strip('-')

def mah_ad(m):
    m = re.sub(r'\s+',' ',m).strip()
    if m.startswith('Kumköy Mah (kilyos'): return 'Kumköy (Kilyos) Mahallesi'
    return re.sub(r' Mah$',' Mahallesi',m)

SESLI = 'aeıioöuüAEIİOÖUÜ'
def bulunma(ad):  # Pendik'te, Kadıköy'de, Şile'de
    son = [c for c in ad if c in SESLI][-1].lower()
    u = 'e' if son in 'eiöü' else 'a'
    s = 't' if ad[-1].lower() in 'fstkçşhp' else 'd'
    return ad + "'" + s + u

def sec(anahtar, liste):
    return liste[int(hashlib.md5(anahtar.encode()).hexdigest(),16) % len(liste)]

e = html.escape
IKON = '<svg viewBox="0 0 24 24" fill="none" stroke-width="2.5"><path d="M20 6L9 17l-5-5"/></svg>'

# Ortak üst/alt kısım mevcut sayfadan alınır (site ile birebir aynı görünsün)
kaynak = open(os.path.join(KOK,'filtre-degisimi.html'),encoding='utf-8').read()
def mutlak(s):
    s = re.sub(r'href="(?!https?:|tel:|mailto:|#|/)([^"]+)"', r'href="/\1"', s)
    s = re.sub(r'src="(?!https?:|/)([^"]+)"', r'src="/\1"', s)
    return s
UST = mutlak(re.search(r'<header>.*?</header>', kaynak, re.S).group(0)).replace(' class="active"','')
ALT = mutlak(re.search(r'<footer>.*</html>', kaynak, re.S).group(0))

def sayfa(baslik, aciklama, yol, h1, crumbs, govde, ldjson, gorsel):
    url = SITE + yol
    cr = '<span>/</span>'.join((f'<a href="{u}">{e(a)}</a>' if u else f'<span>{e(a)}</span>') for a,u in crumbs)
    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(baslik)}</title>
<meta name="description" content="{e(aciklama)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#0B2A3D">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:site_name" content="Filtre Bakım ve Onarım Servisi">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/logo-512.png">
<script type="application/ld+json">
{json.dumps(ldjson, ensure_ascii=False, indent=1)}
</script>
<link rel="stylesheet" href="/style.css">
</head>
<body>

{UST}

<section class="page-banner">
  <div class="banner-bg-slides">
    <img src="/assets/ai/{gorsel[0]}" class="active" alt="{e(h1)}">
    <img src="/assets/ai/{gorsel[1]}" alt="{e(h1)}">
  </div>
  <div class="banner-overlay"></div>
  <div class="container">
    <h1>{e(h1)}</h1>
    <div class="crumb">{cr}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="rich-content">
{govde}
    </div>
  </div>
</section>

{ALT}'''

def ld(ad_hizmet, aciklama, yol, alan, crumbs, sss):
    g = [{"@type":"Service","name":ad_hizmet,"description":aciklama,"serviceType":"Su Arıtma Bakım, Filtre Değişimi ve Onarım","url":SITE+yol,
          "areaServed":{"@type":"Place","name":alan},
          "provider":{"@type":"Organization","name":"Filtre Bakım ve Onarım Servisi","url":SITE+"/","telephone":"+90-850-307-88-34"}},
         {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":a,"item":SITE+(u or yol)} for i,(a,u) in enumerate(crumbs)]}]
    if sss: g.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":c}} for q,c in sss]})
    return {"@context":"https://schema.org","@graph":g}

def hizmet_listesi(yer):
    return f'''      <h3>{e(yer)} verdiğimiz hizmetler</h3>
      <ul class="svc-list">
        <li>{IKON}<span><a href="/filtre-degisimi" class="card-link"><strong>Filtre değişimi</strong></a> – ön filtre, karbon filtre ve membran değişimi</span></li>
        <li>{IKON}<span><a href="/su-aritma-bakimi" class="card-link"><strong>Periyodik bakım</strong></a> – basınç, akış, tank ve hijyen kontrolü</span></li>
        <li>{IKON}<span><a href="/cihaz-montaji" class="card-link"><strong>Cihaz montajı</strong></a> – tezgah altı ve tezgah üstü kurulum, taşınma montajı</span></li>
        <li>{IKON}<span><a href="/ariza-onarim" class="card-link"><strong>Arıza ve onarım</strong></a> – su gelmemesi, sızıntı, pompa ve tank sorunları</span></li>
      </ul>'''

def adimlar():
    return '''      <h3>Servis nasıl işler?</h3>
      <ol class="svc-steps">
        <li><strong>Randevu</strong><span>Bizi arayın ya da aşağıdaki formu doldurun, size uygun gün ve saati birlikte belirleyelim.</span></li>
        <li><strong>Yerinde kontrol</strong><span>Teknisyenimiz adresinize gelir, cihazı inceler ve yapılacak işlemi size anlatır.</span></li>
        <li><strong>Servis</strong><span>Onayınızla işlemi tamamlar, cihazı test ederek teslim ederiz.</span></li>
        <li><strong>Takip</strong><span>Bir sonraki bakım ve filtre değişim zamanını kayda alır, zamanı geldiğinde hatırlatırız.</span></li>
      </ol>'''

def form(ilce, mah, sayfa_adi):
    gizli = f'<input type="hidden" name="mahalle" value="{e(mah)}">' if mah else ''
    return f'''      <h3 id="randevu">Randevu talebi oluşturun</h3>
      <form class="form form-rect" action="{FORM}" method="POST">
        <input type="hidden" name="_subject" value="Yeni Randevu Talebi - Filtre Bakım ve Onarım ({e(sayfa_adi)})">
        <input type="hidden" name="_template" value="table">
        <input type="hidden" name="_captcha" value="false">
        <input type="hidden" name="_next" value="{SITE}/tesekkurler">
        <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
        <input type="hidden" name="il" value="İstanbul">{gizli}
        <label>Ad Soyad</label>
        <input type="text" name="ad_soyad" placeholder="Adınız Soyadınız" required>
        <label>Telefon</label>
        <input type="tel" name="telefon" placeholder="05XX XXX XX XX" inputmode="tel" pattern="[0-9 ()+\\-]{{10,17}}" title="Lütfen geçerli bir telefon numarası girin (örn. 0532 123 45 67)" required>
        <label>İlçe</label>
        <input type="text" name="ilce" value="{e(ilce)}" required>
        <label>Mesajınız</label>
        <textarea name="mesaj" placeholder="Talebinizi kısaca yazın"></textarea>
        <label class="kvkk-row">
          <input type="checkbox" required style="width:auto;">
          <span><a href="/kvkk" style="color:var(--teal);font-weight:600;">KVKK Aydınlatma Metni</a>'ni okudum ve bilgilendirildim.</span>
        </label>
        <button type="submit" class="btn btn-primary" style="justify-content:center;">Randevu Talebi Gönder</button>
      </form>'''

def cta():
    return f'''      <div class="svc-cta">
        <a href="{TEL_LINK}" class="btn btn-primary">Hemen Ara: {TEL}</a>
        <a href="#randevu" class="btn btn-outline">Randevu Oluştur</a>
      </div>'''

GORSELLER = ['servis-1-klasor-kontrol.jpg','servis-2-mavi-led-tezgah.jpg','servis-4-filtre-degisim.jpg','servis-5-basinc-olcum.jpg','servis-6-duvar-montaj.jpg','servis-7-vana-baglanti.jpg','servis-8-ada-tezgah.jpg']
def gorsel(k):
    i = int(hashlib.md5(k.encode()).hexdigest(),16) % len(GORSELLER)
    return GORSELLER[i], GORSELLER[(i+3) % len(GORSELLER)]

ilce_yol = lambda i: f'/istanbul/{slug(i)}-su-aritma'
mah_yol = lambda i,m: f'/istanbul/{slug(i)}/{slug(mah_ad(m))}-su-aritma'
yazilan, sitemap = 0, []

def yaz(yol, icerik):
    global yazilan
    p = os.path.join(KOK, yol.lstrip('/') + '.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p,'w',encoding='utf-8').write(icerik); yazilan += 1; sitemap.append(yol)

# ---------- İstanbul ana sayfası ----------
def istanbul_sayfasi():
    yol = '/istanbul'
    blok = []
    for yaka, ad in ((ANADOLU,'Anadolu Yakası'),(None,'Avrupa Yakası')):
        ilceler = sorted([i for i in VERI if (i in ANADOLU) == (yaka is not None)], key=lambda x: slug(x))
        linkler = '\n'.join(f'        <a href="{ilce_yol(i)}">{e(i)} →</a>' for i in ilceler)
        blok.append(f'      <h3>{ad}</h3>\n      <div class="svc-others">\n{linkler}\n      </div>')
    aciklama = 'İstanbul\'un 39 ilçesinde ev tipi su arıtma cihazı filtre değişimi, periyodik bakım, montaj ve arıza onarımı. Randevu: ' + TEL + '.'
    govde = f'''      <p>İstanbul'un Anadolu ve Avrupa yakasındaki 39 ilçede, ev tipi su arıtma cihazları için filtre değişimi, periyodik bakım, montaj ve arıza onarımı hizmeti veriyoruz. Aşağıdan ilçenizi seçerek o bölgedeki mahallelerimizi görebilir ve randevu talebi oluşturabilirsiniz.</p>
{cta()}
''' + '\n'.join(blok) + f'''
{hizmet_listesi("İstanbul genelinde")}
{adimlar()}
{form('', '', 'İstanbul')}'''
    crumbs = [('Ana Sayfa','/'),('İstanbul Hizmet Bölgeleri',None)]
    yaz(yol, sayfa('İstanbul Su Arıtma Servisi – 39 İlçe | Filtre Bakım ve Onarım Servisi', aciklama, yol, 'İstanbul Su Arıtma Servisi', crumbs, govde,
        ld('İstanbul Su Arıtma Servisi', aciklama, yol, 'İstanbul', crumbs, None), gorsel('istanbul')))

# ---------- İlçe sayfaları ----------
GIRIS_ILCE = [
 '{ilce} genelinde ev tipi su arıtma cihazı kullanan müşterilerimize filtre değişimi, periyodik bakım, montaj ve arıza onarımı hizmeti veriyoruz. Teknisyenimiz randevu saatinde adresinize gelir, cihazınızı yerinde kontrol eder.',
 '{loc} su arıtma cihazınızın filtre değişimi, bakımı ya da arızası için randevulu servis hizmeti sunuyoruz. {ilce} içindeki tüm mahallelere randevu planlıyoruz.',
 '{ilce} ilçesinde su arıtma cihazınızın verimli ve sağlıklı çalışması için düzenli filtre değişimi ve bakım hizmeti veriyoruz. Arıza durumunda da teknisyenimiz adresinize gelerek sorunu yerinde tespit eder.',
]
def ilce_sayfasi(ilce, mahalleler):
    yol, loc = ilce_yol(ilce), bulunma(ilce)
    yaka = 'Anadolu Yakası' if ilce in ANADOLU else 'Avrupa Yakası'
    ms = sorted(mahalleler, key=lambda m: slug(m))
    mlink = '\n'.join(f'        <a href="{mah_yol(ilce,m)}">{e(mah_ad(m))}</a>' for m in ms)
    komsu = '\n'.join(f'        <a href="{ilce_yol(k)}">{e(k)} Su Arıtma Servisi →</a>' for k in KOMSU.get(ilce,[]) if k in VERI)
    giris = sec(ilce, GIRIS_ILCE).format(ilce=ilce, loc=loc)
    sss = [(f"{loc} hangi mahallelere hizmet veriyorsunuz?", f"{ilce} ilçesindeki {len(ms)} mahallenin tamamına randevulu servis veriyoruz. Mahallenizi bu sayfadaki listeden seçebilirsiniz."),
           (f"{loc} filtre değişimi için nasıl randevu alırım?", f"Bizi {TEL} numarasından arayabilir ya da bu sayfadaki formu doldurabilirsiniz. Ekibimiz size dönüş yaparak uygun gün ve saati belirler."),
           ("Her marka su arıtma cihazına bakıyor musunuz?", "Ev tipi su arıtma cihazlarının yaygın modellerinde bakım, filtre değişimi ve onarım yapıyoruz. Cihazınızın markasını ve modelini randevu sırasında belirtmeniz yeterli.")]
    sss_html = '\n'.join(f'        <details><summary>{e(q)}</summary><p>{e(c)}</p></details>' for q,c in sss)
    aciklama = f'{loc} su arıtma filtre değişimi, bakım, montaj ve arıza onarımı. {ilce} ({yaka}) {len(ms)} mahallede randevulu servis. Hemen arayın: {TEL}.'
    govde = f'''      <p>{e(giris)}</p>
      <p>{e(ilce)}, İstanbul'un {yaka} ilçelerinden biridir. Bu sayfada {e(bulunma(ilce))} hizmet verdiğimiz {len(ms)} mahallenin listesini bulabilir, kendi mahallenize ait sayfadan randevu talebi oluşturabilirsiniz.</p>
{cta()}
{hizmet_listesi(loc)}
      <h3>{e(ilce)} mahalleleri</h3>
      <div class="svc-others">
{mlink}
      </div>
{adimlar()}
      <h3>Sıkça sorulan sorular</h3>
      <div class="svc-faq">
{sss_html}
      </div>
      <h3>Yakın ilçeler</h3>
      <div class="svc-others">
{komsu}
        <a href="/istanbul">Tüm İstanbul ilçeleri →</a>
      </div>
{form(ilce, '', ilce)}'''
    crumbs = [('Ana Sayfa','/'),('İstanbul','/istanbul'),(f'{ilce} Su Arıtma Servisi',None)]
    yaz(yol, sayfa(f'{ilce} Su Arıtma Servisi – Filtre Değişimi ve Bakım | Filtre Bakım ve Onarım Servisi', aciklama, yol,
        f'{ilce} Su Arıtma Servisi', crumbs, govde, ld(f'{ilce} Su Arıtma Servisi', aciklama, yol, f'{ilce}, İstanbul', crumbs, sss), gorsel(ilce)))

# ---------- Mahalle sayfaları ----------
GIRIS_MAH = [
 '{mah} ({ilce}) adresinizdeki su arıtma cihazı için filtre değişimi, periyodik bakım, montaj ve arıza onarımı hizmeti veriyoruz. Randevu saatinde teknisyenimiz adresinize gelir, cihazınızı yerinde kontrol eder.',
 '{ilce} {mah} sakinlerine ev tipi su arıtma cihazlarında randevulu servis hizmeti sunuyoruz. Filtrelerin değişim zamanı geldiyse, suyun tadı değiştiyse ya da cihaz arıza veriyorsa bizi arayabilirsiniz.',
 '{mahloc} su arıtma cihazınızın sağlıklı ve verimli çalışması için düzenli filtre değişimi ve bakım şarttır. Teknisyenimiz cihazınızı kontrol eder, zamanı gelen filtreleri değiştirir ve cihazı test ederek teslim eder.',
 '{mahloc} kullandığınız su arıtma cihazının filtre değişimi, bakımı veya arızası için tek yapmanız gereken bizi aramak ya da formu doldurmak. Size uygun gün ve saati birlikte belirliyoruz.',
]
SSS_MAH = [
 [('{mahloc} filtre değişimi yapıyor musunuz?', 'Evet. {ilce} {mah} adresinize randevulu olarak gelip su arıtma cihazınızın filtrelerini yerinde değiştiriyoruz.'),
  ('Randevu için ne yapmalıyım?', 'Bizi {tel} numarasından arayabilir ya da bu sayfadaki formu doldurabilirsiniz. Ekibimiz size dönüş yaparak uygun gün ve saati belirler.')],
 [('{mahloc} su arıtma cihazı montajı yapılıyor mu?', 'Evet. Yeni aldığınız ya da taşınırken söktürdüğünüz cihazın {mah} adresinizde kurulumunu yapıyoruz.'),
  ('Onarıma başlamadan fiyat söylüyor musunuz?', 'Evet. Teknisyenimiz arızayı tespit ettikten sonra yapılacak işlemi ve ücretini size söyler. İşlem ancak onayınızla yapılır.')],
 [('{mahloc} arızalı su arıtma cihazına bakıyor musunuz?', 'Evet. Su gelmemesi, sızıntı, pompanın durmadan çalışması gibi arızalarda teknisyenimiz {mah} adresinize gelerek sorunu yerinde tespit eder.'),
  ('Bakım için evde bulunmam gerekiyor mu?', 'Evet, teknisyenimizin cihaza ulaşabilmesi için randevu saatinde adreste birinin bulunması gerekir.')],
]
def mahalle_sayfasi(ilce, mahalleler, m):
    yol, mah = mah_yol(ilce, m), mah_ad(m)
    mahloc = mah + "'nde"
    ms = sorted(mahalleler, key=lambda x: slug(x)); i = ms.index(m)
    diger = [ms[(i+k) % len(ms)] for k in range(1, min(len(ms), 13))]
    dlink = '\n'.join(f'        <a href="{mah_yol(ilce,x)}">{e(mah_ad(x))}</a>' for x in diger)
    v = dict(ilce=ilce, mah=mah, mahloc=mahloc, tel=TEL)
    giris = sec(ilce+m, GIRIS_MAH).format(**v)
    sss = [(q.format(**v), c.format(**v)) for q,c in sec(m+ilce+'s', SSS_MAH)]
    sss_html = '\n'.join(f'        <details><summary>{e(q)}</summary><p>{e(c)}</p></details>' for q,c in sss)
    aciklama = f'{ilce} {mah} su arıtma filtre değişimi, bakım, montaj ve arıza onarımı. Randevulu servis, hemen arayın: {TEL}.'
    govde = f'''      <p>{e(giris)}</p>
{cta()}
{hizmet_listesi(mahloc)}
{adimlar()}
      <h3>Sıkça sorulan sorular</h3>
      <div class="svc-faq">
{sss_html}
      </div>
      <h3>{e(ilce)} ilçesindeki diğer mahalleler</h3>
      <div class="svc-others">
{dlink}
        <a href="{ilce_yol(ilce)}">Tüm {e(ilce)} mahalleleri →</a>
      </div>
{form(ilce, mah, ilce + ' / ' + mah)}'''
    crumbs = [('Ana Sayfa','/'),('İstanbul','/istanbul'),(ilce, ilce_yol(ilce)),(mah,None)]
    yaz(yol, sayfa(f'{mah} Su Arıtma Servisi, {ilce} – Filtre Değişimi | Filtre Bakım ve Onarım Servisi', aciklama, yol,
        f'{mah} Su Arıtma Servisi', crumbs, govde, ld(f'{ilce} {mah} Su Arıtma Servisi', aciklama, yol, f'{mah}, {ilce}, İstanbul', crumbs, sss), gorsel(ilce+m)))

istanbul_sayfasi()
for ilce, ms in VERI.items():
    ilce_sayfasi(ilce, ms)
    for m in ms: mahalle_sayfasi(ilce, ms, m)

# ---------- sitemap: mevcut sayfalar korunur, bölge sayfaları eklenir ----------
sm = os.path.join(KOK,'sitemap.xml'); s = open(sm,encoding='utf-8').read()
s = re.sub(r'\s*<!-- BOLGELER -->.*?<!-- /BOLGELER -->', '', s, flags=re.S)
ek = '\n  <!-- BOLGELER -->\n' + '\n'.join(f'  <url><loc>{SITE}{y}</loc><lastmod>{BUGUN}</lastmod><priority>{"0.8" if y=="/istanbul" else ("0.7" if y.count("/")==2 else "0.5")}</priority></url>' for y in sitemap) + '\n  <!-- /BOLGELER -->'
s = s.replace('</urlset>', ek + '\n</urlset>')
open(sm,'w',encoding='utf-8').write(s)
print('Yazilan sayfa:', yazilan)
