"""Build the public site into docs/.

Privacy and terms pages are rendered verbatim from the app's legal archive
(policy/<revision>.json, copied from the app repository's docs/legal/). The
digest is verified so the site always shows exactly the text users accept in
the app.
"""
import hashlib
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
ROOT = HERE / 'docs'
ORIGIN = 'https://saidozaydin.github.io'
BASE_PATH = '/ehliyet2027-site'
EMAIL = 'ehliyet2027destek@gmail.com'
APP = 'Yeni Nesil Ehliyet 2027'
PACKAGE = 'com.ehliyet2027.ehliyet_sinav_sorulari_2027'
PLAY_URL = f'https://play.google.com/store/apps/details?id={PACKAGE}'
NAV = [('/', 'Uygulama'), ('/gizlilik/', 'Gizlilik'), ('/hesap-silme/', 'Hesap silme'), ('/kosullar/', 'Koşullar')]
MONTHS = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz',
          'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']


def load_policy():
    files = sorted((HERE / 'policy').glob('*.json'))
    if not files:
        raise SystemExit('policy/<revision>.json is missing')
    bundle = json.loads(files[-1].read_text(encoding='utf-8'))
    payload = {key: bundle[key] for key in ('revision', 'terms', 'privacy', 'declarations')}
    digest = hashlib.sha256(json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    if digest != bundle['digest']:
        raise SystemExit(f'{files[-1].name}: digest mismatch; copy the archive unchanged from the app')
    return bundle


POLICY = load_policy()
REVISION = POLICY['revision']
year, month, day = (int(part) for part in REVISION.split('.')[0].split('-'))
DATE = f'{day} {MONTHS[month - 1]} {year}'


def slug(text):
    table = str.maketrans('çğıöşüÇĞİÖŞÜ', 'cgiosuCGIOSU')
    return re.sub(r'[^a-z0-9]+', '-', text.translate(table).lower()).strip('-')


def linkify(text):
    """Escape a legal paragraph and turn bare URLs and the support address into links."""
    out = escape(text)
    out = re.sub(r'https://\S+?(?=\s|$)',
                 lambda m: f'<a href="{m[0]}">{m[0].replace("https://", "")}</a>', out)
    return out.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')


def signal(size='', label=True):
    """Traffic light used as the brand mark. Lights are animated only on the home hero."""
    aria = 'role="img" aria-label="Yeni Nesil Ehliyet 2027 trafik ışığı logosu"' if label else 'aria-hidden="true"'
    return (f'<svg class="signal {size}" viewBox="0 0 64 150" {aria}>'
            '<rect class="housing" x="4" y="4" width="56" height="142" rx="28"/>'
            '<circle class="lamp red" cx="32" cy="35" r="16"/>'
            '<circle class="lamp amber" cx="32" cy="75" r="16"/>'
            '<circle class="lamp green" cx="32" cy="115" r="16"/></svg>')


def page(path, title, description, content, body_class=''):
    navigation = ''.join(
        f'<a href="{url}"' + (' aria-current="page"' if url == path else '') + f'>{label}</a>'
        for url, label in NAV)
    return f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · {APP}</title>
<meta name="description" content="{escape(description, quote=True)}">
<meta name="theme-color" content="#f8f8f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#101010" media="(prefers-color-scheme: dark)">
<meta name="policy-revision" content="{REVISION}"><meta name="policy-digest" content="{POLICY['digest']}">
<link rel="canonical" href="{ORIGIN}{BASE_PATH}{path}">
<link rel="preload" href="/assets/BricolageGrotesque.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/assets/site.css"><link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
</head><body class="{body_class}"><a class="skip" href="#icerik">İçeriğe geç</a>
<header class="top"><a class="brand" href="/">{signal('mini', label=False)}<span>Yeni Nesil<br><strong>Ehliyet 2027</strong></span></a>
<nav aria-label="Ana menü">{navigation}</nav></header>
<main id="icerik">{content}</main>
<footer class="foot"><div class="foot-inner">
<p class="foot-brand">{signal('mini', label=False)}<span>{APP}<br><span class="muted">Yayıncı: SaOz</span></span></p>
<p><span class="muted">Destek ve veri talepleri</span><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p class="foot-links"><a href="/gizlilik/">Gizlilik ve KVKK</a><a href="/hesap-silme/">Hesap ve veri silme</a><a href="/kosullar/">Kullanım koşulları</a></p>
<p class="foot-note muted">Bağımsız bir çalışma uygulamasıdır; MEB veya başka bir resmî kurumun uygulaması değildir. © {year} SaOz</p>
</div></footer>
<script src="/assets/site.js" defer></script>
</body></html>'''


home = f'''<section class="hero">
<div class="hero-copy">
<h1>Yeşil ışığı yak.</h1>
<p class="lead">Ehliyet sınavına açıklamalı sorular, gerçek süreli denemeler, trafik işaretleri ve bilgi kartlarıyla hazırlan. Yanlışların kaybolmaz; nereden devam edeceğini uygulama hatırlar.</p>
<div class="get">
<a class="store-button" href="{PLAY_URL}" rel="noopener">Google Play'den indir</a>
<p class="status"><span class="dot" aria-hidden="true"></span>Google Play'de yayında</p>
</div>
</div>
<div class="hero-pole" aria-hidden="true">{signal('hero', label=False)}</div>
</section>
<section class="lanes" aria-labelledby="neler">
<h2 id="neler">Çalışırken yanında olanlar</h2>
<div class="lane"><span class="lane-light red" aria-hidden="true"></span><div><h3>Dur, oku, anla</h3><p>Her sorunun ardından açıklaması gelir. Trafik, ilk yardım, araç tekniği ve trafik adabında neden doğru olduğunu öğrenirsin.</p></div></div>
<div class="lane"><span class="lane-light amber" aria-hidden="true"></span><div><h3>Hazırlan, tekrar et</h3><p>Yanlışlarına ve favorilerine dön. İşaretleri ve kavşak senaryolarını kısa tekrarlarla pekiştir.</p></div></div>
<div class="lane"><span class="lane-light green" aria-hidden="true"></span><div><h3>Sınav gününe geç</h3><p>Gerçek sınav kurallarıyla süreli deneme çöz. Hesabınla giriş yaparsan ilerlemen cihazlarının arasında eşitlenir; istersen misafir olarak da çalışabilirsin.</p></div></div>
</section>
<section class="trust" aria-labelledby="veriler">
<div><h2 id="veriler">Verilerin sende.</h2>
<p>Hangi bilgilerin neden kullanıldığını uygulamadaki metnin aynısıyla burada yayımlıyoruz. Hesabını uygulamadan ya da uygulamaya girmeden silebilirsin.</p></div>
<ul class="trust-links">
<li><a href="/gizlilik/"><strong>Gizlilik ve KVKK aydınlatması</strong><span>Hangi veri, hangi amaçla, ne kadar süre</span></a></li>
<li><a href="/hesap-silme/"><strong>Hesap ve veri silme</strong><span>Uygulamadan veya e-postayla</span></a></li>
<li><a href="/kosullar/"><strong>Kullanım koşulları</strong><span>Premium, iade ve şikâyet yolları</span></a></li>
</ul></section>'''


def document(kind, title, intro, sections):
    toc = ''.join(f'<li><a href="#{slug(heading)}"><span class="pip" aria-hidden="true"></span>{escape(heading)}</a></li>'
                  for heading, _ in sections)
    body = '\n'.join(f'<section id="{slug(heading)}"><h2>{escape(heading)}</h2><p>{linkify(text)}</p></section>'
                     for heading, text in sections)
    return f'''<div class="doc-head"><h1>{title}</h1><p class="lead">{intro}</p>
<p class="meta">Sürüm {REVISION}, {DATE}</p></div>
<div class="doc">
<nav class="rail" aria-label="{escape(kind)} bölümleri"><details open><summary>Bölümler</summary><ol>{toc}</ol></details></nav>
<article class="prose">{body}</article></div>'''


privacy = document(
    'Gizlilik', 'Gizlilik ve KVKK aydınlatması',
    'Uygulamada giriş yaparken onayladığın gizlilik bilgilendirmesinin birebir aynısı.',
    POLICY['privacy'])
terms = document(
    'Koşullar', 'Kullanım koşulları',
    'Uygulamayı kullanırken geçerli olan koşullar; uygulamadaki metnin birebir aynısı.',
    POLICY['terms'])

mail = (f'mailto:{EMAIL}?subject=' + quote('Hesap Silme Talebi') + '&amp;body=' + quote(
    'Merhaba,\n\nYeni Nesil Ehliyet 2027 uygulama hesabımın ve hesabımla ilişkili kişisel verilerimin '
    'kalıcı olarak silinmesini istiyorum.\n\nUygulamaya Google ile giriş yaptığım e-posta adresi: \n'))

deletion = f'''<div class="doc-head"><h1>Hesap ve veri silme</h1>
<p class="lead">{APP} hesabını ve hesabına bağlı bulut verilerini iki yoldan silebilirsin. Google hesabın silinmez; yalnız bu uygulamadaki hesabın kapanır.</p></div>
<div class="paths">
<section class="path" aria-labelledby="uygulamadan"><h2 id="uygulamadan">Uygulamadan sil</h2>
<p class="muted">En hızlı yol. İnternet bağlantısı gerekir.</p>
<ol class="steps">
<li><span>Uygulamayı aç ve <strong>Profil</strong> sekmesine geç.</span></li>
<li><span><strong>Ayarlar</strong> bölümünde <strong>Hesabımı sil</strong>'e dokun.</span></li>
<li><span>Uyarıyı oku, kalıcı silme onayını işaretle ve silmeyi onayla.</span></li>
<li><span>Gerekirse aynı Google hesabıyla yeniden giriş yap. Silme bitince giriş ekranı açılır.</span></li>
</ol>
<p class="small">Sunucuya ulaşılamazsa silme tamamlandı denmez; daha sonra yeniden deneyebilirsin.</p></section>
<section class="path dark" aria-labelledby="eposta"><h2 id="eposta">Uygulamaya erişemiyorsan</h2>
<p>Uygulamayı yüklemeden <strong>Hesap Silme Talebi</strong> konusuyla destek adresine yaz. Talebi, uygulamaya giriş yaptığın Google e-posta adresinden gönder.</p>
<a class="button" href="{mail}">E-posta taslağını aç</a>
<p class="small">Taslak e-posta uygulamanda açılır, göndermeden önce kontrol edebilirsin. Adres: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p class="small">Hesap sahipliğini doğrulamak için kayıtlı adresine yalnız bu talebe özel bir onay e-postası göndeririz. Şifre, doğrulama kodu veya oturum bilgisi istemeyiz. İlk değerlendirme hedefimiz 7 gün; talebin en geç 30 gün içinde sonuçlanır.</p></section>
</div>
<section class="fate" aria-labelledby="ne-olur"><h2 id="ne-olur">Silince ne olur?</h2>
<div class="fate-grid">
<div class="fate-col"><h3><span class="lamp-dot green" aria-hidden="true"></span>Hemen silinir</h3><ul>
<li>Uygulama hesabın, adın, e-posta adresin ve profil fotoğrafı bağlantın</li>
<li>Oturumlar ve cihaz kayıtları</li>
<li>Bulut ilerlemen: cevaplar, deneme sonuçları, yanlışlar, favoriler, istatistikler ve tercihler</li>
<li>Etkin Premium hak kaydı ve hesaba bağlı kota sayaçları</li></ul></div>
<div class="fate-col"><h3><span class="lamp-dot amber" aria-hidden="true"></span>Bir süre tutulur</h3><ul>
<li>Satın almadan önce onayladığın ön bilgilendirmenin kanıtı (metin sürümü ve özeti, fiyat, onay zamanı) 3 yıl; Mesafeli Sözleşmeler Yönetmeliği gereği, sonra otomatik silinir</li>
<li>Satın alma eşleştirme izi en fazla 30 gün; yalnız destekle kurtarma ve kötüye kullanımı önlemek için, sonra otomatik silinir</li>
<li>Destek yazışmaları talep kapandıktan sonra en fazla 30 gün</li>
<li>Altyapı günlükleri ve yedekler, sağlayıcının saklama süresi dolunca</li></ul></div>
<div class="fate-col"><h3><span class="lamp-dot red" aria-hidden="true"></span>Silinmez</h3><ul>
<li>Google hesabın</li>
<li>Google Play sipariş ve ödeme kayıtların (Google tutar). Hesap silme Premium'u iptal etmez veya iade başlatmaz</li>
<li>Cihazında misafir olarak tuttuğun ilerleme; uygulamadan ayrıca sıfırlayabilirsin</li></ul></div>
</div>
<p class="small">Aynı Google hesabıyla yeniden giriş yaparsan yeni ve boş bir hesap açılır; eski ilerlemen geri gelmez. Çıkış yapmak veya uygulamayı kaldırmak hesabını silmez. Ayrıntılar <a href="/gizlilik/#saklama-ve-silme">gizlilik metninde</a>.</p>
</section>'''

pages = [
    ('/', 'Ehliyet sınavına hazırlan', 'Açıklamalı sorular, süreli denemeler, trafik işaretleri ve bilgi kartlarıyla ehliyet sınavına hazırlan.', home, 'home'),
    ('/gizlilik/', 'Gizlilik ve KVKK aydınlatması', f'{APP} gizlilik ve KVKK aydınlatma metni, sürüm {REVISION}.', privacy, 'document-page'),
    ('/hesap-silme/', 'Hesap ve veri silme', f'{APP} hesabını ve verilerini uygulamadan veya e-postayla silme adımları.', deletion, 'deletion-page'),
    ('/kosullar/', 'Kullanım koşulları', f'{APP} kullanım koşulları, sürüm {REVISION}.', terms, 'document-page'),
]
for path, title, description, content, body_class in pages:
    target = ROOT / path.strip('/') / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    html = page(path, title, description, content, body_class)
    target.write_text(html.replace('href="/', f'href="{BASE_PATH}/').replace('src="/', f'src="{BASE_PATH}/'), encoding='utf-8')
# Keep the old Play Console link working.
(ROOT / 'hesap-silme.html').write_text(
    f'<!doctype html><meta charset="utf-8"><title>Hesap ve veri silme</title>'
    f'<meta http-equiv="refresh" content="0; url={BASE_PATH}/hesap-silme/">'
    f'<link rel="canonical" href="{ORIGIN}{BASE_PATH}/hesap-silme/">'
    f'<a href="{BASE_PATH}/hesap-silme/">Hesap ve veri silme sayfası</a>', encoding='utf-8')
# Short share link (/indir/) for social media: sends visitors straight to the
# Play listing. utm_* parameters on the link are forwarded as Play's install
# referrer so Play Console can show which post brought the install.
(ROOT / 'indir').mkdir(exist_ok=True)
(ROOT / 'indir' / 'index.html').write_text(f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{APP} · Google Play</title>
<meta name="robots" content="noindex">
<meta name="description" content="{APP} uygulamasını Google Play'den indir.">
<meta property="og:type" content="website">
<meta property="og:title" content="{APP}">
<meta property="og:description" content="Açıklamalı sorular, süreli denemeler, trafik işaretleri ve bilgi kartlarıyla ehliyet sınavına hazırlan.">
<meta property="og:url" content="{ORIGIN}{BASE_PATH}/indir/">
<link rel="canonical" href="{PLAY_URL}">
<meta http-equiv="refresh" content="0; url={PLAY_URL}">
<script>
(() => {{
  const params = new URLSearchParams(location.search);
  const referrer = new URLSearchParams();
  for (const key of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content']) {{
    if (params.get(key)) referrer.set(key, params.get(key));
  }}
  let target = '{PLAY_URL}';
  if ([...referrer].length) target += '&referrer=' + encodeURIComponent(referrer.toString());
  location.replace(target);
}})();
</script>
</head><body style="font-family:system-ui,sans-serif;padding:2rem">
<p>Google Play'e yönlendiriliyorsun… Açılmazsa <a href="{PLAY_URL}">buraya dokun</a>.</p>
</body></html>''', encoding='utf-8')
(ROOT / 'policy.json').write_text(json.dumps(POLICY, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}{BASE_PATH}/sitemap.xml\n', encoding='utf-8')
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + ''.join(f'<url><loc>{ORIGIN}{BASE_PATH}{path}</loc></url>' for path, *_ in pages) + '</urlset>',
    encoding='utf-8')
print(f'Built {len(pages)} pages from policy {REVISION}.')
