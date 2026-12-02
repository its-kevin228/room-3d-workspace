# Room 3D Workspace

Un workspace de reconstruction de pièces en **3D éditable**, à partir de photos ou de vidéos, avec Blender/Python, un visualiseur Three.js et un routeur de workflows pour Codex.

L’agent analyse les références et construit la scène. Le routeur détecte les médias, prépare les projets, conserve les originaux et vérifie les dépendances : **ce n’est pas un convertisseur automatique photo → maillage**. Les dimensions déduites d’une image restent des estimations tant qu’aucune mesure ne les confirme.

![Salle de concert — rendu Blender](3d-reconstructions/project-002/renders/native-final.png)

## Démarrage rapide : ouvrir la salle de concert

Prérequis : Git, Docker Engine démarré et Docker Compose v2.

```bash
git clone git@github.com:its-kevin228/room-3d-workspace.git
cd room-3d-workspace
docker compose -f 3d-reconstructions/project-002/compose.yaml up -d --build --wait
```

Ouvrir cette adresse **dans une fenêtre indépendante de Chrome ou Firefox** :

```text
http://127.0.0.1:5180/
```

Glisser pour tourner, utiliser la molette pour zoomer et le bouton droit pour déplacer la vue. Les boutons donnent accès aux vues du podium, du public et des sièges. Le fichier Blender et le GLB se téléchargent directement sur la page.

```bash
# Arrêter le visualiseur
docker compose -f 3d-reconstructions/project-002/compose.yaml down
```

Le premier build télécharge les dépendances ; aucun Blender ni GPU de calcul n’est requis pour servir la scène. Le navigateur doit pouvoir créer un contexte WebGL2. **Docker ne corrige pas un WebGL indisponible dans l’aperçu intégré d’un éditeur.** [Dépannage](docs/TROUBLESHOOTING.md).

## Ce que contient le dépôt

| Élément | Rôle |
| --- | --- |
| `skills/room-3d-router/` | Skill Codex, routage, cache SHA-256 et guides des trois workflows |
| `scripts/` | Environnement Blender, contrôles des visualiseurs, calibration et assemblage des livraisons |
| `tests/test_router.py` | Tests du routage, des médias et du cache |
| `requirements/` | Versions Python de l’installation de référence, avec environnements séparés |
| `tools/*/package*.json` | Manifests npm pour réinstaller le harness et les tests navigateur |
| `3d-reconstructions/project-001/` | Cuisine : sources, rendu, scène native et exports finaux |
| `3d-reconstructions/project-002/` | Salle de concert : sources, exports, visualiseur et Docker |
| `docs/` | Installation, architecture, utilisation, validation et dépannage |

Les deux exemples embarquent les fichiers finaux sous `public/assets/interior/`. Les doubles de livraison (`viewer/`, `exports/`, `blender/`), caches, environnements virtuels et journaux propres au poste ne sont pas versionnés. Les fichiers `input/` liés au cache ne sont pas publiés ; la référence utilisée par chaque visualiseur est conservée sous `public/assets/reference.jpg`. Le clone contient environ 225 Mo de sources et de ressources, sans Git LFS ni checkpoints GPU.

## Workflows

| Références | Workflow | Portée |
| --- | --- | --- |
| Photo(s) | `img2-interior` | Analyse visuelle, géométrie Blender, PBR, rendus, corrections, exports et viewer |
| Vidéo ou médias mixtes, AHa validé | `aha-3d-static` | Activation uniquement après diagnostic et preuve réelle d’inférence |
| Vidéo ou médias mixtes, AHa indisponible | `video-light` | Extraction bornée de vues puis construction approximative par l’agent |

La voie photo a été exercée sur les deux exemples. Le mode vidéo allégé a été testé sur un clip synthétique pour l’extraction et le routage. **Aucune reconstruction AHa-3D complète n’a été validée sur le poste de référence.**

## Nouvelle reconstruction

Après [installation des outils d’auteur](docs/INSTALLATION.md), joindre les références à Codex et demander :

> Reconstitue cette pièce en 3D éditable. Voici les références et les dimensions connues.

Ou préparer l’entrée en ligne de commande :

```bash
source scripts/env.sh
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py doctor
"$IMAGE_PYTHON" skills/room-3d-router/scripts/room_router.py prepare /chemin/piece.jpg
```

La commande crée un dossier de travail. L’analyse, la modélisation et les validations doivent ensuite être réalisées par l’agent ; `prepare` ne constitue pas une reconstruction terminée.

## Documentation

- [Installation et prérequis](docs/INSTALLATION.md)
- [Utilisation, exports et exemples](docs/USAGE.md)
- [Architecture et cache](docs/ARCHITECTURE.md)
- [Tests et limites de validation](docs/VALIDATION.md)
- [Dépannage Docker, navigateur et dépendances](docs/TROUBLESHOOTING.md)
- [Docker de la salle de concert](3d-reconstructions/project-002/DOCKER.md)
- [Attributions et licences](NOTICE.md)

## Limites

Une seule photo ne fournit ni relevé métrique ni surfaces cachées. Les pièces proposées comportent des choix d’auteur. Les éclairages précalculés doivent être recalculés après un changement de géométrie ou de lumière. Le GLB portable conserve une apparence statique et ne restitue pas tous les matériaux natifs Blender. Les 480 sièges de la salle de concert correspondent à une proposition géométrique, pas à une capacité d’accueil homologuée.

Les scènes sont interactives, pas des vidéos. La publication de ce dépôt ne déploie pas automatiquement un site public : l’adresse `127.0.0.1` reste locale au poste qui exécute Docker.
