# Salle de concert — 1 000 m²

Proposition 3D éditable à partir de votre image de salle vide. Surface donnée : **1 000 m²**. Rectangle **40 × 25 m** accepté comme hypothèse. Murs blancs, parquet clair et baie vitrée à gauche reprennent la référence ; l’aménagement de concert est une création.

## Implantation

- **480 chaises** : deux blocs de 12 sièges, 20 rangées, séparées en deux groupes de 10 par une allée transversale.
- Podium de **14 × 6 m**, à **0,85 m** du sol, escaliers latéraux et rampe de conception.
- Allée centrale dégagée d’environ **3,10 m**, passages latéraux d’environ **3,3 m**, allée transversale d’environ **2,65 m**.
- Portique d’éclairage, rideau de fond, enceintes, retours de scène, micro, batterie, clavier et régie arrière.
- Hauteur supposée : **6,5 m**. Les entrées et les détails absents de la photo sont inventés.

Le nombre de sièges est celui de la proposition géométrique. Il ne constitue pas une capacité d’accueil homologuée. Ce dossier est un concept d’aménagement, sans étude acoustique, structurelle ou validation réglementaire.

## Fichiers et utilisation

- `blender/scene.blend` : scène native ; **chaque chaise est un objet distinct**, nommé `Chair.L-01-01`, etc. Les collections regroupent murs, sièges, scène, instruments, éclairage et sonorisation. Les images des matériaux sont incorporées.
- `exports/scene.glb` : modèle autonome avec éclairage statique et textures intégrés. Importable dans un logiciel compatible glTF ; les matériaux natifs et le comportement de l’éclairage ne sont pas identiques à Blender.
- `exports/runtime/` : modèle PBR et toutes ses ressources d’éclairage. Garder l’arborescence des fichiers.
- `viewer/` : visualiseur Three.js autonome à servir en HTTP.
- `renders/` : images réellement calculées de plusieurs points de vue.
- `public/assets/plan-implantation.svg` : plan vectoriel coté de la proposition.

Depuis ce dossier :

```bash
python3 -m http.server 5180 --bind 127.0.0.1 --directory viewer
```

Ouvrir **http://127.0.0.1:5180/** dans une fenêtre indépendante de Chrome. L’aperçu intégré de l’éditeur a déjà montré une indisponibilité de WebGL sur ce poste. Le visualiseur explique ce cas et conserve la référence et les téléchargements accessibles. Cliquer-glisser pour tourner, molette pour zoomer, bouton droit pour déplacer la vue ; les boutons proposent l’ensemble, le podium, la vue depuis la scène, une vue haute et le détail des sièges.

Pour éditer visuellement le fichier natif, l’ouvrir dans Blender 4.3 ou compatible. Le poste possède le moteur Python `bpy` isolé ; cette installation ne fournit pas à elle seule l’interface graphique Blender.

## Hypothèses visuelles et techniques

La référence ne représente pas un relevé d’une salle mesurée de 1 000 m². L’échelle vient du brief et du rectangle approuvé. Les matières, la hauteur, les portes et les équipements sont des choix de conception. Les instruments et les rideaux sont statiques et simplifiés.

Le visualiseur conserve la lumière indirecte et les reflets précalculés. Déplacer des sièges ou modifier l’éclairage dans Blender nécessite un nouveau calcul pour mettre à jour ces ressources. Le GLB autonome possède une apparence statique, plus douce de près que les matériaux natifs ; le verre peut varier selon le logiciel d’importation. La scène native est la référence pour les modifications.

Les sièges sont regroupés temporairement par rangée pendant le calcul, puis `unpack_seats.py` recrée **480 objets**. Ce script vérifie les positions dans la scène et la conservation exacte des coordonnées de texture avant d’enregistrer les objets individuels. Ce regroupement accélère le calcul sans remplacer les chaises par des images.

## Sources et reproduction

- `build_scene.py` : construction de la salle et du mobilier.
- `generate_textures.py` : parquet procédural déterministe, sans asset externe.
- `unpack_seats.py` : individualisation des sièges après calcul de l’éclairage.
- `scene-spec.json`, `interior-intake.json` : dimensions, caméras, hypothèses et contexte.
- `analysis/source-analysis.json`, `analysis/seating-plan.json`, `analysis/texture-provenance.json` : observations, coordonnées des sièges et provenance.
- `src/`, `index.html`, `package.json`, `package-lock.json` : visualiseur.
- `.img2/artifacts/interior/` : historique des rendus, calculs, inspections et validations.

Sur ce poste, depuis `/home/gnimdou/Documents/projects/3D` :

```bash
source scripts/env.sh
CONCERT_PROJECT="$PWD/3d-reconstructions/project-002"
INTERIOR_SKILL="$HOME/.codex/skills/img2-interior"
"$IMAGE_PYTHON" "$CONCERT_PROJECT/generate_textures.py"
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" draft --workspace "$CONCERT_PROJECT" --run-id nouvelle-version --width 1200 --samples 32
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$CONCERT_PROJECT" --run-id nouveaux-murs --atlas architecture --resolution 1024 --samples 24
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$CONCERT_PROJECT" --run-id nouvelle-scene --atlas furniture --resolution 1024 --samples 24
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$CONCERT_PROJECT" --run-id nouveaux-sieges --atlas details --resolution 2048 --samples 24
"$BLENDER_PYTHON" "$CONCERT_PROJECT/unpack_seats.py"
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" probe --workspace "$CONCERT_PROJECT" --run-id nouveaux-reflets --width 1024 --samples 32
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" export --workspace "$CONCERT_PROJECT" --run-id nouveaux-exports
npm --prefix "$CONCERT_PROJECT" run build
```

Travailler dans une copie pour conserver cette livraison. Utiliser de nouveaux identifiants de calcul, refaire les contrôles et synchroniser `viewer/` après une modification. Blender bpy 4.3.0, Python 3.11 et NumPy 1.26.4 sont isolés des outils d’images ; Three.js 0.180.0 et Vite 6.4.1 sont réutilisés localement.

Traitement local, sans publication de l’image et sans téléchargement de modèles. Le visualiseur dérive d’img2-interior ; les avis de licence sont sous `licenses/`. Le `.blend` et le GLB autonome n’ont pas besoin du cache local. La référence existe en copie sous `public/assets/reference.jpg` ; le lien sous `input/` pointe aussi vers le cache du poste.

## Vérifications de cette livraison

La scène native et le GLB autonome ont été rouverts dans des processus Blender séparés, puis rendus et inspectés : 591 objets, dont 480 chaises individuelles, et 337 280 triangles. Les deux GLB passent le validateur Khronos sans erreur ni avertissement. Le contrôle d’implantation ne relève aucun chevauchement entre les chaises ni avec le podium, la rampe, les escaliers et la régie.

Les 17 contrôles du visualiseur passent dans Chrome avec WebGL logiciel SwiftShader, sur bureau et écran étroit simulé. Ils couvrent navigation, vues, téléchargements, erreur réseau et restauration du contexte WebGL. Le serveur local sur le port 5180 fournit des octets identiques aux fichiers validés. Voir `analysis/browser/checks.json`, `analysis/handoff-http.json` et `analysis/handoff-files.json`. Cela ne constitue pas un essai sur téléphone physique.
