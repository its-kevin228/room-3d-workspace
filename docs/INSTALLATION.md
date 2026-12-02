# Installation

## 1. Consulter les exemples

Pour la salle de concert, seuls Git, Docker et Docker Compose v2 sont nécessaires. Suivre le démarrage rapide du README. Le conteneur compile le viewer et sert les ressources ; il ne lance pas Blender.

Pour lancer un exemple sans Docker, utiliser Node.js 22 ou compatible avec `package.json` :

```bash
npm ci --prefix 3d-reconstructions/project-001
npm run build --prefix 3d-reconstructions/project-001
npm run preview --prefix 3d-reconstructions/project-001 -- --host 127.0.0.1 --port 5179
```

Remplacer `project-001` par `project-002` et le port par `5180` pour le concert. Ne pas ouvrir `index.html` en `file://`.

## 2. Préparer les outils de reconstruction

La procédure de référence cible Linux x86_64. Il faut Python 3.11 pour bpy, Python 3.12 pour les outils d’images, Git, Node.js/npm, FFmpeg/FFprobe et la commande `file`. Installer ces prérequis avec le gestionnaire adapté au système. Les instructions ne modifient pas Python système.

Depuis la racine du clone, avec ces interpréteurs déjà disponibles :

```bash
python3.11 -m venv .venv-blender
.venv-blender/bin/python -m pip install -r requirements/blender.txt
python3.12 -m venv .venv-images
.venv-images/bin/python -m pip install -r requirements/images.txt
source scripts/env.sh
```

**Téléchargement notable :** bpy 4.3.0 représente environ 360 Mio, auxquels s’ajoutent ses dépendances. Prévoir environ 1–2 Gio installés, puis de l’espace pour les scènes et les rendus. Obtenir l’accord de l’utilisateur avant une installation lourde sur son poste. Les lockfiles correspondent à l’installation de référence ; leur compatibilité avec une autre plateforme doit être vérifiée.

Ne pas mélanger le NumPy 1.26.4 de Blender et celui des outils d’images. Le paquet `bpy` fournit le moteur Python, pas l’application graphique Blender. Installer l’interface Blender séparément si l’on veut éditer visuellement un `.blend`.

## 3. Installer img2-interior et son harness

Les dépendances amont ne sont pas copiées dans ce dépôt. Versions de référence : plugin `@img2threejs/img2interior` 0.3.1 et CLI d’installation `@img2threejs/img2` 0.4.0.

```bash
npm ci --prefix tools/img2-cli
npm install --prefix "$HOME/.local/share/img2interior" @img2threejs/img2interior@0.3.1
./tools/img2-cli/node_modules/.bin/img2 install --yes
./tools/img2-cli/node_modules/.bin/img2 add --link   "$HOME/.local/share/img2interior/node_modules/@img2threejs/img2interior" --yes
./tools/img2-cli/node_modules/.bin/img2 doctor --json
./tools/img2-cli/node_modules/.bin/img2 sync --check
```

Le harness gère ses liens utilisateur et peut installer une version distincte de celle du CLI npm : contrôler sa sortie plutôt que supposer une version. La compétence photo doit être disponible sous `~/.codex/skills/img2-interior/`. Consulter son `SKILL.md` et son runbook avant toute reconstruction.

## 4. Enregistrer le routeur Codex

```bash
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/skills/room-3d-router" "$HOME/.agents/skills/room-3d-router"
```

Si ce nom existe déjà, vérifier sa cible et conserver l’installation existante avant tout remplacement. Réouvrir la session si le client n’a pas encore découvert la compétence. `AGENTS.md` décrit également le routage local. Aucun autre modèle conversationnel n’est installé.

```bash
source scripts/env.sh
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py doctor
"$IMAGE_PYTHON" -m unittest discover -s tests -v
```

Un `doctor` exécuté dans une sandbox peut ne pas voir le GPU. Refaire le diagnostic sur l’hôte avant de conclure à un pilote défectueux. Lire les champs `photo_ready`, `light_ready` et `aha_ready` ; l’existence d’un binaire ne prouve pas une exécution réussie.

## 5. Vidéo complète AHa-3D : option séparée

Le routeur fonctionne sans ce checkout et utilise alors le repli vidéo allégé. Pour examiner AHa :

```bash
git clone https://github.com/KevinXu02/aha-3d.git tools/aha-3d
cd tools/aha-3d
bash tools/setup.sh --level static --plan
```

Lire les exigences actuelles du dépôt amont et [le guide du routeur](../skills/room-3d-router/references/aha-static.md). La politique locale cible au moins 24 Go de VRAM et exige une preuve d’inférence récente avant activation. Ne pas télécharger automatiquement Pi3X/SAM3 ni installer les modules humains/robotique. Ces environnements GPU et leurs poids peuvent occuper plusieurs dizaines de Go et nécessitent un accord distinct. Ne pas les installer dans le venv photo.
