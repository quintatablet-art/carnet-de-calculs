"""Fabrique www/index.html (la page de l'app iPhone) à partir de ../calculatrice.html.

À relancer chaque fois que calculatrice.html change :
    python outils/construire-page.py

Différences avec la page publiée sur Claude :
- page HTML complète (en-tête, réglage d'écran pour iPhone, marges de l'encoche) ;
- polices du système (San Francisco sur iPhone) au lieu de Google Fonts,
  pour que l'app marche sans internet.
"""
import re
from pathlib import Path

projet = Path(__file__).resolve().parent.parent
source = projet.parent / "calculatrice.html"
cible = projet / "www" / "index.html"

html = source.read_text(encoding="utf-8")

# Retire ce qui ne sert qu'à la page Claude ou qui demande internet
html = re.sub(r'<meta charset="utf-8">\s*', "", html)
html = re.sub(r'<meta name="claude:[^>]*>\s*', "", html)
html = re.sub(r'<link [^>]*fonts\.googleapis\.com[^>]*>\s*', "", html)
html = re.sub(r"<title>.*?</title>\s*", "", html, flags=re.S)

# Polices du système
html = re.sub(r'--f-display:[^;]*;', '--f-display:-apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, sans-serif;', html)
html = re.sub(r'--f-ui:[^;]*;', '--f-ui:-apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif;', html)

fin_style = html.index("</style>") + len("</style>")
tete, corps = html[:fin_style], html[fin_style:]

entete = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
<meta name="format-detection" content="telephone=no">
<title>Carnet de calculs</title>
<style>
/* Base de l'app : marges de l'encoche et de la barre du bas, pas de zoom ni de rebond */
:root{color-scheme:light; box-sizing:border-box; padding-top:env(safe-area-inset-top, 0px); padding-bottom:env(safe-area-inset-bottom, 0px); -webkit-text-size-adjust:100%}
body{margin:0; font-size:14px; overscroll-behavior:none; -webkit-user-select:none; user-select:none}
input, textarea, .page-text, .share-text{-webkit-user-select:text; user-select:text}
img{max-width:100%}
</style>
"""

page = entete + tete.strip() + "\n</head>\n<body>\n" + corps.strip() + "\n</body>\n</html>\n"
cible.parent.mkdir(parents=True, exist_ok=True)
cible.write_text(page, encoding="utf-8")
print("Page de l'app écrite :", cible)
