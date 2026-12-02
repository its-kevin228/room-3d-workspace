# Architecture

```mermaid
flowchart TD
  A[Photos / vidéos locales] --> B[Détection contenu, décodage et SHA-256]
  B --> C[Cache immuable et dossier project-NNN]
  C --> D{Références et capacités vérifiées}
  D -->|Photos| E[img2-interior]
  D -->|Vidéo et AHa validé| F[AHa-3D static]
  D -->|Vidéo, AHa indisponible| G[Vues extraites, workflow allégé]
  E --> H[Analyse et construction par l’agent]
  F --> H
  G --> H
  H --> I[Blender : géométrie, matériaux, caméras]
  I --> J[Rendus, inspection, corrections]
  J --> K[BLEND / GLB portable / runtime et EXR]
  K --> L[Three.js via Vite ou Nginx Docker]
```

## Responsabilités

Le routeur `room_router.py` gère les fichiers, le diagnostic, les décisions de routage et le cache. L’agent fournit l’analyse visuelle et le code spécifique à la pièce. Blender exécute la modélisation et les calculs. Three.js affiche les exports. Les contrôles du navigateur ne remplacent pas une revue des rendus et inversement.

`ROOT` est résolu depuis le fichier du routeur ; `scripts/env.sh` calcule la racine depuis son propre emplacement. Le dépôt peut être cloné ailleurs que sur le poste d’origine. Les chemins absolus présents dans les anciens rapports ne sont pas des prérequis de fonctionnement.

## Cache et confidentialité

`.cache/room-3d/` contient les sources identifiées par SHA-256, les previews, les images vidéo extraites et les assets. L’intake lie les originaux vers ce cache pour éviter les copies. Pour une livraison indépendante, matérialiser les références nécessaires plutôt que copier des liens cassés.

Les assets sont invalidés lorsque leurs dépendances changent. Une empreinte de cache doit inclure le builder, le spec, les matériaux, les textures et les versions utiles. Le cache n’établit ni la justesse géométrique ni l’acceptation visuelle.

Les répertoires locaux `.venv*`, `.cache`, `.img2`, `input`, `analysis`, `transcriptions` et les configurations AHa propres à une machine ne sont pas publiés. Les deux exemples sont les seules reconstructions suivies explicitement par Git.

## Deux produits GLB

Le portable embarque une apparence statique pour un consommateur générique. Le runtime sert au viewer avec des matériaux PBR, des lightmaps EXR et une sonde d’environnement. Copier seulement le runtime GLB ne constitue pas une livraison autonome.

Blender utilise Z vers le haut ; glTF utilise Y vers le haut. Les conversions sont effectuées à l’export. Les positions et dimensions du `scene-spec.json` sont exprimées en mètres dans le repère Blender.

## Docker

Le Dockerfile de `project-002` compile Vite dans une étape Node, puis sert les fichiers avec Nginx sous un utilisateur non privilégié. Le conteneur lit ses fichiers en lecture seule et utilise `/tmp` en mémoire. Son port est exposé sur la boucle locale uniquement. Les objets Blender ne sont pas recalculés au démarrage.
