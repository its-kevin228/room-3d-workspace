# Utilisation et exemples

## Préparer les références

Depuis la racine du dépôt :

```bash
source scripts/env.sh
# Diagnostic seul
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py doctor
# Choix du workflow sans créer de projet
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py route /chemin/piece.jpg
# Préparation d’un nouveau projet
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py prepare /chemin/vue1.jpg /chemin/vue2.jpg
# Vidéo ou références mixtes
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py prepare /chemin/visite.mp4 /chemin/detail.jpg
```

Les photos prises en charge sont JPEG, PNG, WebP et TIFF ; les vidéos sont MP4, MOV, MKV et WebM, sous réserve de décodage. Le contenu prime sur l’extension. Les TIFF multipages nécessitent une revue complémentaire ; la prévisualisation automatique utilise la première page.

`prepare` préserve les références et produit l’intake ; il ne modélise rien. L’agent vérifie ensuite les pixels, regroupe les références compatibles, indique les dimensions connues et les hypothèses, écrit la scène Blender, inspecte les rendus et corrige les défauts avant export. Les scènes de différentes pièces restent dans des projets différents.

## Exemples livrés

| Projet | Scène | Consultation |
| --- | --- | --- |
| `project-001` | Cuisine, marbre et lumière | Viewer Vite sur 5179 |
| `project-002` | Salle 40 × 25 m, 480 sièges, podium 14 × 6 m | Docker ou Vite sur 5180 |

Dans **chaque exemple** :

- `public/assets/interior/room-master.blend` : scène native, avec textures incorporées.
- `public/assets/interior/room-portable.glb` : modèle autonome, éclairage statique incorporé.
- `public/assets/interior/room-runtime.glb` : modèle du viewer ; conserver le manifeste, les EXR et les autres ressources.
- `src/`, `index.html`, `package*.json` : sources du visualiseur.
- `build_scene.py`, `scene-spec.json` et scripts associés : sources de modélisation.
- `renders/` : rendus inspectables sans WebGL.

Les README historiques dans les exemples décrivent aussi la livraison locale d’origine (`blender/scene.blend`, `exports/scene.glb`, `viewer/`). Ces doubles ne sont pas versionnés : utiliser les fichiers équivalents sous `public/` ou reconstruire `dist/` avec npm. Le dépôt contient les sources et exports finaux, pas tout l’historique de calcul sous `.img2/`.

## Modifier la salle ou le mobilier

Ouvrir le `.blend` dans Blender 4.3 ou compatible. Les chaises du concert sont des objets indépendants, nommés par bloc/rangée/siège. Les collections séparent la salle, le mobilier et l’équipement de scène. Pour une simple édition native, aucun cache de l’agent n’est nécessaire.

Pour régénérer les exports, travailler dans une copie du projet, avec img2-interior installé. Initialiser l’intake et l’état de travail via les outils du plugin, puis suivre son runbook : draft, inspection, matériaux, bakes, probe, export, validation et build. Les états de gouvernance historiques ne sont pas recréés par un simple clone ; ne pas annoncer qu’ils sont actuels sur la base de ce dépôt.

`unpack_seats.py` du concert s’exécute après les bakes de rangées pour restituer les 480 objets individuels. Les UV et positions sont contrôlés. Un changement de disposition ou de lumière impose de recalculer l’éclairage indirect, pas seulement de recopier l’ancien GLB.

## Livrer un nouveau projet

Prévoir une scène `.blend`, un GLB portable, un runtime avec toutes ses ressources, un visualiseur HTTP, plusieurs rendus et les hypothèses documentées. Réouvrir les fichiers dans des processus indépendants, valider les GLB, puis tester l’affichage et les téléchargements dans un vrai navigateur.

Les nouveaux `project-NNN` sont ignorés par Git par défaut. Ne les publier qu’après revue des sources, des droits sur les références et de la taille des fichiers. Aucun média n’est envoyé automatiquement à un service externe par le routeur.
