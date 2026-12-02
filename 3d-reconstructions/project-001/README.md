# Cuisine — reconstruction 3D éditable

Reconstruction géométrique interprétée depuis l'unique image fournie. Les volumes, meubles, fenêtres, matériaux, caméras et lumières sont éditables. Il ne s'agit pas d'une reconstruction photogrammétrique ni d'un relevé métrique.

## Ouvrir et modifier

- `blender/scene.blend` : scène native avec textures incorporées. Ouvrir dans Blender 4.3 ou compatible ; sélectionner les objets dans les collections de l'Outliner pour les déplacer ou modifier leurs matériaux. Les portes et tiroirs sont des maillages distincts, sans animation de charnières.
- `exports/scene.glb` : export autonome avec textures et éclairage statique incorporés. Importable dans un logiciel compatible glTF ; son apparence précalculée ne se comporte pas comme les matériaux natifs sous un nouvel éclairage.
- `exports/runtime/` : modèle PBR et ressources d'éclairage utilisés par le visualiseur. Conserver les fichiers ensemble.
- `renders/` : vues réellement calculées, incluant les inspections après réouverture.

Lancer le visualiseur local depuis ce dossier :

```bash
python3 -m http.server 5179 --bind 127.0.0.1 --directory viewer
```

Ouvrir <http://127.0.0.1:5179>. Cliquer-glisser pour tourner, molette pour zoomer, bouton droit pour déplacer le point de visée. Les boutons permettent de comparer la référence, afficher le filaire, choisir une caméra et réinitialiser la vue. Les téléchargements Blender et GLB sont disponibles dans la page. L'ouverture directe de `index.html` avec `file://` ne suffit pas.

## Hypothèses et limites

La pièce est estimée à 4,8 × 7,0 × 2,72 m et l'îlot à environ 0,96 × 2,11 × 0,95 m. Ces valeurs servent à construire une scène cohérente ; elles ne constituent pas des mesures. Le point de vue a été ajusté visuellement.

Les parties cachées, l'ouverture d'entrée, le dos de l'îlot et certains accessoires sont inventés. L'extérieur et la végétation sont des volumes simplifiés. Le veinage du marbre et les détails du mobilier sont procéduraux et diffèrent de l'image. La scène reste une approximation reconnaissable de la disposition et des matières, sans promesse de reproduction photographique exacte.

Le visualiseur conserve un éclairage indirect précalculé et un reflet d'environnement fixe. Déplacer les meubles ou changer fortement les matériaux dans les sources nécessite de recalculer cet éclairage. Le GLB portable peut paraître plus doux de près que le fichier natif à cause de ses textures d'éclairage. Les tests en petite fenêtre de navigateur ne remplacent pas un essai sur téléphone physique.

La réimportation du GLB portable dans Blender montre notamment un veinage plus doux et des reflets de vitrage différents du fichier natif : l'environnement de réflexion n'est pas incorporé dans ce format autonome. L'éclairage précalculé du visualiseur présente également moins de finesse sur certaines façades que le rendu natif. Après correction de l'orientation des feuilles, leur atlas et le reflet d'environnement ont été recalculés ; les rebonds indirects déjà calculés sur le reste de la pièce ont été conservés. Cette approximation résiduelle concerne la contribution lointaine de la végétation, dont la position et les matériaux sont inchangés.

## Sources et reproduction

- `build_scene.py` : géométrie, objets, matériaux, éclairage et caméra.
- `scene-spec.json` : échelle supposée, vues et paramètres du visualiseur.
- `generate_textures.py` : textures procédurales déterministes.
- `src/`, `index.html`, `package.json`, `package-lock.json` : visualiseur Three.js/Vite.
- `analysis/source-analysis.json`, `analysis/texture-provenance.json` : observations et provenance.
- `.img2/artifacts/interior/` : historique des versions, inspections et contrôles du workflow.
- `public/assets/reference.jpg` : référence originale conservée localement. Le lien sous `input/` pointe également vers le cache de ce poste.

Sur ce poste, les environnements Python sont isolés à la racine du projet 3D. Le moteur utilisé est bpy 4.3.0 sous Python 3.11, avec NumPy 1.26.4 ; les outils d'images utilisent un autre environnement. Le visualiseur utilise Three.js 0.180.0 et Vite 6.4.1. Aucune photo n'a été publiée et aucun modèle externe n'a été téléchargé pour cette reconstruction.

L'installation locale fournit le moteur `bpy` utilisé pour générer et vérifier les fichiers. Elle ne fournit pas l'interface graphique Blender ; pour modifier visuellement le `.blend`, l'ouvrir dans une installation de Blender disposant de cette interface.

Pour régénérer, utiliser le skill `img2-interior` installé, depuis la racine `/home/gnimdou/Documents/projects/3D` :

```bash
source scripts/env.sh
ROOM_PROJECT="$PWD/3d-reconstructions/project-001"
INTERIOR_SKILL="$HOME/.codex/skills/img2-interior"
"$IMAGE_PYTHON" "$ROOM_PROJECT/generate_textures.py"
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" draft --workspace "$ROOM_PROJECT" --run-id nouvelle-version --width 1205 --samples 48
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$ROOM_PROJECT" --run-id nouvelle-architecture --atlas architecture --resolution 1024 --samples 24
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$ROOM_PROJECT" --run-id nouveau-mobilier --atlas furniture --resolution 2048 --samples 24
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$ROOM_PROJECT" --run-id nouveaux-details --atlas details --resolution 1024 --samples 24
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" bake --workspace "$ROOM_PROJECT" --run-id nouvel-exterieur --atlas garden --resolution 1024 --samples 24
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" probe --workspace "$ROOM_PROJECT" --run-id nouveaux-reflets --width 1024 --samples 32
"$BLENDER_PYTHON" "$INTERIOR_SKILL/tools/author_scene.py" export --workspace "$ROOM_PROJECT" --run-id nouveaux-exports
npm --prefix "$ROOM_PROJECT" run build
```

Une régénération écrase les produits courants : travailler dans une copie pour préserver cette livraison. Après modification, recalculer les quatre atlas (`architecture`, `furniture`, `details`, `garden`), le probe, puis les exports, et refaire les contrôles du skill. Ne pas utiliser `draft` après le bake en espérant conserver l'éclairage calculé. `npm run build` reconstruit la page dans `dist/` ; synchroniser ensuite `viewer/`.

Les sources du visualiseur proviennent d'img2-interior ; ses avis de licence sont conservés sous `licenses/`. Les maillages et textures propres à cette cuisine ont été créés procéduralement pour cette demande. L'image de référence demeure celle fournie par l'utilisateur.

## Vérifications effectuées

- Scène finale : 518 objets maillés, 57 340 triangles, 19 composants sémantiques.
- Réouverture du `.blend` dans un processus Blender indépendant, contrôle des textures de surface incorporées et rendu de la caméra principale.
- Réimportation du GLB autonome dans Blender, avec rendus de face et du marbre de près.
- Validation Khronos des deux GLB : aucune erreur ni avertissement. Les messages informatifs de données non utilisées sont conservés dans les rapports.
- Visualiseur réel sous Chrome/WebGL2 avec rendu logiciel SwiftShader : 17 contrôles réussis, incluant navigation souris/clavier, comparaison avec la référence, filaire, caméras, téléchargements, affichage étroit, erreur réseau simulée suivie d'une reprise, perte réelle de contexte WebGL suivie d'une reprise et arrêt du rendu au repos.
- Les liens du serveur local et les téléchargements correspondent octet pour octet aux fichiers livrés.

Le chargement initial observé représente environ 83,5 Mo de ressources décodées, principalement des atlas EXR. C'est une mesure de cette session locale, pas une promesse de vitesse réseau ou de fluidité sur téléphone. Les détails et captures sont sous `analysis/browser/`, `analysis/delivery-review-r02.json` et `.img2/artifacts/interior/production/consumer-r02/`. Les essais précédents et leurs corrections sont conservés séparément.
