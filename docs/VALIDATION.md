# Validation

## Contrôles reproductibles du routeur

Après l’installation de l’environnement images et de FFmpeg :

```bash
.venv-images/bin/python -m unittest discover -s tests -v
```

Les tests couvrent les images réelles, les formats vidéo, le MIME, les extensions trompeuses, les doublons, le cache, l’allocation sans écrasement et les dépendances. La route AHa est testée avec un état simulé : cela ne représente pas une inférence AHa.

## Compilation des visualiseurs

```bash
npm ci --prefix 3d-reconstructions/project-001
npm run build --prefix 3d-reconstructions/project-001
npm ci --prefix 3d-reconstructions/project-002
npm run build --prefix 3d-reconstructions/project-002
```

## Contrôle dans Chrome

Installer le client d’automatisation sans télécharger de navigateur, puis utiliser Chrome déjà installé :

```bash
npm ci --prefix tools/browser-check
CONCERT_BASE_URL=http://127.0.0.1:5180 CONCERT_EVIDENCE_DIR="$PWD/reports/concert-browser" node scripts/check-concert.mjs
```

Le conteneur doit être démarré. `CHROME_BIN` permet de choisir le chemin du navigateur, par défaut `/usr/bin/google-chrome`. Le contrôle vérifie la scène, les 480 identifiants de sièges, rotation, zoom, déplacement, clavier, vues, filaire, reset, référence, téléchargements, largeur étroite, reprise HTTP et perte/restauration WebGL.

Pour la cuisine, construire d’abord `dist/`, puis exécuter `node scripts/check-kitchen.mjs`. Les scripts créent leurs rapports localement. L’exécution nécessite de pouvoir lancer Chrome et ouvrir des ports locaux.

## Préparation du dépôt — 2 décembre 2026

Les 12 tests du routeur passent, et les visualiseurs cuisine et concert compilent avec Vite. Aucun rendu Blender supplémentaire n’a été recalculé pour cette publication. Les ressources finales ont été conservées ; les contrôles de rendu et d’interaction ci-dessous restent datés.

## Éléments historiques

- 19 novembre 2026 : scènes natives et GLB portables de la cuisine et du concert rouverts et rendus dans des processus indépendants ; GLB vérifiés avec Khronos et contrôles img2 acceptés.
- 21 novembre 2026 : conteneur du concert sain, 17 contrôles Chrome réussis et 9 ressources HTTP identiques aux fichiers locaux.
- Un échec de WebGL dans l’aperçu intégré a ensuite été signalé par l’utilisateur. L’ouverture dans Chrome indépendant a été demandée, sans confirmation utilisateur ultérieure de résolution.

Ces résultats sont des observations datées, pas une garantie de compatibilité avec tout poste. Le navigateur testé utilisait SwiftShader ; le mobile était simulé. Les états `.img2/` et journaux propres au poste ne sont pas versionnés.

## Outils avancés locaux

Les scripts `validate-photo.sh`, `check-viewer.mjs`, `calibrate-*.mjs`, `package-*.py` servent à des workspaces de production avec leurs états de calcul. Certains exigent la fixture locale `validation/photo-smoke/` ou des captures `.img2/`, exclues du dépôt. Ils ne constituent pas un bootstrap universel à lancer juste après le clone. Pour recréer ces états, suivre le runbook du plugin installé et employer de nouveaux identifiants de rendu.
