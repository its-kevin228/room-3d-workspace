#!/usr/bin/env python3
"""Local room intake, capability checks and bounded reference cache. No AI APIs."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import mimetypes
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
IMAGE_EXT = {'.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff'}
VIDEO_EXT = {'.mp4', '.mov', '.mkv', '.webm'}
IMAGE_FORMATS = {'JPEG', 'PNG', 'WEBP', 'TIFF'}


def run(argv: list[str], timeout: int = 30) -> str:
    result = subprocess.run([str(a) for a in argv], capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f'{argv[0]}: exit {result.returncode}: {result.stderr[-900:]}')
    return result.stdout.strip()


def digest(path: Path) -> str:
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def save(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as f:
        json.dump(value, f, indent=2, ensure_ascii=False)
        f.write('\n')
        temp = f.name
    os.replace(temp, path)


def classify(path: Path) -> dict:
    path = path.expanduser().resolve(strict=True)
    if not path.is_file():
        raise ValueError(f'Not a regular file: {path}')
    mime = run(['file', '--brief', '--mime-type', '--', str(path)])
    result = {'path': str(path), 'name': path.name, 'sha256': digest(path),
              'bytes': path.stat().st_size, 'extension': path.suffix.lower(),
              'mime': mime, 'extension_mime': mimetypes.guess_type(path.name)[0], 'kind': 'unsupported'}
    if mime.startswith('image/') or path.suffix.lower() in IMAGE_EXT:
        try:
            from PIL import Image
        except ImportError as e:
            raise RuntimeError('Pillow missing: run with ROOT/.venv-images/bin/python') from e
        try:
            with Image.open(path) as im:
                fmt = im.format
                result['dimensions'] = list(im.size)
                result['pages'] = getattr(im, 'n_frames', 1)
                im.verify()
            with Image.open(path) as decoded:
                decoded.load()
            if fmt in IMAGE_FORMATS:
                result.update(kind='image', format=fmt)
                result['warning'] = ('TIFF pages need review; preview uses page 1.'
                                     if result['pages'] > 1 else None)
                return result
        except (OSError, ValueError, SyntaxError) as e:
            result['error'] = f'Image decode failed: {e}'
    if mime.startswith('video/') or path.suffix.lower() in VIDEO_EXT or mime in {'application/octet-stream', 'application/x-matroska'}:
        try:
            probe = json.loads(run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)]))
            videos = [s for s in probe['streams'] if s['codec_type'] == 'video' and not s.get('disposition', {}).get('attached_pic')]
            containers = set(probe['format']['format_name'].split(','))
            if videos and containers & {'mov', 'mp4', 'matroska', 'webm'}:
                duration = float(probe['format'].get('duration', videos[0].get('duration', 0)))
                if not math.isfinite(duration) or duration <= 0:
                    raise ValueError('Missing finite positive video duration')
                result.update(kind='video', duration=duration,
                              dimensions=[videos[0]['width'], videos[0]['height']],
                              format=probe['format']['format_name'])
                return result
        except (RuntimeError, ValueError, KeyError) as e:
            result['error'] = f'Video probe failed: {e}'
    result['suggestion'] = 'Convert a copy to JPEG/PNG or H.264 MP4; retain the original. Extension alone is insufficient.'
    return result


def probe(label: str, argv: list[str], results: dict, timeout: int = 30) -> bool:
    try:
        results[label] = {'ok': True, 'detail': run(argv, timeout)[-2000:]}
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as e:
        results[label] = {'ok': False, 'detail': str(e)}
    return results[label]['ok']


def capabilities() -> dict:
    checks: dict = {}
    for tool in ['node', 'npm', 'git', 'ffmpeg', 'ffprobe', 'file']:
        version = '-version' if tool in {'ffmpeg', 'ffprobe'} else '--version'
        probe(tool, [tool, version], checks)
    native = str(ROOT / '.venv-blender/bin/python')
    probe('blender', [native, '-c', 'import bpy,numpy; assert bpy.app.version[:2]==(4,3); assert numpy.__version__=="1.26.4"; print(bpy.app.version_string,numpy.__version__)'], checks, 60)
    probe('images', [sys.executable, '-c', 'from PIL import Image; print(Image.__version__)'], checks)
    cli = ROOT / 'tools/img2-cli/node_modules/.bin/img2'
    harness = probe('img2', [str(cli), 'doctor', '--json'], checks)
    if harness:
        checks['img2']['ok'] = json.loads(checks['img2']['detail']).get('fails', 1) == 0
    plugin = Path.home() / '.codex/skills/img2-interior/SKILL.md'
    checks['photo_skill'] = {'ok': plugin.is_file(), 'detail': str(plugin)}
    probe('gpu', ['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader,nounits'], checks)
    aha = check_aha(checks)
    missing = [key for key in ['blender', 'images', 'node', 'img2', 'photo_skill'] if not checks[key]['ok']]
    return {'checked_at': time.time(), 'checks': checks, 'photo_ready': not missing,
            'photo_missing': missing, 'light_ready': all(checks[k]['ok'] for k in ['blender', 'images', 'ffmpeg', 'ffprobe', 'node']),
            'aha_ready': aha['ready'], 'aha': aha}


def check_aha(checks: dict) -> dict:
    """Opt-in only after real static inference; recheck runtimes and receipt identity."""
    config_path = ROOT / 'config/aha-static.json'
    if not config_path.exists():
        reasons = ['Static environments, Blender 5.2 and Pi3X/SAM3 weights deferred; no validated static configuration.']
        gpu = checks['gpu']
        if gpu['ok']:
            vram = float(gpu['detail'].splitlines()[0].split(',')[1])
            if vram < 24000:
                reasons.append(f'{vram:g} MiB VRAM below 24 GB target; default to lightweight video.')
        else:
            reasons.append('GPU not accessible in this execution context; host verification required.')
        return {'ready': False, 'reasons': reasons}
    cfg = json.loads(config_path.read_text())
    reasons = []
    gpu = checks['gpu']
    if not gpu['ok']:
        reasons.append('NVIDIA access unavailable; check outside sandbox before diagnosing driver.')
    else:
        vram = float(gpu['detail'].splitlines()[0].split(',')[1])
        if vram < 24000:
            reasons.append(f'{vram:g} MiB VRAM below 24 GB target; default to lightweight video.')
    files = {key: Path(cfg.get(key, '/nonexistent')) for key in ['pi3x_python', 'sam3_python', 'mesh_python', 'blender', 'pi3x_checkpoint', 'sam3_checkpoint', 'pi3x_source']}
    for key, p in files.items():
        if not p.exists():
            reasons.append(f'{key} missing: {p}')
    if reasons:
        return {'ready': False, 'reasons': reasons}
    calls = {
        'aha_pi3x': [str(files['pi3x_python']), '-c', f'import sys; sys.path.insert(0,{str(files["pi3x_source"])!r}); import torch; from pi3.models.pi3x import Pi3X; assert torch.cuda.is_available(); print(torch.ones(1,device="cuda").item(),torch.__version__)'],
        'aha_sam3': [str(files['sam3_python']), '-c', 'from sam3.model_builder import build_sam3_image_model; print("SAM3_IMPORT_OK")'],
        'aha_mesh': [str(files['mesh_python']), '-c', 'import open3d,cv2; print(open3d.__version__)'],
        'aha_blender': [str(files['blender']), '--background', '--factory-startup', '--python-exit-code', '1', '--python-expr', 'import bpy; assert bpy.app.version >= (5,2,0); print(bpy.app.version_string)']}
    for key, args in calls.items():
        if not probe(key, args, checks, 90):
            reasons.append(f'{key} failed')
    identity = {k: {'path': str(v.resolve()), 'size': v.stat().st_size, 'mtime_ns': v.stat().st_mtime_ns} for k, v in files.items()}
    identity['gpu'] = gpu['detail']
    receipt = cfg.get('smoke_receipt', {})
    if receipt.get('runtime_identity') != identity or time.time() - receipt.get('checked_at', 0) > 86400:
        reasons.append('Real static smoke evidence missing/stale (24 h) or runtimes changed.')
    for name in ['report', 'render']:
        item = receipt.get(name, {})
        p = Path(item.get('path', '/nonexistent'))
        if not p.is_file() or digest(p) != item.get('sha256'):
            reasons.append(f'Static smoke {name} evidence absent or changed.')
    return {'ready': not reasons, 'reasons': reasons, 'runtime_identity': identity}


def choose(items: list[dict], caps: dict) -> dict:
    kinds = {i['kind'] for i in items}
    unsupported = [i['name'] for i in items if i['kind'] == 'unsupported']
    if not items or kinds == {'unsupported'}:
        return {'workflow': 'unsupported', 'status': 'blocked', 'reason': 'No supported photo or video. Convert a copy; keep the originals.', 'unsupported': unsupported}
    if 'video' in kinds:
        workflow = 'aha-3d-static' if caps['aha_ready'] else 'video-light'
        ready = caps['aha_ready'] or caps['light_ready']
        limitation = ('Estimated geometry still requires scene authoring and visual review.' if caps['aha_ready'] else
                      'Approximation from extracted frames; no recovered geometry or metric measurement is claimed.')
    else:
        workflow, ready = 'img2-interior', caps['photo_ready']
        limitation = 'Agent-authored photo reconstruction; multiple references are not automatic multi-view photogrammetry.'
    return {'workflow': workflow, 'status': 'ready-for-agent' if ready else 'blocked-dependencies',
            'limitation': limitation, 'unsupported': unsupported,
            'references': 'Keep every input; agent verifies same-room compatibility before using complementary references.',
            'aha_reasons': caps.get('aha', {}).get('reasons', [])}


def cache_source(item: dict, cache: Path) -> Path:
    target = cache / 'sources' / item['sha256'] / 'original'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if digest(target) != item['sha256']:
            raise RuntimeError(f'Cache integrity failure: {target}')
    else:
        shutil.copyfile(item['path'], target)
        if digest(target) != item['sha256']:
            raise RuntimeError('Source changed during intake')
        target.chmod(0o444)
    return target


def preview(source: Path, output: Path) -> None:
    from PIL import Image, ImageOps
    with Image.open(source) as im:
        im = ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1280, 1280))
        im.save(output, quality=85)


def cache_artifacts(paths: list[str], cache: Path, namespace: str, dependencies: dict) -> dict:
    """Content-address geometry/assets; dependency identity invalidates reuse."""
    if namespace not in {'geometry', 'assets'} or not dependencies:
        raise ValueError('Use geometry/assets and a nonempty dependency/provenance manifest')
    entries = []
    for filename in paths:
        source = Path(filename).expanduser().resolve(strict=True)
        item = {'path': str(source), 'sha256': digest(source)}
        stored = cache_source(item, cache)
        entries.append({'name': source.name, 'sha256': item['sha256'], 'stored': str(stored)})
    payload = {'dependencies': dependencies, 'files': entries}
    key = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    target = cache / namespace / key / 'manifest.json'
    if not target.exists():
        save(target, payload)
    return {'cache_key': key, 'manifest': str(target), **payload}


def extract(item: dict, source: Path, cache: Path, count: int = 12) -> dict:
    from PIL import Image, ImageChops, ImageStat
    if not 2 <= count <= 32:
        raise ValueError('Choose 2–32 initial frames, not a full video dump.')
    params = {'algorithm': 1, 'count': count, 'max_fps': 2, 'width': 1280, 'dedup_rgb_mae': 5}
    key = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]
    directory = cache / 'frames' / item['sha256'] / key
    manifest = directory / 'frames.json'
    if manifest.exists():
        data = json.loads(manifest.read_text())
        if all(Path(f['path']).is_file() and digest(Path(f['path'])) == f['sha256'] for f in data['frames']):
            return {**data, 'cache_hit': True}
        raise RuntimeError(f'Frame cache damaged; preserve it and use a new cache directory: {directory}')
    directory.mkdir(parents=True, exist_ok=True)
    duration = item['duration']
    n = max(1, min(count, math.ceil(duration * 2)))
    end = max(0, duration - min(0.1, duration / 2))
    times = [round(i * end / max(1, n-1), 6) for i in range(n)]
    selected, signatures, discarded = [], [], []
    for i, t in enumerate(times):
        dest = directory / f'frame-{i:03d}.jpg'
        run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-ss', str(t), '-i', str(source), '-map', '0:v:0', '-frames:v', '1', '-vf', "scale='min(1280,iw)':-2", '-threads', '2', '-q:v', '3', str(dest)], 60)
        with Image.open(dest) as im:
            small = im.convert('RGB').resize((32, 32))
        redundant = any(sum(ImageStat.Stat(ImageChops.difference(small, old)).mean)/3 < 5 for old in signatures)
        if redundant and i not in {0, len(times)-1}:
            discarded.append({'requested_time_seconds': t, 'reason': 'Near duplicate by RGB thumbnail distance'})
            dest.unlink()  # only this invocation's derivative, never a source
        else:
            signatures.append(small)
            selected.append({'path': str(dest), 'sha256': digest(dest), 'requested_time_seconds': t})
    data = {'source_sha256': item['sha256'], 'parameters': params, 'frames': selected,
            'discarded': discarded, 'cache_hit': False,
            'limit': 'Uniform bounded samples; agent must inspect shot changes and missing coverage. Times are requested seek times, not exact frame PTS.'}
    save(manifest, data)
    return data


def prepare(paths: list[str], output_root: Path, cache: Path, caps: dict) -> dict:
    items = [classify(Path(p)) for p in paths]
    route = choose(items, caps)
    output_root.mkdir(parents=True, exist_ok=True)
    for number in range(1, 100000):
        project = output_root / f'project-{number:03d}'
        try:
            project.mkdir()
            break
        except FileExistsError:
            continue
    else:
        raise RuntimeError('No project slot available')
    for folder in ['input', 'analysis', 'blender', 'exports/runtime', 'renders', 'viewer']:
        (project / folder).mkdir(parents=True, exist_ok=True)
    save(project / 'analysis/route.json', {'route': route, 'capabilities': caps, 'inputs': items})
    for index, item in enumerate(items):
        source = cache_source(item, cache)
        link = project / 'input' / f'{index+1:03d}-{item["name"]}'
        link.symlink_to(source)
        item['project_input'] = str(link)
        item['analysis_cache'] = str(cache / 'analysis' / item['sha256'])
        if item['kind'] == 'image':
            dest = cache / 'previews' / f'{item["sha256"]}-1280-v1.jpg'
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                preview(source, dest)
            item['preview'] = str(dest)
        elif item['kind'] == 'video' and route['workflow'] == 'video-light':
            item['extraction'] = extract(item, source, cache)
    result = {'project': str(project), 'route': route, 'inputs': items, 'capabilities': caps,
              'state': 'intake-only; visual analysis and reconstruction remain agent work'}
    save(project / 'analysis/intake.json', result)
    (project / 'README.md').write_text(f'# {project.name}\n\nWorkflow: {route["workflow"]}\n\nIntake only. No reconstruction delivered yet.\n\n'
        'See analysis/intake.json for source hashes, estimates policy, dependencies and references.\n'
        'Inputs link to the shared immutable cache. Before external handoff, materialize inputs or disclose this dependency.\n', encoding='utf-8')
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['doctor', 'route', 'prepare', 'cache-artifact'])
    parser.add_argument('files', nargs='*')
    parser.add_argument('--output-root', type=Path, default=ROOT / '3d-reconstructions')
    parser.add_argument('--cache', type=Path, default=ROOT / '.cache/room-3d')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--namespace', choices=['geometry', 'assets'])
    parser.add_argument('--dependencies', type=Path, help='JSON with builder/spec/material hashes, versions or asset provenance')
    args = parser.parse_args()
    try:
        if args.command == 'cache-artifact':
            if not args.files or not args.namespace or not args.dependencies:
                parser.error('cache-artifact requires files, --namespace and --dependencies JSON')
            result = cache_artifacts(args.files, args.cache.resolve(), args.namespace,
                                     json.loads(args.dependencies.read_text()))
            if args.report:
                save(args.report, result)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
        caps = capabilities()
        if args.command == 'doctor':
            result = caps
        elif not args.files:
            parser.error('Provide at least one source file')
        elif args.command == 'prepare':
            result = prepare(args.files, args.output_root.resolve(), args.cache.resolve(), caps)
        else:
            items = [classify(Path(p)) for p in args.files]
            result = {'route': choose(items, caps), 'inputs': items, 'capabilities': caps}
        if args.report:
            save(args.report, result)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 2 if result.get('route', {}).get('status', '').startswith('blocked') else 0
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as e:
        print(json.dumps({'status': 'error', 'error': str(e)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
