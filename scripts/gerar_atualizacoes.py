#!/usr/bin/env python3
"""Gera /atualizacoes/, páginas individuais, seção da home e sitemap a partir de atualizacoes/dados.json.

Sincronização: ler as postagens LIVE do Perfil da Empresa pelo sistema RSA,
acrescentar as novas em dados.json (mais recentes primeiro) e rodar este script.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://www.bubbleboxtaubate.com.br"
WHATS = "https://wa.me/5512992228266?text=Ol%C3%A1%21+Gostaria+de+saber+mais+sobre+a+Bubble+Box+Taubat%C3%A9."
MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]

def data_br(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m)-1]} de {a}"

CSS = """
:root{--primary:#542360;--primary-dark:#3a1643;--secondary:#029FA9;--soft:#F4EFF9;--aqua:#E6F6F7;--turquoise-dark:#02737C;--border:#E6E4EF;--text:#2B2430;--muted:#6B6472}
*{box-sizing:border-box}body{margin:0;padding-top:80px;font-family:Poppins,system-ui,sans-serif;color:var(--text);background:#fff;line-height:1.65}@media(min-width:640px){body{padding-top:96px}}
a{color:var(--primary);text-decoration:none}a:hover{color:var(--secondary)}
.wrap{max-width:1200px;margin:0 auto;padding:0 20px}@media(min-width:1024px){.wrap{padding:0 40px}}
.hero{background:radial-gradient(circle at 90% 15%,rgba(2,159,169,.16) 0 80px,transparent 81px),radial-gradient(circle at 8% 90%,rgba(84,35,96,.10) 0 56px,transparent 57px),linear-gradient(120deg,var(--soft),#fff 48%,var(--aqua));padding:56px 0 40px}
.hero h1,article h1{font-family:'Bebas Neue',Poppins,sans-serif;font-weight:400;letter-spacing:.5px;color:var(--primary);background:linear-gradient(100deg,var(--primary-dark) 10%,var(--primary) 45%,var(--turquoise-dark) 95%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-size:clamp(38px,6vw,58px);line-height:1.05;margin:0 0 12px}
.lead{color:var(--muted);max-width:720px;margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:26px;padding:44px 0 64px}
.card{border:1px solid var(--border);border-top:4px solid rgba(84,35,96,.35);border-radius:20px;overflow:hidden;background:#fff;display:flex;flex-direction:column;transition:box-shadow .2s,transform .2s}
.card:hover{box-shadow:0 14px 34px rgba(84,35,96,.14);transform:translateY(-3px)}
.card img{width:100%;aspect-ratio:4/5;object-fit:contain;display:block;background:linear-gradient(120deg,var(--soft),#fff 48%,var(--aqua))}
.card .body{padding:20px;display:flex;flex-direction:column;gap:8px;flex:1}
.card time{font-size:13px;color:var(--secondary);font-weight:600;text-transform:uppercase;letter-spacing:.4px}
.card h2{font-size:19px;line-height:1.35;margin:0;color:var(--primary-dark)}
.card p{margin:0;color:var(--muted);font-size:15px;flex:1}
.card:nth-child(even){border-top-color:rgba(2,159,169,.55)}
.badge{display:inline-block;background:linear-gradient(120deg,var(--primary),var(--turquoise-dark));color:#fff;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;width:fit-content}
article{max-width:780px;margin:0 auto;padding:44px 20px 64px}
article img.hero-img{width:100%;max-width:700px;max-height:460px;margin-left:auto;margin-right:auto;object-fit:contain;background:linear-gradient(120deg,var(--soft),#fff 48%,var(--aqua));border:5px solid #fff;box-shadow:16px 16px 0 rgba(2,159,169,.20),-12px -12px 0 rgba(84,35,96,.14),0 24px 44px rgba(58,22,67,.16);border-radius:20px;margin:26px 0;display:block}
article time{color:var(--secondary);font-weight:600;font-size:14px;text-transform:uppercase;letter-spacing:.4px}
article p{margin:0 0 18px;font-size:17px}
.cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:34px}
.btn{display:inline-block;background:linear-gradient(120deg,var(--primary),var(--turquoise-dark));color:#fff;font-weight:700;padding:14px 26px;border-radius:14px}
.btn:hover{background:var(--secondary);color:#fff}
.btn.ghost{background:#fff;color:var(--turquoise-dark);border:2px solid var(--secondary)}
.crumb{font-size:14px;color:var(--muted);margin-bottom:14px}
@media(max-width:640px){.grid{grid-template-columns:1fr;gap:16px;padding:28px 0 44px}.card{flex-direction:row}.card img{width:112px;aspect-ratio:3/4;flex-shrink:0;align-self:stretch;height:auto}.card .body{padding:14px 16px}.card p{display:none}.card h2{font-size:16px}.card time{font-size:11px}}
"""

# Header, rodapé, estilo e config do Tailwind vêm da home, para as páginas
# de atualizações ficarem idênticas e acompanharem qualquer mudança nela.
_HOME = (ROOT / "index.html").read_text()
def _trecho(padrao):
    m = re.search(padrao, _HOME, re.S)
    return m.group(0) if m else ""
HOME_TAILWIND = _trecho(r"<script>\s*tailwind\.config.*?</script>")
HOME_STYLE = _trecho(r"<style>.*?</style>")
HOME_HEADER = _trecho(r'<header id="main-header".*?</header>').replace('href="#', 'href="/#')
HOME_FOOTER = _trecho(r"<footer.*?</footer>").replace('href="#', 'href="/#')
MENU_SCRIPT = """<script>
const header=document.getElementById('main-header');
window.addEventListener('scroll',()=>{header.classList.toggle('scrolled-header',window.scrollY>50)});
const btn=document.getElementById('mobile-menu-btn'),nav=document.getElementById('mobile-navigation');
btn.addEventListener('click',()=>{const open=nav.classList.toggle('hidden')===false;btn.setAttribute('aria-expanded',open);document.getElementById('menu-icon-open').classList.toggle('hidden',open);document.getElementById('menu-icon-close').classList.toggle('hidden',!open)});
</script>"""


def shell(title, description, canonical, body, og_image=None, schema=None):
    og = f'<meta property="og:image" content="{html.escape(og_image)}">' if og_image else ""
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#542360">
<link rel="icon" href="/favicon.ico">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
{og}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<script src="https://cdn.tailwindcss.com"></script>
{HOME_TAILWIND}
{HOME_STYLE}
<style>{CSS}</style>
{ld}
</head>
<body class="bg-white text-text font-sans antialiased">
{HOME_HEADER}
{body}
{HOME_FOOTER}
{MENU_SCRIPT}
</body>
</html>
"""

def card(item):
    badge = '<span class="badge">Promoção</span>' if item.get("topicType") == "OFFER" else ""
    return f"""<a class="card" href="/atualizacoes/{item['slug']}/">
<img src="{html.escape(item['image'])}" alt="{html.escape(item['title'])}" loading="lazy">
<div class="body">{badge}<time datetime="{item['date']}">{data_br(item['date'])}</time>
<h2>{html.escape(item['title'])}</h2><p>{html.escape(item['excerpt'])}</p></div></a>"""

def main():
    items = json.loads((ROOT / "atualizacoes" / "dados.json").read_text())
    items.sort(key=lambda i: i["date"], reverse=True)

    index_body = f"""<section class="hero"><div class="wrap">
<h1>Atualizações da lavanderia Bubble Box Taubaté</h1>
<p class="lead">Promoções, dicas para cuidar das suas roupas e novidades da nossa lavanderia self-service 24 horas no Centro de Taubaté, dentro do Posto Petroval.</p>
</div></section>
<main class="wrap"><div class="grid">
{chr(10).join(card(i) for i in items)}
</div></main>"""
    index_schema = {
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": "Atualizações da lavanderia Bubble Box Taubaté",
        "url": f"{SITE}/atualizacoes/",
        "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "url": f"{SITE}/atualizacoes/{i['slug']}/", "name": i["title"]}
            for n, i in enumerate(items)]},
    }
    (ROOT / "atualizacoes" / "index.html").write_text(shell(
        "Atualizações | Bubble Box Taubaté, lavanderia self-service 24h",
        "Promoções, dicas e novidades da Bubble Box Taubaté, lavanderia self-service 24 horas no Centro de Taubaté. Lave e seque roupas, edredons e uniformes.",
        f"{SITE}/atualizacoes/", index_body,
        og_image=items[0]["image"] if items else None, schema=index_schema))

    for item in items:
        paras = "\n".join(f"<p>{html.escape(p.strip())}</p>" for p in item["body"].split("\n\n") if p.strip())
        offer = ""
        if item.get("topicType") == "OFFER" and item.get("offerUntil"):
            offer = f'<p><span class="badge">Promoção válida até {data_br(item["offerUntil"])}</span></p>'
        google = f'<a class="btn ghost" href="{html.escape(item["googleUrl"])}" target="_blank" rel="noopener">Ver no Google</a>' if item.get("googleUrl") else ""
        body = f"""<article>
<div class="crumb"><a href="/">Início</a> › <a href="/atualizacoes/">Atualizações</a></div>
<time datetime="{item['date']}">{data_br(item['date'])}</time>
<h1>{html.escape(item['title'])}</h1>
{offer}
<img class="hero-img" src="{html.escape(item['image'])}" alt="{html.escape(item['title'])}">
{paras}
<div class="cta">
<a class="btn" href="{WHATS}" target="_blank" rel="noopener">Falar no WhatsApp</a>
{google}
<a class="btn ghost" href="/atualizacoes/">Todas as atualizações</a>
</div>
<p style="margin-top:30px">Conheça também <a href="/#como-funciona">como funciona a lavanderia self-service</a>, <a href="/#servicos">o que você pode lavar</a> e <a href="/#localizacao">onde fica a Bubble Box Taubaté</a>.</p>
</article>
<section class="wrap" style="padding-bottom:64px">
<h2 style="color:var(--primary);font-size:26px">Outras atualizações</h2>
<div class="grid" style="padding:10px 0 0">
{chr(10).join(card(o) for o in [x for x in items if x["slug"] != item["slug"]][:3])}
</div>
</section>"""
        schema = {
            "@context": "https://schema.org", "@type": "BlogPosting",
            "headline": item["title"], "datePublished": item["date"],
            "image": item["image"], "description": item["excerpt"],
            "mainEntityOfPage": f"{SITE}/atualizacoes/{item['slug']}/",
            "author": {"@type": "Organization", "name": "Bubble Box Taubaté"},
            "publisher": {"@type": "Organization", "name": "Bubble Box Taubaté"},
        }
        page_dir = ROOT / "atualizacoes" / item["slug"]
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(shell(
            f"{item['title']} | Bubble Box Taubaté", item["excerpt"][:155],
            f"{SITE}/atualizacoes/{item['slug']}/", body,
            og_image=item["image"], schema=schema))

    urls = [(f"{SITE}/", items[0]["date"] if items else None), (f"{SITE}/atualizacoes/", items[0]["date"] if items else None)]
    urls += [(f"{SITE}/atualizacoes/{i['slug']}/", i["date"]) for i in items]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in urls:
        sitemap.append(f"  <url><loc>{url}</loc>" + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") + "</url>")
    sitemap.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n")

    home = (ROOT / "index.html").read_text()
    cards = "\n".join(
        f"""<a href="/atualizacoes/{i['slug']}/" class="block bg-white border border-border rounded-3xl overflow-hidden shadow-sm hover:shadow-lg transition-all">
<img src="{html.escape(i['image'])}" alt="{html.escape(i['title'])}" loading="lazy" class="w-full aspect-[4/3] object-cover">
<div class="p-6"><p class="text-sm font-semibold" style="color:#029FA9">{data_br(i['date'])}</p>
<h3 class="text-lg font-bold mt-1" style="color:#3a1643">{html.escape(i['title'])}</h3>
<p class="ds-body mt-2">{html.escape(i['excerpt'])}</p></div></a>"""
        for i in items[:3])
    home = re.sub(r"(<!-- ATUALIZACOES:INICIO -->).*?(<!-- ATUALIZACOES:FIM -->)",
                  lambda m: m.group(1) + "\n" + cards + "\n" + m.group(2), home, flags=re.S)
    ig_grid = "\n".join(
        f'                            <a href="https://www.instagram.com/bubbleboxtaubate/" target="_blank" rel="noopener" aria-label="Ver no Instagram: {html.escape(i["title"])}"><img src="{html.escape(i["image"])}" alt="{html.escape(i["title"])}" loading="lazy" class="w-full aspect-square object-cover"></a>'
        for i in items[:6])
    home = re.sub(r"(<!-- IG_GRID:INICIO -->).*?(<!-- IG_GRID:FIM -->)",
                  lambda m: m.group(1) + "\n" + ig_grid + "\n" + m.group(2), home, flags=re.S)
    (ROOT / "index.html").write_text(home)
    print(f"{len(items)} atualizações geradas, sitemap com {len(urls)} URLs")

if __name__ == "__main__":
    main()
