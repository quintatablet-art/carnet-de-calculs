# Publier « Carnet de calculs » sur l'App Store, sans Mac

Ce dossier contient tout le projet. Codemagic fabrique l'app iPhone sur ses Mac
et l'envoie à Apple ; toi, tu fais tout depuis ton PC et ton iPhone.

## Ce qu'il y a dans le dossier

| Fichier | À quoi il sert |
|---|---|
| `www/index.html` | La calculatrice, version iPhone (polices du système, marche sans internet) |
| `assets/` | L'icône (1024 × 1024) et les écrans de démarrage clair et sombre |
| `capacitor.config.json` | Nom de l'app et identifiant (`com.carnetdecalculs.app`) |
| `codemagic.yaml` | La recette que Codemagic suit pour fabriquer et envoyer l'app |
| `docs/confidentialite.html` | La page de confidentialité demandée par Apple |
| `outils/construire-page.py` | Refait `www/index.html` quand `../calculatrice.html` change |
| `outils/dessiner-icone.py` | Redessine l'icône et les écrans de démarrage |

## Avant de commencer : 3 comptes

1. **Apple Developer** : developer.apple.com/programs → « Enroll ». Environ 99 € par an.
   L'activation peut prendre 1 à 2 jours.
2. **GitHub** (gratuit) : github.com. Codemagic va chercher le projet là.
3. **Codemagic** (gratuit pour commencer) : codemagic.io → « Sign up » avec ton compte GitHub.

---

## Étape 1 – Mettre le projet sur GitHub

1. Sur github.com : **New repository**, nom `carnet-de-calculs`, **Public**
   (nécessaire pour héberger gratuitement la page de confidentialité, étape 2).
2. Sur la page du dépôt : **uploading an existing file**.
3. Glisse **tout le contenu** du dossier `carnet-de-calculs` (pas le dossier lui-même),
   puis **Commit changes**.

## Étape 2 – Publier la page de confidentialité

1. Ouvre `docs/confidentialite.html` et remplace « votre adresse e-mail ici » par ton adresse
   de contact (sur GitHub : clique sur le fichier, puis le crayon ✏️).
2. Dans le dépôt : **Settings → Pages → Branch : main, dossier /docs → Save**.
3. Quelques minutes plus tard, la page est en ligne à :
   `https://TON-NOM-GITHUB.github.io/carnet-de-calculs/confidentialite.html`
   Garde cette adresse pour l'étape 7.

## Étape 3 – Réserver l'identifiant de l'app chez Apple

1. developer.apple.com → **Certificates, Identifiers & Profiles → Identifiers → +**.
2. **App IDs → App**, description « Carnet de calculs »,
   Bundle ID **Explicit** : `com.carnetdecalculs.app`.
3. Si cet identifiant est déjà pris, choisis-en un autre (ex. `com.tonnom.carnetdecalculs`)
   et remplace-le dans **deux fichiers** : `capacitor.config.json` (`appId`) et
   `codemagic.yaml` (`bundle_identifier`).

## Étape 4 – Créer l'app dans App Store Connect

1. appstoreconnect.apple.com → **Apps → + → Nouvelle app**.
2. Plateforme **iOS**, nom **Carnet de calculs** (s'il est pris : « Carnet de calculs – Ruban »…),
   langue **Français**, identifiant de lot : celui de l'étape 3, SKU : `carnet-de-calculs`.
3. Une fois créée : **Informations sur l'app → Apple ID** (un nombre à 10 chiffres).
   Mets-le dans `codemagic.yaml` à la place de `0000000000` (ligne `APP_STORE_APPLE_ID`).

## Étape 5 – Relier Codemagic à ton compte Apple (clé API)

1. App Store Connect → **Utilisateurs et accès → Intégrations → API App Store Connect → +**.
   Nom « Codemagic », accès **Gestionnaire d'apps (App Manager)**.
2. Télécharge le fichier **.p8** (une seule fois possible !) et note l'**Issuer ID** et le **Key ID**.
3. Codemagic → **Team settings → Team integrations → Developer Portal → Manage keys → Add key** :
   nom **`Cle App Store`** (exactement comme dans `codemagic.yaml`), Issuer ID, Key ID, fichier .p8.

## Étape 6 – Certificat et profil de signature

1. Codemagic → **Team settings → codemagic.yaml settings → Code signing identities**.
2. Onglet **iOS certificates → Generate certificate**, type **Apple Distribution**,
   avec la clé « Cle App Store ». Codemagic le crée chez Apple et le garde.
3. Sur developer.apple.com → **Profiles → +** → **App Store Connect** → ton App ID →
   le certificat créé par Codemagic → nom « Carnet de calculs App Store » → Generate.
4. Retour dans Codemagic → onglet **iOS provisioning profiles → Fetch profiles** → choisis ce profil.

## Étape 7 – Fabriquer l'app et l'essayer sur ton iPhone

1. Codemagic → **Add application** → GitHub → `carnet-de-calculs` → il trouve `codemagic.yaml`.
2. **Start new build** → workflow **Carnet de calculs - App Store**. Compte 15 à 25 minutes.
3. Quand c'est vert, l'app arrive dans App Store Connect → **TestFlight** (traitement ~15 min).
4. Sur l'iPhone : installe **TestFlight** depuis l'App Store. Dans App Store Connect →
   TestFlight → **Testeurs internes → +** → ajoute-toi. Tu reçois une invitation : installe l'app.
5. Essaie tout : calculs, notes, feuilles, partage, mode sombre, fermer et rouvrir l'app.

Si le build échoue, ouvre l'étape en rouge dans Codemagic : le message dit presque toujours
quel réglage manque (clé, certificat, profil ou identifiant différent entre les fichiers).

## Étape 8 – Remplir la fiche et envoyer à Apple

Dans App Store Connect → ton app → **version 1.0** :

- **Captures d'écran** : fais-les sur ton iPhone dans l'app TestFlight (bouton latéral + volume haut).
  Apple demande des captures d'iPhone grand format (6,9 ou 6,5 pouces) ; si ton iPhone est plus
  petit, App Store Connect indique les tailles acceptées.
- **Texte promotionnel / description** (proposition) :

  > Carnet de calculs pose vos calculs en colonne, comme sur un ruban de papier.
  > Chaque nombre peut recevoir sa propre note, chaque résultat reste visible,
  > et vous pouvez continuer un calcul après le résultat (+ 300, × 2…).
  > Rangez vos calculs dans des feuilles (travaux, courses, budget), modifiez un nombre
  > et tout se recalcule, puis partagez la feuille par message.
  > Tout reste sur votre téléphone : pas de compte, pas de publicité, aucune donnée collectée.

- **Mots-clés** : `calculatrice,ruban,calcul,notes,budget,devis,addition,feuille`
- **Catégorie** : Utilitaires (secondaire : Productivité)
- **URL de confidentialité** : l'adresse de l'étape 2
- **Confidentialité de l'app** → « Aucune donnée collectée »
- **Classification par âge** : répondre « Non » partout → 4+
- **Prix** : Gratuit
- **Build** : choisis celui envoyé par Codemagic
- **Envoyer pour vérification**. Réponse d'Apple en général sous 1 à 3 jours.

### Si Apple refuse

Le motif le plus courant pour ce type d'app est la règle **4.2 (fonctionnalités minimales)**.
Réponds dans le Resolution Center en expliquant ce que l'app fait de plus qu'une calculatrice :
feuilles multiples, notes par nombre, calculs modifiables qui se recalculent, partage,
fonctionnement hors ligne. Si besoin, on peut ajouter des fonctions propres à l'iPhone
(retour haptique sur les touches, widget, export PDF).

## Mettre à jour l'app plus tard

1. Modifie la calculatrice (la page `calculatrice.html`, à côté de ce dossier).
2. Lance `python outils/construire-page.py` pour refaire `www/index.html`.
3. Envoie le nouveau `www/index.html` sur GitHub (même méthode qu'à l'étape 1).
4. Codemagic → **Start new build**. Le numéro de build augmente tout seul.
5. App Store Connect → **+ Version** (ex. 1.1) → choisis le nouveau build → envoie à Apple.
