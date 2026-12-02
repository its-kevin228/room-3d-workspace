"""Assemble the verified concert hall handoff using local hardlinks where possible."""
from pathlib import Path
import hashlib
import json
import os
import shutil

ROOT = Path(__file__).resolve().parent.parent
PROJECT = ROOT / '3d-reconstructions/project-002'
ASSETS = PROJECT / 'public/assets/interior'

def link_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if source.read_bytes() != destination.read_bytes():
            raise RuntimeError(f'Refusing to replace a different delivery: {destination}')
        return
    try:
        os.link(source, destination)
    except OSError:
        shutil.copy2(source, destination)

def link_tree(source, destination):
    for entry in source.rglob('*'):
        if entry.is_file():
            link_file(entry, destination / entry.relative_to(source))

checks = json.loads((PROJECT / 'analysis/browser/checks.json').read_text())
if not checks.get('passed'):
    raise RuntimeError('The actual browser checks have not passed')

link_file(ASSETS / 'room-master.blend', PROJECT / 'blender/scene.blend')
link_file(ASSETS / 'room-portable.glb', PROJECT / 'exports/scene.glb')
manifest = json.loads((ASSETS / 'manifest.json').read_text())
runtime_urls = [manifest['model'], manifest['environment'], manifest['sourceImage'], manifest['blender'], manifest['portableModel']]
runtime_urls += [atlas['url'] for atlas in manifest['lightmaps']]
if manifest.get('background'):
    runtime_urls.append(manifest['background'])
for url in set(runtime_urls):
    link_file(PROJECT / 'public' / url.lstrip('/'), PROJECT / 'exports/runtime' / url.lstrip('/'))
link_file(ASSETS / 'manifest.json', PROJECT / 'exports/runtime/assets/interior/manifest.json')
link_tree(PROJECT / 'dist', PROJECT / 'viewer')
link_tree(PROJECT / 'licenses', PROJECT / 'viewer/licenses')

production = PROJECT / '.img2/artifacts/interior/production'
captures = {
    'native-final.png': production / 'consumer-r01/reimport-master-source.png',
    'portable-final.png': production / 'consumer-r01/reimport-portable-source.png',
    'portable-chairs.png': production / 'consumer-r01/reimport-portable-chairs.png',
    'podium.png': production / 'form-r04/blender-stage.png',
    'depuis-scene.png': production / 'form-r04/blender-audience.png',
    'sieges.png': production / 'form-r04/blender-chairs.png',
    'vue-haute.png': production / 'form-r04/blender-layout.png',
    'avant-apres.png': production / 'form-r04/comparison.png',
    'viewer.png': PROJECT / 'analysis/browser/viewer-source.png',
    'plan-implantation.svg': PROJECT / 'public/assets/plan-implantation.svg',
}
for name, source in captures.items():
    link_file(source, PROJECT / 'renders' / name)

rows = []
for directory in ['blender', 'exports', 'viewer', 'renders']:
    for file in sorted((PROJECT / directory).rglob('*')):
        if file.is_file():
            rows.append({'path': str(file.relative_to(PROJECT)), 'bytes': file.stat().st_size,
                         'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
(PROJECT / 'analysis/handoff-files.json').write_text(json.dumps(rows, indent=2) + '\n')
print(json.dumps({'files': len(rows), 'project': str(PROJECT), 'copyPolicy': 'Hardlinks avoid duplicate data; copy to another device produces ordinary standalone files.'}))
