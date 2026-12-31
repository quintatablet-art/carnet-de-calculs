# Fabrique les captures App Store (1206 x 2622, iPhone 6,1 et 6,3 pouces) à partir de www/index.html.
# Usage : python outils/faire-captures.py   (demande Edge et « pip install websockets »)
import asyncio, base64, json, os, shutil, subprocess, tempfile, time, urllib.request
import websockets

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RACINE, "www", "index.html")
SORTIE = os.path.join(RACINE, "captures-app-store")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9333


def calc(i, expr, value, label="", nl=None, steps=None):
    return {"id": i, "type": "calc", "expr": expr, "steps": steps or [], "value": value, "label": label, "nl": nl or {}}


now = int(time.time() * 1000)
J = 86400000
A = {"id": "sA", "name": "Salle de bain", "t": now, "entries": [
    calc("a1", "4.2 × 2.6 × 38.5", 420.42, "Carrelage", {"e0": "Longueur (m)", "e2": "Hauteur (m)", "e4": "Prix au m²", "p2": "Surface"}),
    calc("a2", "189 + 245 + 79.9", 513.9, "Meuble vasque", {"e0": "Meuble", "e2": "Vasque", "e4": "Robinet"}),
    calc("a3", "950 + 600", 1850, "Plomberie", {"e0": "Pose", "e2": "Fournitures", "r0": "Devis", "s0": "Évacuation"}, [{"op": "+", "n": 300}]),
    {"id": "a4", "type": "text", "text": "Demander 2 devis avant de choisir."},
]}
B = {"id": "sB", "name": "Budget du mois", "t": now - 3600000, "entries": [
    calc("b1", "1850 − 720 − 95", 1035, "Après loyer", {"e0": "Salaire", "e2": "Loyer", "e4": "Électricité"}),
    calc("b2", "62 × 4", 248, "Courses", {"e0": "Par semaine", "e2": "Semaines"}),
    calc("b3", "45 + 29.99 + 12", 86.99, "Abonnements", {"e0": "Téléphone + box", "e2": "Salle de sport", "e4": "Musique"}),
]}
C = {"id": "sC", "name": "Restaurant", "t": now - J, "entries": [
    calc("c1", "187.2 ÷ 6", 34.2, "Avec pourboire", {"e0": "Addition", "e2": "Personnes", "r0": "Par personne", "s0": "Pourboire"}, [{"op": "+", "n": 3}]),
]}
D = {"id": "sD", "name": "Voyage Lisbonne", "t": now - 5 * J, "entries": [
    calc("d1", "2 × 89 + 4 × 75", 478, "Vols + hôtel", {"e0": "Billets", "e2": "Prix", "e4": "Nuits", "e6": "Prix / nuit"}),
]}
# les notes ont été écrites il y a quelques jours : l'étiquette affiche le jour
for feuille in (A, B, C, D):
    for e in feuille["entries"]:
        if e["type"] == "calc":
            e["t"] = now - 6 * J
            e["nt"] = {k: now - 6 * J for k in list(e["nl"]) + ["L"]}

HAUT = "document.getElementById('roll').scrollTop=0;"
SCENES = [
    ("1-feuille", "sA", "light", HAUT),
    # un calcul court, qui tient en entier au-dessus du bandeau
    ("2-modifier-nombre", "sB", "light", "document.querySelector('.n.tap[data-id=b2][data-k=e][data-i=\"0\"]').click();"
     "requestAnimationFrame(()=>{var r=document.getElementById('roll'),e=document.querySelector('.entry[data-id=b2]');r.scrollTop+=e.getBoundingClientRect().top-r.getBoundingClientRect().top;});"),
    ("3-budget-sombre", "sB", "dark", HAUT),
    ("4-feuilles", "sA", "light", HAUT + "document.getElementById('open-drawer').click();"),
    ("5-image-feuille", "sA", "light", "document.getElementById('m-capture').click();"),
]


async def main():
    html = open(APP, encoding="utf-8").read()
    i = html.index("<script>")
    tmp = tempfile.mkdtemp(prefix="captures-")
    os.makedirs(SORTIE, exist_ok=True)
    edge = subprocess.Popen([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--remote-debugging-port={PORT}",
                             "--user-data-dir=" + os.path.join(tmp, "profil"), "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
                break
            except Exception:
                time.sleep(0.2)
        url = next(t["webSocketDebuggerUrl"] for t in tabs if t["type"] == "page")
        async with websockets.connect(url, max_size=None) as ws:
            n = 0

            async def cmd(method, **params):
                nonlocal n
                n += 1
                await ws.send(json.dumps({"id": n, "method": method, "params": params}))
                while True:
                    msg = json.loads(await ws.recv())
                    if msg.get("id") == n:
                        if "error" in msg:
                            raise RuntimeError(msg["error"])
                        return msg.get("result", {})

            await cmd("Page.enable")
            await cmd("Emulation.setDeviceMetricsOverride", width=402, height=874, deviceScaleFactor=3, mobile=True)
            for nom, active, theme, action in SCENES:
                etat = json.dumps({"activeId": active, "sheets": [A, B, C, D]}, ensure_ascii=False)
                # marges de l'encoche et de la barre du bas, comme sur l'iPhone
                avant = ("<style>:root{padding-top:54px !important; padding-bottom:30px !important}"
                         ".overlay.viewer{padding-top:66px !important} .drawer{padding-top:70px !important; padding-bottom:46px !important}</style>"
                         "<script>localStorage.clear();localStorage.setItem('calc-feuilles-v4'," + json.dumps(etat, ensure_ascii=False) +
                         ");localStorage.setItem('calc-astuce-nombre','1');localStorage.setItem('calc-langue','fr');"
                         "document.documentElement.dataset.theme='" + theme + "';</script>")
                p = os.path.join(tmp, nom + ".html")
                open(p, "w", encoding="utf-8").write(html[:i] + avant + html[i:])
                await cmd("Page.navigate", url="file:///" + p.replace("\\", "/"))
                await asyncio.sleep(1)
                r = await cmd("Runtime.evaluate", expression=action)
                if "exceptionDetails" in r:
                    raise RuntimeError(nom + " : " + str(r["exceptionDetails"]))
                await asyncio.sleep(0.7)
                await cmd("Runtime.evaluate", expression="document.getElementById('toast').hidden=true")
                image = await cmd("Page.captureScreenshot", format="png")
                open(os.path.join(SORTIE, nom + ".png"), "wb").write(base64.b64decode(image["data"]))
                print(nom)
    finally:
        edge.terminate()
        edge.wait(timeout=10)
        shutil.rmtree(tmp, ignore_errors=True)


asyncio.run(main())
