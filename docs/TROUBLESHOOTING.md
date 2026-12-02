# Dépannage

## La page charge mais affiche « 3D indisponible dans ce navigateur »

Le serveur HTTP et le moteur WebGL sont deux choses différentes. Ce cas a été observé dans l’aperçu intégré de l’éditeur, alors que Chrome indépendant rendait la même scène.

1. Ouvrir une vraie fenêtre Chrome ou Firefox.
2. Saisir `http://127.0.0.1:5180/` dans sa barre d’adresse.
3. Si le problème persiste, relever le message exact et vérifier la disponibilité de WebGL2 dans ce navigateur.

Le projet garde l’image de référence et les téléchargements accessibles même si le contexte WebGL ne peut pas être créé. Les rendus PNG sous `renders/` sont consultables sans WebGL. Les tests en Chrome logiciel ne prouvent pas que tout navigateur intégré ou téléphone fonctionnera.

## La page ne charge pas

```bash
docker compose -f 3d-reconstructions/project-002/compose.yaml ps
docker compose -f 3d-reconstructions/project-002/compose.yaml logs --tail=50 viewer
```

Vérifier que Docker est démarré et que le port est libre. Pour choisir un autre port :

```bash
CONCERT_PORT=5181 docker compose -f 3d-reconstructions/project-002/compose.yaml up -d --build --wait
```

Ouvrir ensuite `http://127.0.0.1:5181/`. `127.0.0.1` désigne l’appareil courant : un téléphone ne voit pas le serveur du PC avec cette adresse. L’exposition sur le réseau local ou sur Internet nécessite une configuration distincte.

## Ressource 404, scène partielle ou ancien export

Conserver le manifeste et toutes les ressources de `public/assets/interior/`. Recompiler le viewer ou reconstruire l’image Docker après une modification. Le serveur retourne une vraie 404 pour une ressource manquante, pas la page HTML en remplacement d’un GLB.

## Échec d’installation de bpy ou de NumPy

Vérifier Python 3.11, bpy 4.3.0 et NumPy 1.26.4 dans `.venv-blender`. Utiliser `.venv-images` séparément pour les images. Le Python système récent peut être incompatible avec les roues bpy ciblées.

## AHa indisponible / GPU invisible

Vérifier les droits d’accès à l’hôte avant de conclure à une panne du pilote. Le routeur n’active pas AHa sur la seule présence de `nvidia-smi`, d’une configuration ou de fichiers de poids. Il exige les imports, les exécutions et une preuve récente correspondant aux dépendances actuelles. Utiliser `video-light` tant que cette validation manque.

## Liens de livraison historiques absents du clone

Les fichiers finaux sont sous `public/assets/interior/`. Les répertoires `blender/`, `exports/`, `viewer/`, `analysis/` et `.img2/` décrits dans les README historiques sont des produits locaux non versionnés. Voir [les chemins du dépôt](USAGE.md).
