#!/usr/bin/env python3
"""Generates the static site for getvibetoolsai.com into the repo root.

Run:  python3 -B _src/build.py
No dependencies. Only third-party request in the output: Cloudflare Web Analytics (cookieless). No fonts or other scripts from other hosts.
"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from products import COLLECTIONS, STORE  # noqa: E402
from stripe_links import STRIPE_LINKS
from signup_forms import SIGNUP, ML_ACCOUNT  # noqa: E402
from details import DETAILS, FREE, FREE_LEDE  # noqa: E402
from legal import PRIVACY_EN, TERMS_EN, TERMS_PL  # noqa: E402
from legal_pl import PRIVACY_PL  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOMAIN = "https://getvibetoolsai.com"
SIZES = json.loads((pathlib.Path(__file__).parent / "imgsizes.json").read_text())
EMAIL = "hello@getvibetoolsai.com"
SELLER = ("VibeToolsAI is the trading name of GreenGastro Seweryn Bałchan, NIP 5170419982, "
          "P.O. Box 419, ul. Asnyka 9, 35-001 Rzeszów, Poland")
SELLER_PL = ("VibeToolsAI to marka firmy GreenGastro Seweryn Bałchan, NIP 5170419982, "
             "skrytka pocztowa 419, ul. Asnyka 9, 35-001 Rzeszów")
e = html.escape

# ------------------------------------------------------------------ catalogue

PRODUCTS = {}  # slug -> dict(name, price, lang, coll, color, free, text, formats)
for c in COLLECTIONS:
    for p in c["products"]:
        PRODUCTS[p["slug"]] = {**p, "lang": c["lang"], "coll": c["id"], "tab": c["tab"], "color": c["color"], "free": False}
    for f in c.get("free", []):
        name, lang, text, upsell = FREE[f["slug"]]
        PRODUCTS[f["slug"]] = {"slug": f["slug"], "name": name, "price": "Free" if lang == "en" else "Za darmo",
                               "formats": ["PDF"] if "xlsx" not in text.lower() else ["Spreadsheet"],
                               "text": text, "lang": lang, "coll": c["id"], "tab": c["tab"], "color": c["color"],
                               "free": True, "upsell": upsell}
PRODUCTS["free-tax-set-aside-calculator"]["formats"] = ["Excel", "Google Sheets"]
PRODUCTS["free-ksef-licznik-10k"]["formats"] = ["Arkusz", "PDF"]


def purl(slug):
    return (f"/pl/produkty/{slug}/" if PRODUCTS[slug]["lang"] == "pl" else f"/products/{slug}/")


def buy_url(slug, campaign):
    if slug in STRIPE_LINKS:
        return f"{STRIPE_LINKS[slug]}?utm_source=getvibetoolsai&utm_medium=website&utm_campaign={campaign}"
    return f"{STORE}{slug}?utm_source=getvibetoolsai&utm_medium=website&utm_campaign={campaign}"


def img(name, alt, cls="", eager=False, sizes="(max-width: 40rem) 50vw, 18rem"):
    w, h = SIZES.get(name, (640, 829))
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img class="{cls}" src="/assets/p/{name}.jpg" width="{w}" height="{h}" alt="{e(alt)}" {load}>')


def cover(slug):
    return f"{slug}-1" if f"{slug}-1" in SIZES else None


# ------------------------------------------------------------------ icons (inline SVG)

ICON = {
    "download": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m0 0-5-5m5 5 5-5M4 19h16" /></svg>',
    "print": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 8V3h10v5M7 17H4v-7h16v7h-3M7 14h10v7H7z" /></svg>',
    "sheet": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v16H4zM4 10h16M4 15h16M10 4v16" /></svg>',
    "lock": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 11h12v9H6zM8 11V8a4 4 0 0 1 8 0v3" /></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m20 20-4.5-4.5M10.5 17a6.5 6.5 0 1 1 0-13 6.5 6.5 0 0 1 0 13z" /></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 4 4 10-10" /></svg>',
}


# ------------------------------------------------------------------ layout

def page(*, path, lang, title, description, body, alt=None, image=None, jsonld=None, script=False):
    canonical = DOMAIN + path
    pl = lang == "pl"
    nav = ([("/pl/#sklep", "Sklep"), ("/pl/#ksef", "KSeF"), ("/pl/#ai-firma", "AI w firmie"), ("/", "English")] if pl else
           [("/#shop", "Shop"), ("/kept-kindly/", "Kept Kindly"), ("/#ai-prompts", "Prompt packs"), ("/pl/", "Po polsku")])
    nav_html = "".join(
        f'<a href="{h}"{" lang=en" if pl and h == "/" else (" lang=pl" if not pl and h == "/pl/" else "")}>{e(t)}</a>'
        for h, t in nav)
    alt_link = f'<link rel="alternate" hreflang="{"en" if pl else "pl"}" href="{DOMAIN}{alt}">' if alt else ""
    og_img = f'<meta property="og:image" content="{DOMAIN}/assets/p/{image}.jpg">' if image else ""
    # Product pages: og:type product + price, so Pinterest rich pins show the price.
    offer = (jsonld or {}).get("offers") if isinstance(jsonld, dict) else None
    if isinstance(offer, list):
        offer = offer[0] if offer else None
    og_type = "product" if offer else "website"
    og_price = (f'<meta property="product:price:amount" content="{offer["price"]}">\n'
                f'<meta property="product:price:currency" content="{offer["priceCurrency"]}">\n'
                f'<meta property="og:availability" content="instock">') if offer else ""
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    js = '<script src="/assets/shop.js?v=20261221" defer></script>' if script else ""
    if not pl:
        js += '<script src="/assets/bf.js" defer></script>'
    legal = ('<a href="/pl/polityka-prywatnosci/">Polityka prywatności</a><a href="/terms/#pl">Regulamin</a>' if pl else
             '<a href="/privacy/">Privacy policy</a><a href="/terms/">Terms</a>')
    disclaimer = ("Materiały mają charakter informacyjny i organizacyjny. Nie są poradą prawną, podatkową ani finansową." if pl else
                  "Planners, checklists and prompt packs are informational and organizational tools, not legal, tax or financial advice.")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="{lang}" href="{canonical}">
{alt_link}
<meta property="og:type" content="{og_type}">
{og_price}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="VibeToolsAI">
{og_img}
<meta name="p:domain_verify" content="cafecce7516f0ac8daa4d6f0feb5818b">
<meta name="theme-color" content="#ffffff">
<meta name="color-scheme" content="light">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
{ld}{js}
</head>
<body>
<a class="skip" href="#main">{"Przejdź do treści" if pl else "Skip to content"}</a>
<header class="masthead">
  <div class="wrap masthead-in">
    <a class="brand" href="{"/pl/" if pl else "/"}"><span class="brand-word">VibeTools<em>AI</em></span></a>
    <nav aria-label="{"Główna" if pl else "Main"}">{nav_html}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <div class="foot-brand"><a class="brand" href="{"/pl/" if pl else "/"}"><span class="brand-word">VibeTools<em>AI</em></span></a>
    <p>{"Pliki do pobrania: planery, arkusze i prompty." if pl else "Downloadable planners, spreadsheets and prompt packs."}</p></div>
    <div><p class="foot-seller">{e(SELLER_PL if pl else SELLER)}</p>
    <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <p>{e(disclaimer)}</p>
    <p class="foot-links">{legal}</p></div>
  </div>
</footer>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "9d51a0df89e349e8a72bfd030b526cf3"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


# ------------------------------------------------------------------ components

def card(slug, campaign):
    p = PRODUCTS[slug]
    pl = p["lang"] == "pl"
    cv = cover(slug)
    pic = img(cv, f'{"Okładka:" if pl else "Cover of"} {p["name"]}', "card-img flat" if slug == "before-after-legacy-bundle" else "card-img") if cv else ""
    badge = (f'<span class="badge badge-free">{"Za darmo" if pl else "Free"}</span>' if p["free"] else
             (f'<span class="badge badge-save">{"Oszczędzasz" if pl else "Save"} {"$10 vs separate" if slug == "before-after-legacy-bundle" else ""}</span>'
              if p.get("was") else ""))
    was = (f' <span class="was-note">({"osobno" if pl else "separately"} {e(p["was"])})</span>') if p.get("was") else ""
    search = e(f'{p["name"]} {p["text"]} {" ".join(p["formats"])} {p["tab"]}'.lower())
    return f"""<article class="card tab-{p["color"]}" data-cat="{p["coll"]}{" free" if p["free"] else ""}" data-q="{search}">
  <a class="card-link" href="{purl(slug)}">
    <div class="card-media">{pic}{badge}</div>
    <h3>{e(p["name"])}</h3>
  </a>
  <p class="card-meta">{e(" · ".join(p["formats"][:2]))}</p>
  <p class="card-price">{e(p["price"])}{was}</p>
</article>"""


def trust(pl=False):
    items = ([("download", "Natychmiastowe pobranie", "Pliki od razu po zapłacie"),
              ("print", "Do druku i do edycji", "PDF oraz arkusze Excel / Google"),
              ("lock", "Bezpieczna płatność", "Karta lub Apple Pay / Google Pay; podatki rozlicza Stripe"),
              ("sheet", "Twoje dane zostają u Ciebie", "Pliki bez śledzenia")] if pl else
             [("download", "Instant digital download", "Your files open right after payment"),
              ("print", "Print it or fill it in", "PDF in US Letter + A4, plus spreadsheets"),
              ("lock", "Secure checkout", "Secure Stripe checkout; price includes tax"),
              ("sheet", "Your details stay with you", "No tracking inside the files")])
    lis = "".join(f'<li>{ICON[i]}<span><strong>{e(a)}</strong>{e(b)}</span></li>' for i, a, b in items)
    return f'<ul class="trust" aria-label="{"Jak to działa" if pl else "How it works"}">{lis}</ul>'


def shop(slugs, pl=False, filters=None):
    cards = "\n".join(card(s, "pl-shop" if pl else "shop") for s in slugs)
    chips = "".join(f'<button type="button" class="chip{" is-on" if i == 0 else ""}" data-filter="{k}" aria-pressed="{"true" if i == 0 else "false"}">{e(v)}</button>'
                    for i, (k, v) in enumerate(filters))
    return f"""<section class="shop" id="{"sklep" if pl else "shop"}" aria-labelledby="shop-h">
  <div class="wrap">
    <div class="shop-head">
      <h2 id="shop-h">{"Wszystkie produkty" if pl else "All products"}</h2>
      <p class="shop-count" aria-live="polite"><span data-count>{len(slugs)}</span> {"produktów" if pl else "products"}</p>
    </div>
    <div class="chips" role="group" aria-label="{"Filtruj" if pl else "Filter"}">{chips}</div>
    <div class="grid" data-grid>
{cards}
    </div>
    <p class="empty" data-empty hidden>{"Nic nie pasuje. Wyczyść wyszukiwanie albo wybierz „Wszystko”." if pl else "Nothing matches. Clear the search or pick “All”."}</p>
  </div>
</section>"""


def searchbox(pl=False):
    return f"""<form class="search" role="search" action="#{"sklep" if pl else "shop"}" onsubmit="return false">
  <label class="sr" for="q">{"Szukaj produktów" if pl else "Search products"}</label>
  {ICON["search"]}<input id="q" type="search" data-search placeholder="{"Szukaj: KSeF, prompty, śniadania…" if pl else "Search planners, prompts, spreadsheets…"}" autocomplete="off">
  <button type="submit" class="btn search-btn" data-go>{"Szukaj" if pl else "Search"}</button>
</form>"""


def circles(items, pl=False):
    lis = "".join(f'<li><a href="#{"sklep" if pl else "shop"}" data-pick="{k}">'
                  f'<span class="circ">{img(cover(s), "", sizes="5rem")}</span>{e(t)}</a></li>' for k, t, s in items)
    return f'<ul class="circles" aria-label="{"Kategorie" if pl else "Categories"}">{lis}</ul>'


def fan(slugs, label):
    ims = "".join(f'<li style="--k:{i}">{img(cover(s), PRODUCTS[s]["name"], eager=(i == 0), sizes="14rem")}</li>' for i, s in enumerate(slugs))
    return f'<ul class="fan" aria-label="{e(label)}">{ims}</ul>'


# ------------------------------------------------------------------ pages

EN_ORDER = ["before-after-legacy-bundle", "kept-kindly-legacy-planner", "after-death-checklist", "executor-checklist",
            "kept-kindly-caregiver-binder",
            "realtor-ai-playbook", "loan-officer-ai-playbook", "local-business-ai-playbook", "teacher-ai-planner",
            "realtor-mini-25", "freelancer-tax-profit-tracker",
            "free-tax-set-aside-calculator", "listing-prompts-free", "free-realtor-prompts", "free-loan-officer-prompts",
            "free-small-business-prompts", "free-teacher-prompts", "oytvfx", "dmiiwi", "hlzeqi"]
PL_ORDER = ["fzjwvr", "zestaw-wdrozeniowy-ksef", "teczka-ksiegowy-ksef", "ksef-toolkit-jdg", "ai-w-malej-firmie",
            "agent-nieruchomosci-25-promptow", "paliwo-w-15-minut", "zdrowe-sniadania-sportowiec",
            "free-ksef-licznik-10k", "hwdanj", "ogloszenie-ktore-sprzedaje"]


def build_home():
    body = f"""
<section class="hero hero-shop">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <h1>Printable planners and AI prompt packs for the paperwork nobody teaches you.</h1>
      <p class="lede">Family records, estate checklists, freelancer tax sheets and ready-to-paste prompts for realtors,
      loan officers, teachers and local businesses. Buy once, download straight away, keep forever.</p>
      {searchbox()}
      {circles([("kept-kindly", "Family & legacy", "kept-kindly-legacy-planner"), ("ai-prompts", "AI prompt packs", "realtor-ai-playbook"),
                ("freelancer-money", "Freelancers", "free-tax-set-aside-calculator"), ("free", "Free", "oytvfx")])}
    </div>
    {fan(["kept-kindly-legacy-planner", "realtor-ai-playbook", "after-death-checklist", "loan-officer-ai-playbook"], "Product covers")}
  </div>
  <div class="wrap">{trust()}</div>
</section>

<section class="feature tab-plum" aria-labelledby="kk-h">
  <div class="wrap feature-in">
    <div class="feature-pages" aria-hidden="true">
      {img("kept-kindly-legacy-planner-p5", "", "pg pg-1")}
      {img("after-death-checklist-p5", "", "pg pg-2")}
      {img("executor-checklist-p18", "", "pg pg-3")}
    </div>
    <div class="feature-copy">
      <p class="kicker">New collection for the US &amp; Canada</p>
      <h2 id="kk-h">Kept Kindly: write it down once, so your family doesn’t have to guess.</h2>
      <p>A legacy planner for the life you have now, a checklist for the weeks after a death, and an executor’s tracker
      for settling the estate. 94 printable pages and three spreadsheets.</p>
      <ul class="ticks">
        <li>{ICON["check"]}Emergency summary, accounts, insurance, wishes and letters</li>
        <li>{ICON["check"]}Who to notify in the US and in Canada</li>
        <li>{ICON["check"]}Executor expense log with running totals</li>
      </ul>
      <p class="feature-cta"><a class="btn btn-lg" href="/kept-kindly/">See the planners</a>
      <span class="from">Bundle $32 <span class="was-note">(separately $42)</span></span></p>
    </div>
  </div>
</section>

{shop(EN_ORDER, filters=[("all", "All"), ("kept-kindly", "Family & legacy"), ("ai-prompts", "AI prompt packs"),
                         ("freelancer-money", "Freelancer money"), ("free", "Free")])}

<section class="plain" aria-labelledby="who-h" id="ai-prompts">
  <div class="wrap two">
    <div>
      <h2 id="who-h">Made by a small studio, checked by hand</h2>
      <p>VibeToolsAI is run by Seweryn Bałchan in Rzeszów, Poland. Drafts are written with the help of AI tools; every file
      is then tested and corrected by hand before it goes on sale, and each product says how AI was used.</p>
      <p>Something wrong with a file? Email <a href="mailto:{EMAIL}">{EMAIL}</a> and it will be fixed, replaced or refunded.
      Please describe the problem in words and never send pages you have filled in.</p>
    </div>
    <div>
      <h2>How buying works</h2>
      <ol class="steps">
        <li><strong>Pick a product</strong> and pay with secure Stripe checkout (card, Apple Pay, Google Pay and more).</li>
        <li><strong>Download the files</strong> from the folder that opens right after payment. Save them or bookmark the folder.</li>
        <li><strong>Print or open</strong> them in Excel, Google Sheets or Numbers.</li>
      </ol>
      <p><a href="/pl/" lang="pl">Produkty po polsku: KSeF, AI w firmie, sport</a></p>
    </div>
  </div>
</section>
"""
    return page(path="/", lang="en", alt="/pl/", script=True, image="kept-kindly-legacy-planner-1",
                title="VibeToolsAI: printable planners, spreadsheets and AI prompt packs",
                description="Kept Kindly legacy and after-death planners for the US and Canada, freelancer tax spreadsheets "
                            "and ChatGPT prompt packs for realtors, loan officers, teachers and local businesses.",
                body=body)


def build_pl():
    body = f"""
<section class="hero hero-shop">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <h1>Arkusze, ebooki i prompty dla JDG i małych firm.</h1>
      <p class="lede">Przygotuj firmę na obowiązkowy KSeF od 1 stycznia 2027, uporządkuj współpracę z księgową
      i oddaj powtarzalne teksty AI. Kupujesz raz, pliki pobierasz od razu.</p>
      {searchbox(True)}
      {circles([("ksef", "KSeF i JDG", "fzjwvr"), ("ai-firma", "AI w firmie", "ai-w-malej-firmie"),
                ("sport", "Jedzenie i sport", "paliwo-w-15-minut"), ("free", "Za darmo", "hwdanj")], True)}
    </div>
    {fan(["fzjwvr", "ai-w-malej-firmie", "paliwo-w-15-minut", "zestaw-wdrozeniowy-ksef"], "Okładki produktów")}
  </div>
  <div class="wrap">{trust(True)}</div>
</section>
{shop(PL_ORDER, True, filters=[("all", "Wszystko"), ("ksef", "KSeF i JDG"), ("ai-firma", "AI w firmie"),
                               ("sport", "Jedzenie i sport"), ("free", "Za darmo")])}
<section class="plain" id="ksef">
  <div class="wrap two">
    <div>
      <h2>KSeF bez nerwów</h2>
      <p>Od 1 stycznia 2027 każda faktura dla firm idzie przez KSeF. Zacznij od darmowego
      <a href="{purl("free-ksef-licznik-10k")}">licznika limitu</a>, przeczytaj
      <a href="{purl("fzjwvr")}">przewodnik krok po kroku</a>, a porządek trzymaj w
      <a href="{purl("zestaw-wdrozeniowy-ksef")}">zestawie wdrożeniowym</a>. Przepisy sprawdzamy co tydzień; każdy produkt
      podaje datę, na którą jest aktualny.</p>
    </div>
    <div id="ai-firma">
      <h2>Zakup i kontakt</h2>
      <p>Płatność obsługuje Stripe, który rozlicza sprzedaż i podatki jako pośrednik (merchant of record). Zapłacisz kartą
      albo przez Apple Pay / Google Pay. Po zapłacie od razu otwiera się folder z plikami, a potwierdzenie zakupu przychodzi e-mailem. Zgubiony link,
      pytania i problemy: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    </div>
  </div>
</section>
"""
    return page(path="/pl/", lang="pl", alt="/", script=True, image="fzjwvr-1",
                title="VibeToolsAI po polsku: KSeF dla JDG, AI w małej firmie",
                description="Zestaw wdrożeniowy KSeF, teczka dla księgowego, darmowy licznik limitu 10 000 zł, "
                            "50 procesów AI dla małej firmy i prompty dla agentów nieruchomości.",
                body=body)


def build_kept_kindly():
    q = [
        ("Is this a will or a legal document?",
         "No. Kept Kindly is an organizer. It helps you collect information and wishes in one place, but it does not "
         "replace a will, power of attorney or advice from a lawyer, accountant or financial adviser in your state or province."),
        ("Does it cover Canada as well as the US?",
         "Yes. The planners are written for households in both countries and remind you to check deadlines with local "
         "authorities, because rules differ by state and province."),
        ("Can I fill it in on a computer?",
         "Yes. Every planner comes with a spreadsheet (.xlsx) that opens in Excel, Google Sheets or Numbers, "
         "alongside the printable PDF in US Letter and A4."),
        ("Do you see what I write?",
         "No. The files have no tracking and no forms that send data. We recommend never writing down full passwords, PINs or account numbers."),
        ("What if something is wrong with a file?",
         f'Email <a href="mailto:{EMAIL}">{EMAIL}</a> within 14 days and we will fix, replace or refund it. Please do not send filled-in pages.'),
    ]
    faq = "".join(f"<details><summary>{e(a)}</summary><p>{b}</p></details>" for a, b in q)
    cards = "\n".join(card(s, "kept-kindly") for s in ["before-after-legacy-bundle", "kept-kindly-legacy-planner",
                                                         "after-death-checklist", "executor-checklist",
                                                         "kept-kindly-caregiver-binder", "hlzeqi"])
    body = f"""
<section class="hero hero-kk tab-plum">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="crumb"><a href="/">VibeToolsAI</a> / Kept Kindly</p>
      <h1>Write it down once, so your family doesn’t have to guess.</h1>
      <p class="lede">Printable planners and spreadsheets for households in the United States and Canada: one to record where
      everything is, one to coordinate care for an aging parent, and two to guide your family and executor after a death.</p>
      <p class="hero-cta"><a class="btn btn-lg" href="{buy_url("before-after-legacy-bundle", "kept-kindly-hero")}">Get all three for $32</a>
      <a class="link" href="#planners">Compare the planners</a></p>
    </div>
    {fan(["kept-kindly-legacy-planner", "after-death-checklist", "executor-checklist"], "Kept Kindly covers")}
  </div>
  <div class="wrap">{trust()}</div>
</section>
<section class="shop" id="planners" aria-labelledby="pl-h">
  <div class="wrap">
    <div class="shop-head"><h2 id="pl-h">Four planners, one for each stage</h2></div>
    <div class="grid grid-4">
{cards}
    </div>
  </div>
</section>
<section class="plain" aria-labelledby="stages-h">
  <div class="wrap">
    <h2 id="stages-h">Which one do I need?</h2>
    <ol class="stages">
      <li><strong>Before</strong><span>You want your partner or children to find everything easily one day.
      Start with the <a href="{purl("kept-kindly-legacy-planner")}">Legacy Planner</a>.</span></li>
      <li><strong>While caring</strong><span>You help look after an aging parent and the family needs to share what matters.
      Use the <a href="{purl("kept-kindly-caregiver-binder")}">Caregiver Binder</a>.</span></li>
      <li><strong>The first weeks</strong><span>Someone close has just died and you need to know what to do first.
      Use the <a href="{purl("after-death-checklist")}">After Death Checklist</a>.</span></li>
      <li><strong>Settling the estate</strong><span>You are the executor or helping one, and need to track tasks, assets
      and costs. Use the <a href="{purl("executor-checklist")}">Executor Checklist &amp; Expense Log</a>.</span></li>
    </ol>
    <div class="peek">
      <h3>A look inside</h3>
      <div class="peek-row">
        <figure>{img("kept-kindly-legacy-planner-p5", "Emergency quick-reference summary page")}<figcaption>Emergency summary</figcaption></figure>
        <figure>{img("kept-kindly-legacy-planner-p17", "Bank accounts page")}<figcaption>Bank accounts</figcaption></figure>
        <figure>{img("after-death-checklist-p5", "First 24–48 hours checklist page")}<figcaption>First 24–48 hours</figcaption></figure>
        <figure>{img("executor-checklist-p18", "Executor expense log page")}<figcaption>Executor expense log</figcaption></figure>
      </div>
    </div>
  </div>
</section>
<section class="plain faq" aria-labelledby="faq-h">
  <div class="wrap narrow"><h2 id="faq-h">Questions</h2>{faq}</div>
</section>
"""
    return page(path="/kept-kindly/", lang="en", image="kept-kindly-legacy-planner-1",
                title="Kept Kindly: legacy planner, after-death checklist (US + Canada)",
                description="Printable end-of-life planner, after death checklist for family and executor checklist with expense log. "
                            "PDF in US Letter and A4 plus Excel and Google Sheets spreadsheets.",
                body=body)


def price_number(p):
    s = p["price"].replace("$", "").replace("zł", "").strip()
    try:
        return float(s), ("PLN" if "zł" in p["price"] else "USD")
    except ValueError:
        return 0.0, ("PLN" if p["lang"] == "pl" else "USD")


def build_product(slug):
    p = PRODUCTS[slug]
    pl = p["lang"] == "pl"
    d = DETAILS.get(slug)
    if d:
        title, seo, lede, inside, specs, previews, note = (d["title"], d["seo"], d["lede"], d["inside"], d["specs"],
                                                          [x for x in d["previews"] if x in SIZES], d["note"])
    else:
        title, lede = p["name"], p["text"]
        seo = lede
        lede = FREE_LEDE.get(p["slug"], lede)
        inside, specs, note = [], p["formats"], ""
        previews = [x for x in (f"{slug}-1", f"{slug}-2") if x in SIZES]
    camp = f"product-{slug}"
    main = previews[0] if previews else None
    thumbs = "".join(
        f'<li><a href="/assets/p/{x}.jpg" data-swap="/assets/p/{x}.jpg">{img(x, f"{title}, {'podgląd strony' if pl else 'page preview'} {i + 1}", sizes="5rem")}</a></li>'
        for i, x in enumerate(previews)) if len(previews) > 1 else ""
    gallery = (f'<div class="gallery"><div class="gallery-main">{img(main, f"{title}, {'okładka' if pl else 'cover'}", "main-img", eager=True, sizes="(max-width: 52rem) 100vw, 34rem")}</div>'
               f'{"<ul class=thumbs>" + thumbs + "</ul>" if thumbs else ""}</div>') if main else ""
    was = (f' <span class="was-note">({"osobno" if pl else "separately"} {e(p["was"])})</span>') if p.get("was") else ""
    chips = "".join(f"<li>{e(s)}</li>" for s in specs)
    inside_html = ("<h2>" + ("Co jest w środku" if pl else "What’s inside") + "</h2><ul class=\"inside\">" +
                   "".join(f"<li>{ICON['check']}<span>{e(x)}</span></li>" for x in inside) + "</ul>") if inside else ""
    buy_label = ("Pobierz za darmo" if pl else "Get it free") if p["free"] else (("Kup teraz" if pl else "Buy now") if slug in STRIPE_LINKS else ("Kup na Gumroad" if pl else "Buy on Gumroad"))
    up = p.get("upsell")
    upsell = ""
    if up:
        u = PRODUCTS[up]
        upsell = (f'<p class="upsell">{"Pełna wersja:" if pl else "Want the full version?"} '
                  f'<a href="{purl(up)}">{e(u["name"])}</a> ({e(u["price"])})</p>')
    lang_req = ""
    if d and d.get("translate"):
        subj = f"{'Wersja językowa' if pl else 'Language version'}: {p['name']}"
        from urllib.parse import quote
        lang_req = (f'<p class="lang-req">{"Potrzebujesz wersji angielskiej albo w innym języku?" if pl else "Need it in Polish or another language?"} '
                    f'<a href="mailto:{EMAIL}?subject={quote(subj)}">{"Napisz do nas" if pl else "Ask us"}</a>. '
                    f'{"Przygotujemy wersję i wyślemy Ci e-mail, gdy będzie gotowa w sklepie." if pl else "We’ll prepare it and email you when it’s ready in the shop."}</p>')
    related = [s for s in (EN_ORDER if not pl else PL_ORDER) if PRODUCTS[s]["coll"] == p["coll"] and s != slug][:4]
    if len(related) < 4:
        related += [s for s in (EN_ORDER if not pl else PL_ORDER) if s not in related and s != slug][:4 - len(related)]
    rel = "\n".join(card(s, f"related-{slug}") for s in related)
    crumb_home = "/pl/" if pl else "/"
    dl = ("Natychmiastowe pobranie" if pl else "Instant digital download")
    pay = (("Bezpieczna płatność Stripe: karta, Apple Pay, Google Pay" if pl else "Secure Stripe checkout; price includes tax") if slug in STRIPE_LINKS
           else ("Płatność i podatki obsługuje Gumroad" if pl else "Secure checkout on Gumroad; sales tax handled for you"))
    if p["free"] or slug not in STRIPE_LINKS:
        delivery = ("Po zakupie Gumroad wysyła e-mail z linkiem do plików. Pliki są też w Twojej bibliotece Gumroad." if pl else
                    "After checkout Gumroad emails you a download link, and the files stay in your Gumroad library.")
    else:
        delivery = ("Po zapłacie od razu otwiera się folder z plikami. Zapisz je albo dodaj folder do zakładek. Potwierdzenie zakupu "
                    f"przychodzi e-mailem od Stripe. Zgubiony link? Napisz na {EMAIL}, wyślemy go ponownie." if pl else
                    "Right after payment your download folder opens. Save the files or bookmark the folder. Stripe emails your receipt. "
                    f"Lost the link? Email {EMAIL} and we’ll send it again.")
    signup_html = ""
    sf = SIGNUP.get(slug)
    if sf:
        base = f"https://assets.mailerlite.com/jsonp/{ML_ACCOUNT}/forms/"
        priv = "/pl/polityka-prywatnosci/" if pl else "/privacy/"
        direct = f' data-direct="{sf["direct"]}"' if sf.get("direct") else ""
        if sf.get("direct"):
            su_note = ("Plik pobierzesz od razu po zapisie. Jeśli zaznaczysz zgodę na maile, poprosimy też o potwierdzenie adresu." if pl
                    else "Your download opens right after you sign up. If you tick the box for emails, we’ll also ask you to confirm your address.")
        else:
            su_note = ("Link do pobrania przyjdzie e-mailem w ciągu minuty. Jeśli zaznaczysz zgodę na maile, najpierw poprosimy o potwierdzenie adresu." if pl
                    else "Your download link arrives by email within a minute. If you tick the box for emails, we’ll ask you to confirm your address first.")
        signup_html = f"""<form class="signup" data-ml-plain="{base}{sf['plain']}/subscribe" data-ml-consent="{base}{sf['consent']}/subscribe"{direct} novalidate>
          <label for="su-email">{"Twój e-mail" if pl else "Your email"}</label>
          <input id="su-email" type="email" name="email" required autocomplete="email" placeholder="{"ty@przyklad.pl" if pl else "you@example.com"}">
          <label class="su-consent"><input type="checkbox" name="consent"> <span>{e(sf["consent_text"])}</span></label>
          <button class="btn btn-lg btn-block" type="submit">{e(sf["button"])}</button>
          <p class="su-note">{su_note} <a href="{priv}">{"Polityka prywatności" if pl else "Privacy policy"}</a></p>
          <p class="su-msg" role="status" aria-live="polite"></p>
        </form>"""
        dl = ("Za darmo, wysyłka e-mailem" if pl else "Free, sent to your inbox") if not sf.get("direct") else ("Za darmo, pobranie od razu" if pl else "Free, instant download")
        pay = ("Bez spamu: inne maile tylko za Twoją zgodą" if pl else "No spam: other emails only if you opt in")
        delivery = ("Wpisz e-mail, a link do pobrania przyjdzie w ciągu minuty." if pl else
                    "Enter your email and your download link arrives within a minute.")
        if sf.get("direct"):
            delivery = ("Wpisz e-mail, a strona pobierania otworzy się od razu." if pl else
                        "Enter your email and the download page opens right away.")
    guarantee = ("Plik nie działa albo nie zgadza się z opisem? Napisz w ciągu 14 dni, poprawimy go lub zwrócimy pieniądze."
                 if pl else "File broken or not as described? Email within 14 days and we’ll fix, replace or refund it.")
    amount, cur = price_number(p)
    if amount > 0:  # paid only: matches the 14-day withdrawal right in /terms/ (owner approved 24 Dec 2026)
        guarantee += (" Konsumenci z UE mogą też odstąpić od umowy w ciągu 14 dni bez podania przyczyny."
                      if pl else " EU consumers can also withdraw from the purchase within 14 days without giving a reason.")
    ld = {"@context": "https://schema.org", "@type": "Product", "name": title, "description": seo,
          "image": f"{DOMAIN}/assets/p/{main}.jpg" if main else None,
          "brand": {"@type": "Brand", "name": "VibeToolsAI"},
          "offers": {"@type": "Offer", "price": f"{amount:.2f}", "priceCurrency": cur,
                     "availability": "https://schema.org/InStock", "url": f"{DOMAIN}{purl(slug)}"}}
    body = f"""
<section class="product tab-{p["color"]}">
  <div class="wrap">
    <p class="crumb"><a href="{crumb_home}">VibeToolsAI</a> / <a href="{crumb_home}#{"sklep" if pl else "shop"}">{e(p["tab"])}</a></p>
    <div class="product-in">
      {gallery}
      <div class="buybox">
        <p class="badge-line"><span class="badge">{ICON["download"]}{"Plik cyfrowy" if pl else "Digital download"}</span></p>
        <h1>{e(title)}</h1>
        <p class="lede">{e(lede)}</p>
        <p class="big-price">{e(p["price"])}{was}</p>
        {signup_html or f'<a class="btn btn-lg btn-block" href="{buy_url(slug, camp)}">{buy_label}</a>'}
        <ul class="specs">{chips}</ul>
        <ul class="assure">
          <li>{ICON["download"]}{dl}</li>
          <li>{ICON["lock"]}{pay}</li>
        </ul>
        {upsell}
        {lang_req}
      </div>
    </div>
  </div>
</section>
<section class="plain detail">
  <div class="wrap two two-wide">
    <div>{inside_html}</div>
    <div>
      <details open><summary>{"Jak to działa" if pl else "How it works"}</summary>
        <p>{delivery}</p></details>
      <details><summary>{"Zwroty" if pl else "Refunds"}</summary><p>{e(guarantee)}</p></details>
      {f'<details><summary>{"Ważne" if pl else "Good to know"}</summary><p>{e(note)}</p></details>' if note else ""}
      <details><summary>{"Sprzedawca" if pl else "Seller"}</summary><p>{e(SELLER_PL if pl else SELLER)}. <a href="mailto:{EMAIL}">{EMAIL}</a></p></details>
    </div>
  </div>
</section>
<section class="shop">
  <div class="wrap">
    <div class="shop-head"><h2>{"Więcej z tego sklepu" if pl else "More from this shop"}</h2></div>
    <div class="grid grid-4">
{rel}
    </div>
  </div>
</section>
"""
    return page(path=purl(slug), lang=p["lang"], image=main, jsonld=ld, script=True,
                title=(f"{title} · VibeToolsAI" if len(title) <= 55 else title), description=seo, body=body)


def build_legal(path, lang, title, description, content, alt=None):
    return page(path=path, lang=lang, title=title, description=description, alt=alt,
                body=f'<section class="plain legal"><div class="wrap narrow">{content}</div></section>')


def build_404():
    body = """<section class="hero"><div class="wrap narrow">
<h1>This page isn’t here.</h1>
<p class="lede">The link may be old. Go to the <a href="/#shop">shop</a>, the <a href="/kept-kindly/">Kept Kindly planners</a>
or the <a href="/pl/">Polish products</a>.</p></div></section>"""
    return page(path="/404.html", lang="en", title="Page not found · VibeToolsAI", description="Page not found.", body=body)


def build_thanks(pl=False):
    """Page shown after a subscriber clicks the confirmation link (MailerLite redirect). Auto-redirects to the shop."""
    path = "/pl/dziekujemy/" if pl else "/thanks/"
    target = "/pl/#sklep" if pl else "/#shop"
    picks = ["zestaw-wdrozeniowy-ksef", "teczka-ksiegowy-ksef", "ksef-toolkit-jdg"] if pl else \
            ["before-after-legacy-bundle", "kept-kindly-legacy-planner", "kept-kindly-caregiver-binder"]
    cards = "\n".join(card(s, "thanks") for s in picks if s in PRODUCTS)
    if pl:
        h1, lede = "Gotowe, zapis przyjęty!", "Twój darmowy plik jest już w drodze. Za chwilę znajdziesz go w skrzynce (zajrzyj też do spamu i zakładki Oferty)."
        cnt, go, stay, more = "Za <b id=t>10</b> s przeniesiemy Cię do sklepu.", "Przejdź teraz", "Zostań tutaj", "Może się przydać"
    else:
        h1, lede = "You’re in!", "Your free file is on its way. It will be in your inbox in a minute (check spam and the Promotions tab too)."
        cnt, go, stay, more = "Taking you to the shop in <b id=t>10</b> s.", "Go now", "Stay here", "You might also like"
    body = f"""<section class="hero"><div class="wrap narrow thanks">
<h1>{h1}</h1>
<p class="lede">{lede}</p>
<p class="countdown" id="cd">{cnt} <a class="btn" href="{target}">{go}</a> <button type="button" class="btn btn-ghost" id="stay">{stay}</button></p>
</div></section>
<section class="shop"><div class="wrap"><div class="shop-head"><h2>{more}</h2></div><div class="grid grid-3">
{cards}
</div></div></section>
<script>
(function () {{
  var n = 10, el = document.getElementById('t'), stop = false;
  document.getElementById('stay').addEventListener('click', function () {{ stop = true; document.getElementById('cd').hidden = true; }});
  var iv = setInterval(function () {{
    if (stop) {{ clearInterval(iv); return; }}
    n -= 1; if (el) el.textContent = n;
    if (n <= 0) {{ clearInterval(iv); location.href = '{target}'; }}
  }}, 1000);
}})();
</script>"""
    html = page(path=path, lang="pl" if pl else "en", title=("Dziękujemy" if pl else "Thank you") + " · VibeToolsAI",
                description=lede, body=body)
    return html.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)


def build_free_download():
    """Download page linked from the MailerLite delivery/welcome emails (no checkout, direct PDFs)."""
    path = "/free/where-it-all-is/"
    picks = ["before-after-legacy-bundle", "kept-kindly-legacy-planner", "kept-kindly-caregiver-binder"]
    cards = "\n".join(card(s, "free-download") for s in picks if s in PRODUCTS)
    body = f"""<section class="hero"><div class="wrap narrow thanks">
<h1>Your free sheet: Where It All Is</h1>
<p class="lede">One page, made to be printed and filled in by hand. Write <b>where</b> each paper is kept, never passwords or account numbers.</p>
<p class="countdown"><a class="btn btn-lg" href="/files/Where-It-All-Is-v1.0-Letter.pdf" download>Download (US Letter)</a>
<a class="btn btn-lg btn-ghost" href="/files/Where-It-All-Is-v1.0-A4.pdf" download>Download (A4)</a></p>
<p class="su-note">Informational and organizational only, not legal, tax or financial advice. Problems with the file? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section>
<section class="shop"><div class="wrap"><div class="shop-head"><h2>Want the whole family file in one place?</h2></div><div class="grid grid-3">
{cards}
</div></div></section>"""
    html = page(path=path, lang="en", title="Download: Where It All Is · VibeToolsAI",
                description="Download the free Where It All Is family document sheet.", body=body)
    return html.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)


def build_free_download_ksef():
    """PL download page for the free KSeF 10k counter (linked from the MailerLite delivery email)."""
    path = "/pl/darmowe/licznik-10k/"
    picks = ["zestaw-wdrozeniowy-ksef", "teczka-ksiegowy-ksef", "ksef-toolkit-jdg"]
    cards = "\n".join(card(s, "free-download-ksef") for s in picks if s in PRODUCTS)
    body = f"""<section class="hero"><div class="wrap narrow thanks">
<h1>Twój darmowy licznik limitu 10 000 zł + checklista KSeF</h1>
<p class="lede">Arkusz pilnuje limitu w 2026 r. (liczą się tylko faktury B2B; po przekroczeniu limit nie wraca), a checklista prowadzi przez przygotowanie do 1.01.2027. W paczce: arkusz SAMPLE i BLANK (.xlsx, działa w Google Sheets i Excelu), checklista PDF i instrukcja START_TUTAJ.</p>
<p class="countdown"><a class="btn btn-lg" href="/files/KSeF_Licznik_10k_pakiet-v2-2026-11-14.zip" download>Pobierz pakiet (ZIP)</a></p>
<p class="su-note">Narzędzie organizacyjne – nie stanowi porady podatkowej. Zweryfikuj z księgowym lub na ksef.podatki.gov.pl. Problem z plikiem? Napisz na <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section>
<section class="shop"><div class="wrap"><div class="shop-head"><h2>Cały KSeF w jednym miejscu</h2></div><div class="grid grid-3">
{cards}
</div></div></section>"""
    html = page(path=path, lang="pl", title="Pobierz: licznik limitu 10 000 zł + checklista KSeF · VibeToolsAI",
                description="Pobierz darmowy licznik limitu 10 000 zł i checklistę KSeF 2027.", body=body)
    return html.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)


def build_free_download_ai_test():
    """Download page for the free 10-Job AI Test (linked from the MailerLite delivery email)."""
    path = "/free/10-job-ai-test/"
    picks = [s for s in ("local-business-ai-playbook", "teacher-ai-planner") if s in PRODUCTS]
    cards = "\n".join(card(s, "free-download-ai-test") for s in picks)
    body = f"""<section class="hero"><div class="wrap narrow thanks">
<h1>Your free kit: The 10-Job AI Test</h1>
<p class="lede">Ten everyday business jobs, the prompts and 50 pass-or-fail checks. Open a <b>new chat</b>, paste the first prompt and count what passes.</p>
<p class="countdown"><a class="btn btn-lg" href="/files/The-10-Job-AI-Test-v1.0-Letter.pdf" download>Download (US Letter)</a>
<a class="btn btn-lg btn-ghost" href="/files/The-10-Job-AI-Test-v1.0-A4.pdf" download>Download (A4)</a></p>
<p class="su-note">If you ticked the box for emails, check your inbox for a confirmation link (check spam too). General information, not legal, tax or financial advice. Not affiliated with any AI provider. Problems with the file? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section>
<section class="shop"><div class="wrap"><div class="shop-head"><h2>Ready-made prompts for your work</h2></div><div class="grid grid-3">
{cards}
</div></div></section>"""
    html = page(path=path, lang="en", title="Download: The 10-Job AI Test · VibeToolsAI",
                description="Download the free 10-Job AI Test for small business.", body=body)
    return html.replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def main():
    write("index.html", build_home())
    write("kept-kindly/index.html", build_kept_kindly())
    write("pl/index.html", build_pl())
    urls = ["/", "/kept-kindly/", "/pl/", "/privacy/", "/pl/polityka-prywatnosci/", "/terms/"]
    for slug in PRODUCTS:
        write(purl(slug).strip("/") + "/index.html", build_product(slug))
        urls.append(purl(slug))
    write("privacy/index.html", build_legal("/privacy/", "en", "Privacy policy · VibeToolsAI",
                                           "How VibeToolsAI processes personal data.", PRIVACY_EN, alt="/pl/polityka-prywatnosci/"))
    write("pl/polityka-prywatnosci/index.html", build_legal("/pl/polityka-prywatnosci/", "pl", "Polityka prywatności · VibeToolsAI",
                                           "Jak VibeToolsAI przetwarza dane osobowe.", PRIVACY_PL, alt="/privacy/"))
    write("terms/index.html", build_legal("/terms/", "en", "Terms · VibeToolsAI",
                                         "Terms for using getvibetoolsai.com and buying VibeToolsAI products.", TERMS_EN + TERMS_PL))
    write("404.html", build_404())
    write("thanks/index.html", build_thanks())
    write("free/where-it-all-is/index.html", build_free_download())
    write("free/10-job-ai-test/index.html", build_free_download_ai_test())
    write("pl/dziekujemy/index.html", build_thanks(pl=True))
    write("pl/darmowe/licznik-10k/index.html", build_free_download_ksef())
    sm = "".join(f"<url><loc>{DOMAIN}{u}</loc></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    write("CNAME", "getvibetoolsai.com\n")
    write(".nojekyll", "")
    print(f"built {len(urls)} pages")


if __name__ == "__main__":
    main()
