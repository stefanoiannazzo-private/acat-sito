#!/usr/bin/env python3
"""Copia in site/ solo i file che il sito pubblicato usa davvero (pagine, css, js, immagini).
site/ è la cartella che va sul server: la carica il workflow GitHub Actions via FTP."""
import hashlib, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# --statico: versione solo vetrina per un altro dominio (niente preventivatore, pannello, API) in site-statico/
STATICO = "--statico" in sys.argv
OUT = os.path.join(ROOT, "site-statico" if STATICO else "site")
if STATICO:
    tmp = tempfile.mkdtemp(prefix="acat-statico-")
    shutil.copytree(ROOT, tmp, dirs_exist_ok=True, ignore=shutil.ignore_patterns("site", "site-statico", ".git", ".taste-skill", "shots", "node_modules", "app", "admin", "api", "tests"))
    subprocess.run([sys.executable, "build.py"], cwd=tmp, check=True, env={**os.environ, "ACAT_STATICO": "1"}, stdout=subprocess.DEVNULL)
    os.chdir(tmp)
else:
    os.chdir(ROOT)
PAGES = ["index.html", "chi-siamo.html", "servizi.html", "contatti.html", "privacy.html", "cookie.html", "credits.html", "assicurazione-auto-moto.html", "assicurazione-casa-famiglia.html", "assicurazione-vita-impresa.html", "passaggio-di-proprieta.html", "immatricolazioni.html", "patenti.html", "preventivo-rc-auto.html", "preventivo-polizze.html"]
EXTRA_ROOT = ["preventivo.php"]
EXTRA = ["favicon.svg", "share.jpg", "robots.txt", ".htaccess", "preventivo.php", "sitemap.php",
         "vendor/fonts/fonts.css", "vendor/fonts/instrument-sans-latin.woff2", "vendor/fonts/instrument-serif-latin.woff2",
         "vendor/fonts/OFL-InstrumentSans.txt", "vendor/fonts/OFL-InstrumentSerif.txt",
         "vendor/gsap/gsap.min.js", "vendor/gsap/ScrollTrigger.min.js",
         "assets/moments/lib.js", "assets/moments/moments.js"]
EXTRA += [f"assets/moments/{m}/moment.{e}" for m in ("photo-chapters", "picture-develops", "pinned-chapters", "word-highlight") for e in ("css", "js")]
# preventivatore: codice PHP, pannello admin e API (mai la configurazione locale con le password)
if STATICO:
    PAGES = [p for p in PAGES if not p.startswith("preventivo-")]
for _d in (() if STATICO else ("app", "admin", "api")):
    for _root, _dirs, _files in os.walk(_d):
        _dirs[:] = [x for x in _dirs if x != "vendor"]  # le librerie le installa la pubblicazione automatica
        for _f in _files:
            _p = os.path.join(_root, _f)
            if _p != os.path.join("app", "config.php") and not _f.endswith((".pyc", ".DS_Store")):
                EXTRA.append(_p)
if not STATICO:
    EXTRA += ["assets/preventivo.js", "assets/preventivo-polizze.js", "il-tuo-preventivo.php", "assets/email/logo-acat.png"]

refs = set()
for p in PAGES:
    t = open(p, encoding="utf-8").read()
    refs |= set(re.findall(r'(?:src|href)="([^"#:?]+)"', t))
    for m in re.findall(r'srcset="([^"]+)"', t):
        refs |= {part.strip().split(" ")[0] for part in m.split(",")}
refs = {r for r in refs if not r.startswith(("http", "mailto", "tel")) and not r.endswith(".html")}
files = sorted(set(PAGES) | refs | {e for e in EXTRA if os.path.exists(e)})
missing = [f for f in files if not os.path.exists(f)]
if missing:
    raise SystemExit("File mancanti: " + ", ".join(missing))

shutil.rmtree(OUT, ignore_errors=True)
for f in files:
    d = os.path.join(OUT, f)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copy2(f, d)
# sul server niente risorse esterne: font e GSAP dal sito stesso
FONT_LINKS = re.compile(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\s*<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">')
for p in PAGES:
    d = os.path.join(OUT, p)
    t = open(d, encoding="utf-8").read()
    t = FONT_LINKS.sub('<link rel="preload" href="vendor/fonts/instrument-sans-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="vendor/fonts/fonts.css">', t)
    t = t.replace("https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/", "vendor/gsap/")
    # numero di versione su css e js: a ogni pubblicazione il browser scarica i file cambiati
    def _ver(m):
        f = os.path.join(OUT, m.group(2))
        if not os.path.exists(f):
            return m.group(0)
        h = hashlib.md5(open(f, "rb").read()).hexdigest()[:8]
        return f'{m.group(1)}="{m.group(2)}?v={h}"'
    t = re.sub(r'(href|src)="((?:assets|vendor)/[^"?]+\.(?:css|js))"', _ver, t)
    if STATICO:
        # informativa privacy senza le parti del preventivatore e della scheda clienti
        t = re.sub(r'\s*<p><strong>(Preventivatore RC auto e moto|Clienti)\.</strong>.*?</p>', '', t, flags=re.S)
        t = t.replace("inviate dal modulo e dal preventivatore", "inviate dal modulo")
        t = re.sub(r'; se diventi nostro cliente, i dati della scheda sono conservati[^,]*,[^;.]*', '', t)
        if "preventivo-rc-auto" in t or "preventivo-polizze" in t:
            raise SystemExit(f"{p}: collegamenti al preventivatore rimasti nella versione statica")
    if "googleapis" in t or "cdnjs" in t:
        raise SystemExit(f"{p}: risorse esterne rimaste")
    open(d, "w", encoding="utf-8").write(t)
print(f"{os.path.basename(OUT)}/: {len(files)} file, {sum(os.path.getsize(f) for f in files) // 1024} KB")
