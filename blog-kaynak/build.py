"""Else Masaj blog üreticisi.

Kullanım (proje klasöründen):  python blog-kaynak/build.py

- blog-kaynak/yazilar/*.html dosyalarını okur (başta JSON bilgi bloğu, ardından yazının HTML gövdesi)
- blog/<slug>.html sayfalarını, blog.html listesini ve sitemap.xml'i yeniden üretir.
Yeni yazı eklemek için yazilar/ klasörüne yeni bir dosya koyup bu betiği çalıştırmak yeterli.
"""
import json, re, html
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "blog-kaynak" / "yazilar"
OUT = ROOT / "blog"
SITE = "https://www.elseordumasajsalonu.com.tr"
WA = "https://wa.me/905446391052"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

# Blog dışındaki statik sayfalar (sitemap için)
STATIC = [
    ("", "daily", "1.0"),
    ("unye-fatsa-masaj.html", "weekly", "0.9"),
    ("giresun-masaj-salonu.html", "weekly", "0.9"),
    ("samsun-masaj-salonu.html", "weekly", "0.9"),
    ("blog.html", "daily", "0.85"),
]


def tr_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d} {AYLAR[m - 1]} {y}"


def load_posts():
    posts = []
    for f in sorted(SRC.glob("*.html")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->(.*)", raw, re.S)
        if not m:
            raise SystemExit(f"{f.name}: başta <!-- {{json}} --> bilgi bloğu yok")
        meta = json.loads(m.group(1))
        meta["body"] = m.group(2).strip()
        meta.setdefault("updated", meta["date"])
        meta.setdefault("faq", [])
        meta["url"] = f"{SITE}/blog/{meta['slug']}.html"
        words = len(re.sub(r"<[^>]+>", " ", meta["body"]).split())
        meta["minutes"] = max(2, round(words / 200))
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


STYLE = """
*{margin:0;padding:0;box-sizing:border-box}html{scroll-behavior:smooth}
body{font-family:'Montserrat',sans-serif;background:#fdf5f7;color:#2a2a2a;line-height:1.8;overflow-x:hidden}
a{color:#d4507a}
.nav{position:sticky;top:0;z-index:1000;background:rgba(255,255,255,.97);backdrop-filter:blur(15px);padding:15px 40px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 2px 15px rgba(0,0,0,.06);flex-wrap:wrap;gap:12px}
.nav a{text-decoration:none}.nav-logo{font-weight:900;font-size:22px;letter-spacing:4px;color:#d4507a}
.nav-links{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.nav-links a{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#444}
.nav-cta{background:linear-gradient(135deg,#d4507a,#e8789a);color:#fff!important;padding:9px 20px;border-radius:30px;font-size:11px!important}
.hero-sub{background:linear-gradient(135deg,#240814,#591532);color:#fff;padding:70px 20px;text-align:center}
.hero-sub h1{font-family:'Cormorant Garamond',serif;font-size:44px;font-weight:700;line-height:1.2;max-width:860px;margin:0 auto 14px}
.hero-sub p{max-width:740px;margin:0 auto;color:rgba(255,255,255,.82);font-size:15px}
.crumbs{font-size:12px;color:rgba(255,255,255,.7);margin-bottom:16px}.crumbs a{color:#f49bb6;text-decoration:none}
.meta{font-size:12px;color:#f49bb6;font-weight:700;letter-spacing:1px;text-transform:uppercase;margin-top:14px}
.wrap{max-width:820px;margin:44px auto;padding:0 22px}
.post{background:#fff;padding:44px;border-radius:22px;box-shadow:0 10px 35px rgba(0,0,0,.05)}
.post h2{font-family:'Cormorant Garamond',serif;color:#d4507a;font-size:32px;line-height:1.25;margin:34px 0 12px}
.post h2:first-child{margin-top:0}
.post h3{font-size:18px;font-weight:700;margin:24px 0 8px}
.post p,.post li{color:#444;font-size:15.5px;margin-bottom:14px}
.post ul,.post ol{padding-left:22px;margin-bottom:16px}
.post table{width:100%;border-collapse:collapse;margin:18px 0;font-size:14px}
.post th,.post td{padding:12px 14px;border-bottom:1px solid #f0e0e6;text-align:left}
.post th{background:#fdf5f7;color:#d4507a}
.note{background:#fdf5f7;border-left:4px solid #d4507a;padding:16px 20px;border-radius:10px;margin:20px 0;font-size:14.5px;color:#555}
.cta{background:linear-gradient(135deg,#240814,#591532);color:#fff;border-radius:22px;padding:34px;text-align:center;margin:34px 0}
.cta h2{font-family:'Cormorant Garamond',serif;font-size:30px;margin-bottom:8px;color:#fff}
.cta p{color:rgba(255,255,255,.85);margin-bottom:18px;font-size:14.5px}
.btn{display:inline-block;background:linear-gradient(135deg,#d4507a,#e8789a);color:#fff;padding:13px 30px;border-radius:30px;font-weight:700;font-size:12px;letter-spacing:1.5px;text-transform:uppercase;text-decoration:none;margin:5px}
.btn-maps{background:linear-gradient(135deg,#4285F4,#34A853)}
.faq h3{color:#d4507a;font-size:16px;margin:18px 0 6px}
.related{margin-top:34px}.related h2{font-family:'Cormorant Garamond',serif;font-size:28px;margin-bottom:14px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}
.card{background:#fff;border-radius:18px;padding:24px;box-shadow:0 8px 28px rgba(0,0,0,.05);border-left:5px solid #d4507a;text-decoration:none;color:#2a2a2a;display:block}
.card .d{font-size:11px;color:#e8789a;font-weight:700;letter-spacing:1px;text-transform:uppercase}
.card h3{font-family:'Cormorant Garamond',serif;font-size:24px;line-height:1.25;margin:8px 0}
.card p{font-size:13.5px;color:#666}
.footer{background:#240814;color:rgba(255,255,255,.75);text-align:center;padding:40px 20px;font-size:13px;margin-top:60px;line-height:1.9}
.footer a{color:#f49bb6;text-decoration:none}
@media(max-width:768px){.nav{padding:14px 18px}.hero-sub h1{font-size:32px}.post{padding:26px 20px}}
"""

GTAG = """<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18165929603"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'AW-18165929603');
    function gtag_report_conversion(url) {
      var callback = function () { if (typeof(url) != 'undefined') { window.location = url; } };
      gtag('event', 'conversion', {'send_to': 'AW-18165929603/0_xTCKegiq4cEIOtmNZD','value': 1.0,'currency': 'TRY','event_callback': callback});
      return true;
    }
  </script>"""


def head(title, desc, url, keywords, schema, og_type="article"):
    e = html.escape
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="keywords" content="{e(keywords)}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:locale" content="tr_TR">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/og-image.jpg">
  <meta property="og:site_name" content="Else Masaj Salonu Ordu">
  <meta name="twitter:card" content="summary_large_image">
  {GTAG}
  <script type="application/ld+json">
{json.dumps(schema, ensure_ascii=False, indent=2)}
  </script>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;700;900&family=Cormorant+Garamond:wght@600;700&display=swap" rel="stylesheet">
  <style>{STYLE}</style>
</head>
<body>
  <nav class="nav">
    <a href="/" class="nav-logo">ELSE MASAJ</a>
    <div class="nav-links">
      <a href="/">Ana Sayfa</a>
      <a href="/#hizmetler">Hizmetler</a>
      <a href="/blog.html">Blog</a>
      <a href="/unye-fatsa-masaj.html">Ünye &amp; Fatsa</a>
      <a href="{WA}?text=Merhaba,%20randevu%20almak%20istiyorum" onclick="return gtag_report_conversion(this.href);" class="nav-cta">Randevu Al</a>
    </div>
  </nav>
"""


FOOTER = f"""  <footer class="footer">
    <strong>Else Masaj Salonu</strong> &middot; İsmet Paşa Cd. No:22/2, Yenimahalle, Altınordu / Ordu<br>
    Her gün 12:00 - 23:30 (randevulu) &middot; <a href="{WA}">WhatsApp 0544 639 10 52</a><br>
    <a href="/">Ana Sayfa</a> &middot; <a href="/blog.html">Blog</a> &middot; <a href="https://www.instagram.com/elsespa52_/" rel="noopener" target="_blank">Instagram</a> &middot; <a href="https://share.google/6h75aym2h7Sm7IsgT" rel="noopener" target="_blank">Yol Tarifi</a><br>
    &copy; {date.today().year} Else Masaj Salonu Ordu
  </footer>
</body>
</html>
"""

ORG = {"@type": "DaySpa", "@id": f"{SITE}/#organization", "name": "Else Masaj Salonu", "url": f"{SITE}/",
       "telephone": "+905446391052", "image": f"{SITE}/og-image.jpg"}


def card(p):
    return (f'<a class="card" id="{p.get("anchor", p["slug"])}" href="/blog/{p["slug"]}.html">'
            f'<div class="d">{tr_date(p["date"])} &bull; {html.escape(p["category"])}</div>'
            f'<h3>{html.escape(p["title"])}</h3><p>{html.escape(p["description"])}</p></a>')


def build_post(p, posts):
    e = html.escape
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": p["title"], "description": p["description"],
         "datePublished": p["date"], "dateModified": p["updated"], "inLanguage": "tr-TR",
         "image": f"{SITE}/og-image.jpg", "mainEntityOfPage": p["url"],
         "author": {"@type": "Organization", "name": "Else Masaj Salonu", "url": f"{SITE}/"},
         "publisher": ORG, "about": {"@id": f"{SITE}/#organization"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana Sayfa", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog.html"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": p["url"]}]}]}
    if p["faq"]:
        schema["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]})
    faq_html = ""
    if p["faq"]:
        faq_html = '<div class="faq"><h2>Sık Sorulan Sorular</h2>' + "".join(
            f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in p["faq"]) + "</div>"
    related = [x for x in posts if x["slug"] != p["slug"]][:3]
    wa_text = p.get("wa_text", "Merhaba, randevu almak istiyorum").replace(" ", "%20")
    page = head(p.get("seo_title", p["title"] + " | Else Masaj Ordu"), p["description"], p["url"], p.get("keywords", ""), schema)
    page += f"""
  <header class="hero-sub">
    <div class="crumbs"><a href="/">Ana Sayfa</a> &rsaquo; <a href="/blog.html">Blog</a></div>
    <h1>{e(p["title"])}</h1>
    <p>{e(p["description"])}</p>
    <div class="meta">{tr_date(p["date"])} &bull; {e(p["category"])} &bull; {p["minutes"]} dk okuma</div>
  </header>
  <main class="wrap">
    <article class="post">
{p["body"]}
      <div class="cta">
        <h2>Randevunuzu WhatsApp'tan alın</h2>
        <p>Yenimahalle, Altınordu &middot; Her gün 12:00 - 23:30 &middot; Randevulu hizmet</p>
        <a class="btn" href="{WA}?text={wa_text}" onclick="return gtag_report_conversion(this.href);">WhatsApp ile Randevu</a>
        <a class="btn btn-maps" href="https://share.google/6h75aym2h7Sm7IsgT" target="_blank" rel="noopener">Yol Tarifi Al</a>
      </div>
      {faq_html}
    </article>
    <section class="related"><h2>Diğer yazılar</h2><div class="cards">{''.join(card(x) for x in related)}</div></section>
  </main>
"""
    page += FOOTER
    (OUT / f"{p['slug']}.html").write_text(page, encoding="utf-8", newline="\n")


def build_index(posts):
    url = f"{SITE}/blog.html"
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "name": "Else Masaj Salonu Ordu Sağlık & Spa Bloğu", "url": url, "inLanguage": "tr-TR",
         "publisher": ORG,
         "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": p["url"], "datePublished": p["date"]} for p in posts]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana Sayfa", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": url}]}]}
    page = head("Ordu Masaj & Spa Rehberi: Fiyatlar, Medikal Masaj, VIP Jakuzi | Else Masaj Blog",
                "Ordu masaj fiyatları, medikal masajın faydaları, Altınordu'da masaj salonu seçimi ve jakuzili VIP masaj hakkında Else Masaj Salonu'nun rehber yazıları.",
                url, "ordu masaj fiyatları, altınordu masaj salonu, medikal masaj ordu, jakuzili masaj ordu, ordu spa blog",
                schema, og_type="website")
    page += f"""
  <header class="hero-sub">
    <div class="crumbs"><a href="/">Ana Sayfa</a> &rsaquo; Blog</div>
    <h1>Ordu Masaj &amp; Spa Rehberi</h1>
    <p>Altınordu'daki salonumuzdan masaj çeşitleri, güncel fiyatlar, ağrı ve rahatlama üzerine yazılar.</p>
  </header>
  <main class="wrap" style="max-width:1080px">
    <div class="cards">{''.join(card(p) for p in posts)}</div>
  </main>
"""
    page += FOOTER
    (ROOT / "blog.html").write_text(page, encoding="utf-8", newline="\n")


def build_sitemap(posts):
    today = date.today().isoformat()
    rows = []
    for path, freq, prio in STATIC:
        lm = posts[0]["date"] if path == "blog.html" and posts else today
        rows.append((f"{SITE}/{path}", lm, freq, prio))
    for p in posts:
        rows.append((p["url"], p["updated"], "monthly", "0.8"))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lm, fr, pr in rows:
        xml.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lm}</lastmod>\n    <changefreq>{fr}</changefreq>\n    <priority>{pr}</priority>\n  </url>")
    xml.append("</urlset>\n")
    (ROOT / "sitemap.xml").write_text("\n".join(xml), encoding="utf-8", newline="\n")


def update_home(posts):
    """Ana sayfadaki 'Blogdan Son Yazılar' bölümünü son 3 yazıyla doldurur."""
    f = ROOT / "index.html"
    s = f.read_text(encoding="utf-8")
    e = html.escape
    items = "".join(
        f'<a href="/blog/{p["slug"]}.html" style="display:block;background:#fff;border-radius:20px;padding:26px;'
        f'box-shadow:0 4px 30px rgba(0,0,0,.06);border-left:5px solid #d4507a;text-decoration:none;color:#2a2a2a">'
        f'<span style="font-size:11px;color:#e8789a;font-weight:700;letter-spacing:1px;text-transform:uppercase">{tr_date(p["date"])}</span>'
        f'<h3 style="font-family:\'Cormorant Garamond\',serif;font-size:24px;line-height:1.25;margin:8px 0">{e(p["title"])}</h3>'
        f'<p style="font-size:14px;color:#666">{e(p["description"])}</p></a>'
        for p in posts[:3])
    block = ('<!--BLOG-LIST-START--><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:22px">'
             + items + '</div><!--BLOG-LIST-END-->')
    s2 = re.sub(r"<!--BLOG-LIST-START-->.*?<!--BLOG-LIST-END-->", lambda m: block, s, flags=re.S)
    if s2 != s:
        f.write_text(s2, encoding="utf-8", newline="")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    posts = load_posts()
    for p in posts:
        build_post(p, posts)
    build_index(posts)
    build_sitemap(posts)
    update_home(posts)
    print(f"{len(posts)} yazı üretildi: " + ", ".join(p["slug"] for p in posts))
