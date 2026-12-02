# Ouvrir la salle de concert avec Docker

Docker Engine et Docker Compose doivent être démarrés. Depuis ce dossier :

```bash
./ouvrir-docker.sh
```

Le script construit le visualiseur, démarre le conteneur, attend son contrôle de santé et ouvre **http://127.0.0.1:5180/** dans Chrome. Utiliser un navigateur indépendant : l’aperçu intégré de l’éditeur peut ne pas disposer de WebGL.

Sans ouverture automatique du navigateur :

```bash
docker compose up -d --build --wait
```

Pour les visites suivantes, ouvrir directement l’adresse lorsque le conteneur fonctionne. Il redémarre automatiquement avec Docker, sauf si vous l’avez arrêté explicitement.

```bash
docker compose ps           # état du service
docker compose logs --tail=50 viewer
docker compose down         # arrêter et retirer le conteneur
```

Si le port 5180 est déjà occupé, utiliser par exemple `CONCERT_PORT=5181 ./ouvrir-docker.sh`, puis ouvrir http://127.0.0.1:5181/.

L’image reconstruit les sources Vite avec `npm ci` et embarque tous les modèles, textures, lumières et téléchargements Blender/GLB depuis `public/`. Elle ne dépend pas des liens `node_modules`, du cache Blender ou d’un serveur Python sur le poste. Aucun montage de dossier n’est nécessaire pour consulter la salle. Le premier build nécessite l’accès aux images de base et aux paquets npm ; les consultations suivantes sont locales.

Après une modification des sources ou des exports sous `public/`, relancer `docker compose up -d --build --wait`. Le visualiseur est accessible uniquement depuis ce poste par défaut. La reconstruction Blender n’est pas exécutée dans ce conteneur ; les objets restent éditables dans le fichier `.blend` téléchargeable.

## Vérification du conteneur

Depuis la racine du workspace, après le démarrage :

```bash
CONCERT_BASE_URL=http://127.0.0.1:5180 \
CONCERT_EVIDENCE_DIR="$PWD/3d-reconstructions/project-002/analysis/docker-browser" \
node scripts/check-concert.mjs
```

Ce contrôle utilise le serveur Docker réel et Chrome installé sur le poste : chargement de la scène, 480 sièges, navigation, téléchargements identiques aux exports, erreurs et reprise WebGL, écran étroit simulé. Les preuves sont séparées de la validation initiale de la reconstruction.

Validation du 21 novembre 2026 : conteneur sain, 17 contrôles navigateur réussis, aucune erreur JavaScript ; les 9 ressources vérifiées par HTTP correspondent exactement aux fichiers locaux. Les essais mobiles utilisent un écran étroit simulé. Preuves : `analysis/docker-browser/checks.json`, `analysis/docker-http.json`, `analysis/docker-health.json`.
