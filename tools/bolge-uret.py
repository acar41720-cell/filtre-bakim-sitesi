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

SV = {  # ikonlar
 'pin':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
 'ok':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'ara':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
 'tel':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.362 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.338 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
 'tik':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg>',
 'filtre':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.85.99 6.57 2.6"/><path d="M21 3v6h-6"/></svg>',
 'bakim':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
 'montaj':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>',
 'ariza':'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 9v4M12 17h.01"/><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/></svg>',
}

def sayfa(baslik, aciklama, yol, h1_html, h1_duz, kicker, lead, stats, crumbs, govde, ldjson, gorsel, ust_ek=''):
    url = SITE + yol
    cr = '<span>/</span>'.join((f'<a href="{u}">{e(a)}</a>' if u else f'<span>{e(a)}</span>') for a,u in crumbs)
    st = ''.join(f'<div class="bg-stat"><b>{e(b)}</b><span>{e(t)}</span></div>' for b,t in stats)
    return f"""<!DOCTYPE html>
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
<link rel="stylesheet" href="/bolge.css">
</head>
<body>

{UST}

<section class="page-banner bg-banner">
  <div class="banner-bg-slides">
    <img src="/assets/ai/{gorsel[0]}" class="active" alt="{e(h1_duz)}">
    <img src="/assets/ai/{gorsel[1]}" alt="{e(h1_duz)}">
  </div>
  <div class="banner-overlay"></div>
  <svg class="hero-rings" viewBox="0 0 200 200" style="right:-100px;top:-70px;width:380px;height:380px;">
    <circle cx="100" cy="100" r="95" fill="none" stroke="#4FE0D4" stroke-opacity="0.14" stroke-width="1.5"/>
    <circle cx="100" cy="100" r="72" fill="none" stroke="#4FE0D4" stroke-opacity="0.2" stroke-width="1.5"/>
  </svg>
  <div class="container">
    <span class="bg-kicker">{SV['pin']}{e(kicker)}</span>
    <h1>{h1_html}</h1>
    <p class="bg-lead">{e(lead)}</p>
    <div class="bg-cta">
      <a href="{TEL_LINK}" class="btn btn-primary">📞 {TEL}</a>
      <a href="#randevu" class="btn btn-ghost">Online Randevu Al</a>
    </div>
    <div class="bg-stats">{st}</div>
    <div class="crumb">{cr}</div>
  </div>
</section>
{ust_ek}
{govde}

{ALT}"""

def ld(ad_hizmet, aciklama, yol, alan, crumbs, sss):
    g = [{"@type":"Service","name":ad_hizmet,"description":aciklama,"serviceType":"Su Arıtma Bakım, Filtre Değişimi ve Onarım","url":SITE+yol,
          "areaServed":{"@type":"Place","name":alan},
          "provider":{"@type":"Organization","name":"Filtre Bakım ve Onarım Servisi","url":SITE+"/","telephone":"+90-850-307-88-34"}},
         {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":a,"item":SITE+(u or yol)} for i,(a,u) in enumerate(crumbs)]}]
    if sss: g.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":c}} for q,c in sss]})
    return {"@context":"https://schema.org","@graph":g}

def hizmetler(baslik, alt):
    kart = lambda ik,u,a,t: f'<a href="{u}" class="service-card"><div class="service-icon">{SV[ik]}</div><h3>{a}</h3><p>{t}</p><span class="more">Detaylı bilgi →</span></a>'
    return f"""<section class="bg-section alt">
  <div class="container">
    <div class="section-head"><span class="kicker">Hizmetlerimiz</span><h2>{e(baslik)}</h2><p>{e(alt)}</p></div>
    <div class="bg-svc">
      {kart('filtre','/filtre-degisimi','Filtre Değişimi','Ön filtre, karbon filtre ve membran değişimi; değişim sonrası akış ve sızdırmazlık testi.')}
      {kart('bakim','/su-aritma-bakimi','Periyodik Bakım','Basınç, akış, tank ve hijyen kontrolü ile cihazınızın verimli çalışmasını sağlarız.')}
      {kart('montaj','/cihaz-montaji','Cihaz Montajı','Tezgah altı ve tezgah üstü kurulum, taşınma sonrası söküm ve yeniden montaj.')}
      {kart('ariza','/ariza-onarim','Arıza ve Onarım','Su gelmemesi, sızıntı, pompa ve tank sorunlarında yerinde tespit ve onarım.')}
    </div>
  </div>
</section>"""

def adimlar():
    return """<section class="bg-section">
  <div class="container">
    <div class="section-head"><span class="kicker">Nasıl Çalışıyoruz</span><h2>4 adımda servis</h2></div>
    <div class="bg-steps">
      <div class="bg-step"><b>Randevu</b><span>Bizi arayın ya da formu doldurun, size uygun gün ve saati birlikte belirleyelim.</span></div>
      <div class="bg-step"><b>Yerinde kontrol</b><span>Teknisyenimiz adresinize gelir, cihazı inceler ve yapılacak işlemi size anlatır.</span></div>
      <div class="bg-step"><b>Servis</b><span>Onayınızla işlemi tamamlar, cihazı test ederek teslim ederiz.</span></div>
      <div class="bg-step"><b>Takip</b><span>Bir sonraki bakım ve filtre değişim zamanını kayda alır, zamanı geldiğinde hatırlatırız.</span></div>
    </div>
  </div>
</section>"""

def band(yer):
    return f"""<section class="bg-section" style="padding-top:0;">
  <div class="container">
    <div class="bg-band">
      <div><h3>{e(yer)} su arıtma servisine mi ihtiyacınız var?</h3><p>Hemen arayın, size uygun gün ve saati birlikte belirleyelim.</p></div>
      <a href="{TEL_LINK}" class="tel">{SV['tel']}{TEL}</a>
    </div>
  </div>
</section>"""

def sss_form(sss, ilce, mah, sayfa_adi):
    sh = '\n'.join(f'        <details><summary>{e(q)}</summary><p>{e(c)}</p></details>' for q,c in sss)
    gizli = f'<input type="hidden" name="mahalle" value="{e(mah)}">' if mah else ''
    ilce_alan = f'<input type="text" name="ilce" value="{e(ilce)}" placeholder="İlçeniz" required>'
    return f"""<section class="bg-section alt" id="randevu">
  <div class="container">
    <div class="bg-two">
      <div>
        <div class="section-head" style="margin-bottom:26px;"><span class="kicker">Merak Edilenler</span><h2>Sıkça sorulan sorular</h2></div>
        <div class="svc-faq">
{sh}
        </div>
      </div>
      <div class="bg-formcard">
        <h3>Online randevu talebi</h3>
        <p>Formu doldurun, ekibimiz sizi arayarak uygun gün ve saati belirlesin.</p>
        <form class="form" action="{FORM}" method="POST">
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
          {ilce_alan}
          <label>Mesajınız</label>
          <textarea name="mesaj" placeholder="Talebinizi kısaca yazın"></textarea>
          <label class="kvkk-row">
            <input type="checkbox" required style="width:auto;">
            <span><a href="/kvkk" style="color:var(--teal);font-weight:600;">KVKK Aydınlatma Metni</a>'ni okudum ve bilgilendirildim.</span>
          </label>
          <button type="submit" class="btn btn-primary" style="justify-content:center;">Randevu Talebi Gönder</button>
        </form>
      </div>
    </div>
  </div>
</section>"""

GORSELLER = ['servis-1-klasor-kontrol.jpg','servis-2-mavi-led-tezgah.jpg','servis-4-filtre-degisim.jpg','servis-5-basinc-olcum.jpg','servis-6-duvar-montaj.jpg','servis-7-vana-baglanti.jpg','servis-8-ada-tezgah.jpg']
def gorsel(k):
    i = int(hashlib.md5(k.encode()).hexdigest(),16) % len(GORSELLER)
    return GORSELLER[i], GORSELLER[(i+3) % len(GORSELLER)], GORSELLER[(i+5) % len(GORSELLER)]

ilce_yol = lambda i: f'/istanbul/{slug(i)}-su-aritma'
mah_yol = lambda i,m: f'/istanbul/{slug(i)}/{slug(mah_ad(m))}-su-aritma'
yazilan, sitemap = 0, []

def yaz(yol, icerik):
    global yazilan
    p = os.path.join(KOK, yol.lstrip('/') + '.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p,'w',encoding='utf-8').write(icerik); yazilan += 1; sitemap.append(yol)

def kart(u, ad, alt, avrupa, ara=''):
    return f'<a href="{u}" class="bg-card{" avrupa" if avrupa else ""}" data-ara="{e(ara)}"><div class="pin">{SV["pin"]}</div><div><b>{e(ad)}</b><small>{e(alt)}</small></div><span class="ok">{SV["ok"]}</span></a>'

FILTRE_JS = """<script>
(function(){
  var f=document.getElementById('bgFiltre'); if(!f) return;
  var tr=function(s){return (s||'').toLocaleLowerCase('tr');};
  f.addEventListener('input',function(){ var q=tr(f.value.trim());
    document.querySelectorAll('#bgListe .bg-card').forEach(function(c){ c.hidden = q && tr(c.getAttribute('data-ara')).indexOf(q)<0; }); });
})();
</script>"""

def tanit(paragraflar, img, maddeler):
    ps = ''.join(f'<p>{e(x)}</p>' for x in paragraflar)
    ck = ''.join(f'<div>{SV["tik"]}{e(x)}</div>' for x in maddeler)
    return f"""<section class="bg-section">
  <div class="container">
    <div class="bg-intro">
      <div>{ps}<div class="bg-checks">{ck}</div></div>
      <div class="bg-img"><img src="/assets/ai/{img}" alt="Su arıtma servisi" loading="lazy"></div>
    </div>
  </div>
</section>"""

MADDELER = ['Randevulu servis','Yerinde tespit','Onayınız olmadan işlem yok','Garantili parça ve işçilik']

# ---------- İstanbul ana sayfası ----------
def istanbul_sayfasi():
    yol = '/istanbul'
    toplam = sum(len(v) for v in VERI.values())
    ilceler = sorted(VERI, key=lambda x: slug(x))
    kartlar = '\n'.join('      ' + kart(ilce_yol(i), i, f'{len(VERI[i])} mahalle', i not in ANADOLU, i).replace('<a ', f'<a data-yaka="{"anadolu" if i in ANADOLU else "avrupa"}" ',1) for i in ilceler)
    arama = [{'a': mah_ad(m), 'i': i, 'u': mah_yol(i,m)} for i in ilceler for m in VERI[i]] + [{'a': i, 'i': 'İlçe', 'u': ilce_yol(i)} for i in ilceler]
    aciklama = f"İstanbul'un 39 ilçesi ve {toplam} mahallesinde ev tipi su arıtma cihazı filtre değişimi, periyodik bakım, montaj ve arıza onarımı. Randevu: {TEL}."
    ust_ek = f"""<div class="container"><div class="bg-search">{SV['ara']}<input id="bgAra" type="search" placeholder="İlçenizi veya mahallenizi yazın… (örn. Kadıköy, Caferağa)" autocomplete="off" aria-label="İlçe veya mahalle ara"><div class="bg-results" id="bgSonuc"></div></div></div>"""
    govde = f"""<section class="bg-section">
  <div class="container">
    <div class="bg-head">
      <div class="section-head"><span class="kicker">Hizmet Bölgelerimiz</span><h2>İstanbul'un tüm ilçelerindeyiz</h2><p>İlçenizi seçin; o ilçedeki mahallelerimizi görün ve randevu talebi oluşturun.</p></div>
      <div class="bg-tabs" id="bgSekme"><button class="on" data-y="">Tümü (39)</button><button data-y="anadolu">Anadolu ({len([i for i in VERI if i in ANADOLU])})</button><button data-y="avrupa">Avrupa ({len([i for i in VERI if i not in ANADOLU])})</button></div>
    </div>
    <div class="bg-grid" id="bgListe">
{kartlar}
    </div>
  </div>
</section>
{hizmetler("İstanbul genelinde su arıtma hizmetleri", "Hangi ilçede olursanız olun, ev tipi su arıtma cihazınız için ihtiyacınız olan her hizmeti randevulu olarak sunuyoruz.")}
{adimlar()}
{band("İstanbul'da")}
{sss_form([("Hangi ilçelerde hizmet veriyorsunuz?", f"İstanbul'un Anadolu ve Avrupa yakasındaki 39 ilçenin tamamında, toplam {toplam} mahallede randevulu servis veriyoruz."), ("Randevu için ne yapmalıyım?", f"Bizi {TEL} numarasından arayabilir ya da bu sayfadaki formu doldurabilirsiniz. Ekibimiz size dönüş yaparak uygun gün ve saati belirler."), ("Her marka su arıtma cihazına bakıyor musunuz?", "Ev tipi su arıtma cihazlarının yaygın modellerinde bakım, filtre değişimi ve onarım yapıyoruz. Cihazınızın markasını ve modelini randevu sırasında belirtmeniz yeterli.")], '', '', 'İstanbul')}
<script>
(function(){{
  var V={json.dumps(arama, ensure_ascii=False, separators=(',',':'))};
  var tr=function(s){{return (s||'').toLocaleLowerCase('tr');}};
  var g=document.getElementById('bgAra'), r=document.getElementById('bgSonuc'), sel=-1;
  function ciz(){{ var q=tr(g.value.trim()); sel=-1; if(q.length<2){{r.classList.remove('open');r.innerHTML='';return;}}
    var b=V.filter(function(x){{return tr(x.a).indexOf(q)>=0;}}).sort(function(a,b){{return (tr(a.a).indexOf(q)===0?0:1)-(tr(b.a).indexOf(q)===0?0:1);}}).slice(0,40);
    r.innerHTML = b.length ? b.map(function(x){{return '<a href="'+x.u+'">'+x.a+'<span>'+x.i+'</span></a>';}}).join('') : '<div class="bos">Sonuç bulunamadı. Bizi arayın: {TEL}</div>';
    r.classList.add('open'); }}
  g.addEventListener('input',ciz);
  g.addEventListener('keydown',function(ev){{ var l=r.querySelectorAll('a'); if(!l.length) return;
    if(ev.key==='ArrowDown'){{sel=Math.min(sel+1,l.length-1);}} else if(ev.key==='ArrowUp'){{sel=Math.max(sel-1,0);}} else if(ev.key==='Enter'){{ location.href=l[Math.max(sel,0)].href; return; }} else return;
    ev.preventDefault(); l.forEach(function(a,i){{a.classList.toggle('sel',i===sel);}}); }});
  document.addEventListener('click',function(ev){{ if(!ev.target.closest('.bg-search')) r.classList.remove('open'); }});
  document.querySelectorAll('#bgSekme button').forEach(function(b){{ b.addEventListener('click',function(){{
    document.querySelectorAll('#bgSekme button').forEach(function(x){{x.classList.toggle('on',x===b);}});
    var y=b.getAttribute('data-y'); document.querySelectorAll('#bgListe .bg-card').forEach(function(c){{ c.hidden = y && c.getAttribute('data-yaka')!==y; }}); }}); }});
}})();
</script>"""
    crumbs = [('Ana Sayfa','/'),('İstanbul Hizmet Bölgeleri',None)]
    yaz(yol, sayfa('İstanbul Su Arıtma Servisi – 39 İlçe | Filtre Bakım ve Onarım Servisi', aciklama, yol,
        'İstanbul <em>Su Arıtma Servisi</em>', 'İstanbul Su Arıtma Servisi', 'İstanbul geneli',
        'Anadolu ve Avrupa yakasında filtre değişimi, periyodik bakım, montaj ve arıza onarımı. İlçenizi seçin, randevunuzu oluşturun.',
        [('39','İlçe'),(str(toplam),'Mahalle'),('Randevulu','Yerinde servis')], crumbs, govde,
        ld('İstanbul Su Arıtma Servisi', aciklama, yol, 'İstanbul', crumbs, None), gorsel('istanbul'), ust_ek))

# ---------- İlçe sayfaları ----------
GIRIS_ILCE = [
 '{ilce} genelinde ev tipi su arıtma cihazı kullanan müşterilerimize filtre değişimi, periyodik bakım, montaj ve arıza onarımı hizmeti veriyoruz. Teknisyenimiz randevu saatinde adresinize gelir, cihazınızı yerinde kontrol eder.',
 '{loc} su arıtma cihazınızın filtre değişimi, bakımı ya da arızası için randevulu servis hizmeti sunuyoruz. {ilce} içindeki tüm mahallelere randevu planlıyoruz.',
 '{ilce} ilçesinde su arıtma cihazınızın verimli ve sağlıklı çalışması için düzenli filtre değişimi ve bakım hizmeti veriyoruz. Arıza durumunda da teknisyenimiz adresinize gelerek sorunu yerinde tespit eder.',
]
def ilce_sayfasi(ilce, mahalleler):
    yol, loc = ilce_yol(ilce), bulunma(ilce)
    yaka = 'Anadolu Yakası' if ilce in ANADOLU else 'Avrupa Yakası'
    av = ilce not in ANADOLU
    ms = sorted(mahalleler, key=lambda m: slug(m))
    kartlar = '\n'.join('      ' + kart(mah_yol(ilce,m), mah_ad(m), ilce, av, mah_ad(m)) for m in ms)
    komsu = '\n'.join(f'        <a href="{ilce_yol(k)}">{SV["pin"]}{e(k)}</a>' for k in KOMSU.get(ilce,[]) if k in VERI)
    giris = sec(ilce, GIRIS_ILCE).format(ilce=ilce, loc=loc)
    g = gorsel(ilce)
    sss = [(f"{loc} hangi mahallelere hizmet veriyorsunuz?", f"{ilce} ilçesindeki {len(ms)} mahallenin tamamına randevulu servis veriyoruz. Mahallenizi bu sayfadaki listeden seçebilirsiniz."),
           (f"{loc} filtre değişimi için nasıl randevu alırım?", f"Bizi {TEL} numarasından arayabilir ya da bu sayfadaki formu doldurabilirsiniz. Ekibimiz size dönüş yaparak uygun gün ve saati belirler."),
           ("Her marka su arıtma cihazına bakıyor musunuz?", "Ev tipi su arıtma cihazlarının yaygın modellerinde bakım, filtre değişimi ve onarım yapıyoruz. Cihazınızın markasını ve modelini randevu sırasında belirtmeniz yeterli."),
           ("Onarıma başlamadan fiyat söylüyor musunuz?", "Evet. Teknisyenimiz cihazı inceledikten sonra yapılacak işlemi ve ücretini size söyler. İşlem ancak onayınızla yapılır.")]
    aciklama = f'{loc} su arıtma filtre değişimi, bakım, montaj ve arıza onarımı. {ilce} ({yaka}) {len(ms)} mahallede randevulu servis. Hemen arayın: {TEL}.'
    govde = tanit([giris, f"{ilce}, İstanbul'un {yaka} ilçelerinden biridir. Aşağıdaki listeden mahallenizi seçerek size özel sayfadan randevu talebi oluşturabilirsiniz."], g[2], MADDELER) + f"""
<section class="bg-section alt">
  <div class="container">
    <div class="bg-head">
      <div class="section-head"><span class="kicker">{e(ilce)} Mahalleleri</span><h2>{len(ms)} mahallede hizmetinizdeyiz</h2></div>
      <input id="bgFiltre" class="bg-filter" type="search" placeholder="Mahallenizi arayın…" aria-label="Mahalle ara">
    </div>
    <div class="bg-grid mah" id="bgListe">
{kartlar}
    </div>
  </div>
</section>
{hizmetler(loc + " su arıtma hizmetleri", "Filtre değişiminden arıza onarımına kadar ihtiyacınız olan her hizmet için randevu oluşturabilirsiniz.")}
{adimlar()}
{band(loc)}
{sss_form(sss, ilce, '', ilce)}
<section class="bg-section">
  <div class="container">
    <div class="section-head" style="margin-bottom:22px;"><span class="kicker">Yakın İlçeler</span><h2>Komşu ilçelerde de hizmetinizdeyiz</h2></div>
    <div class="bg-chips">
{komsu}
        <a href="/istanbul">{SV["ok"]}Tüm İstanbul ilçeleri</a>
    </div>
  </div>
</section>
{FILTRE_JS}"""
    crumbs = [('Ana Sayfa','/'),('İstanbul','/istanbul'),(f'{ilce} Su Arıtma Servisi',None)]
    yaz(yol, sayfa(f'{ilce} Su Arıtma Servisi – Filtre Değişimi ve Bakım | Filtre Bakım ve Onarım Servisi', aciklama, yol,
        f'{e(ilce)} <em>Su Arıtma Servisi</em>', f'{ilce} Su Arıtma Servisi', f'{yaka} · İstanbul',
        f'{loc} filtre değişimi, periyodik bakım, montaj ve arıza onarımı. Teknisyenimiz randevu saatinde adresinize gelir.',
        [(str(len(ms)),'Mahalle'),('4','Hizmet'),('Randevulu','Yerinde servis')], crumbs, govde,
        ld(f'{ilce} Su Arıtma Servisi', aciklama, yol, f'{ilce}, İstanbul', crumbs, sss), g))

# ---------- Mahalle sayfaları ----------
GIRIS_MAH = [
 '{mah} ({ilce}) adresinizdeki su arıtma cihazı için filtre değişimi, periyodik bakım, montaj ve arıza onarımı hizmeti veriyoruz. Randevu saatinde teknisyenimiz adresinize gelir, cihazınızı yerinde kontrol eder.',
 '{ilce} {mah} sakinlerine ev tipi su arıtma cihazlarında randevulu servis hizmeti sunuyoruz. Filtrelerin değişim zamanı geldiyse, suyun tadı değiştiyse ya da cihaz arıza veriyorsa bizi arayabilirsiniz.',
 '{mahloc} su arıtma cihazınızın sağlıklı ve verimli çalışması için düzenli filtre değişimi ve bakım şarttır. Teknisyenimiz cihazınızı kontrol eder, zamanı gelen filtreleri değiştirir ve cihazı test ederek teslim eder.',
 '{mahloc} kullandığınız su arıtma cihazının filtre değişimi, bakımı veya arızası için tek yapmanız gereken bizi aramak ya da formu doldurmak. Size uygun gün ve saati birlikte belirliyoruz.',
]
IKINCI_MAH = [
 'Değişim zamanı geçmiş filtreler suyun tadını ve akışını bozar, cihazın diğer parçalarını da yorar. Düzenli bakım, küçük sorunların büyümeden fark edilmesini sağlar.',
 'Teknisyenimiz yapılacak işlemi ve ücretini önceden size söyler; işlem ancak onayınızla yapılır. Servis sonrası bir sonraki bakım zamanını kayda alır, zamanı gelince hatırlatırız.',
 'Yeni aldığınız cihazın montajı, taşınma sonrası yeniden kurulum ya da sızıntı gibi arızalar için de randevu oluşturabilirsiniz.',
]
SSS_MAH = [
 [('{mahloc} filtre değişimi yapıyor musunuz?', 'Evet. {ilce} {mah} adresinize randevulu olarak gelip su arıtma cihazınızın filtrelerini yerinde değiştiriyoruz.'),
  ('Randevu için ne yapmalıyım?', 'Bizi {tel} numarasından arayabilir ya da bu sayfadaki formu doldurabilirsiniz. Ekibimiz size dönüş yaparak uygun gün ve saati belirler.'),
  ('Bakım ile filtre değişimi aynı şey mi?', 'Hayır. Filtre değişimi bakımın bir parçasıdır. Periyodik bakımda filtrelerin yanında basınç, akış, tank, bağlantılar ve hijyen de kontrol edilir.')],
 [('{mahloc} su arıtma cihazı montajı yapılıyor mu?', 'Evet. Yeni aldığınız ya da taşınırken söktürdüğünüz cihazın {mah} adresinizde kurulumunu yapıyoruz.'),
  ('Onarıma başlamadan fiyat söylüyor musunuz?', 'Evet. Teknisyenimiz arızayı tespit ettikten sonra yapılacak işlemi ve ücretini size söyler. İşlem ancak onayınızla yapılır.'),
  ('Filtreler ne sıklıkla değiştirilmeli?', 'Değişim aralığı cihazın modeline, şebeke suyunun durumuna ve kullanım miktarına göre değişir. Teknisyenimiz cihazınızı inceleyip size uygun takvimi söyler.')],
 [('{mahloc} arızalı su arıtma cihazına bakıyor musunuz?', 'Evet. Su gelmemesi, sızıntı, pompanın durmadan çalışması gibi arızalarda teknisyenimiz {mah} adresinize gelerek sorunu yerinde tespit eder.'),
  ('Bakım için evde bulunmam gerekiyor mu?', 'Evet, teknisyenimizin cihaza ulaşabilmesi için randevu saatinde adreste birinin bulunması gerekir.'),
  ('Her marka cihaza bakıyor musunuz?', 'Ev tipi su arıtma cihazlarının yaygın modellerinde hizmet veriyoruz. Cihazınızın markasını ve modelini randevu sırasında belirtmeniz yeterli.')],
]
def mahalle_sayfasi(ilce, mahalleler, m):
    yol, mah = mah_yol(ilce, m), mah_ad(m)
    mahloc = mah + "'nde"
    av = ilce not in ANADOLU
    yaka = 'Anadolu Yakası' if ilce in ANADOLU else 'Avrupa Yakası'
    ms = sorted(mahalleler, key=lambda x: slug(x)); i = ms.index(m)
    diger = [ms[(i+k) % len(ms)] for k in range(1, min(len(ms), 13))]
    dkart = '\n'.join('      ' + kart(mah_yol(ilce,x), mah_ad(x), ilce, av) for x in diger)
    v = dict(ilce=ilce, mah=mah, mahloc=mahloc, tel=TEL)
    giris = sec(ilce+m, GIRIS_MAH).format(**v)
    ikinci = sec(m+ilce+'2', IKINCI_MAH)
    sss = [(q.format(**v), c.format(**v)) for q,c in sec(m+ilce+'s', SSS_MAH)]
    g = gorsel(ilce+m)
    aciklama = f'{ilce} {mah} su arıtma filtre değişimi, bakım, montaj ve arıza onarımı. Randevulu servis, hemen arayın: {TEL}.'
    govde = tanit([giris, ikinci], g[2], MADDELER) + f"""
{hizmetler(mahloc + " verdiğimiz hizmetler", "İhtiyacınıza uygun hizmeti seçin, randevunuzu oluşturalım.")}
{adimlar()}
{band(mahloc)}
{sss_form(sss, ilce, mah, ilce + ' / ' + mah)}
<section class="bg-section">
  <div class="container">
    <div class="bg-head">
      <div class="section-head"><span class="kicker">{e(ilce)}</span><h2>{e(ilce)} ilçesindeki diğer mahalleler</h2></div>
      <a href="{ilce_yol(ilce)}" class="btn btn-outline">Tüm {e(ilce)} mahalleleri →</a>
    </div>
    <div class="bg-grid mah">
{dkart}
    </div>
  </div>
</section>"""
    crumbs = [('Ana Sayfa','/'),('İstanbul','/istanbul'),(ilce, ilce_yol(ilce)),(mah,None)]
    yaz(yol, sayfa(f'{mah} Su Arıtma Servisi, {ilce} – Filtre Değişimi | Filtre Bakım ve Onarım Servisi', aciklama, yol,
        f'{e(mah)} <em>Su Arıtma Servisi</em>', f'{mah} Su Arıtma Servisi', f'{ilce} · {yaka}',
        f'{ilce} {mah} adresinizde filtre değişimi, periyodik bakım, montaj ve arıza onarımı. Randevu saatinde teknisyenimiz kapınızda.',
        [(ilce,'İlçe'),('4','Hizmet'),('Randevulu','Yerinde servis')], crumbs, govde,
        ld(f'{ilce} {mah} Su Arıtma Servisi', aciklama, yol, f'{mah}, {ilce}, İstanbul', crumbs, sss), g))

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
