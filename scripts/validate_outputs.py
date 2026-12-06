"""Validate experiment artifacts; does not certify scientific image quality."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--prefix', default='baseline')
args = parser.parse_args()

root = Path(__file__).resolve().parents[1]
checks = []
for pair in range(1, 21):
    folder = root / 'results' / f'{args.prefix}_pair{pair}_native'
    run = json.loads((folder / 'run.json').read_text(encoding='utf-8'))
    assert run['status'] == 'completed', f'Pair {pair} did not complete'
    height, width, channels = run['canvas_size']
    assert channels == 3
    for name in ('initial_seam.png', 'literal_upstream_main.png', 'lpam_corrected_frames.png'):
        with Image.open(folder / name) as im:
            im.verify()
        with Image.open(folder / name) as im:
            assert im.size == (width, height), (pair, name, im.size)
    masks = {}
    for stage in ('initial', 'final'):
        for side in ('a', 'b'):
            with Image.open(folder / f'mask_{side}_{stage}.png') as im:
                assert im.size == (width, height)
                masks[side, stage] = np.asarray(im).astype(bool)
        assert not np.any(masks['a', stage] & masks['b', stage]), f'Overlapping masks: {pair}, {stage}'
    assert (folder / 'intermediates.mat').stat().st_size > 0
    checks.append({'pair': pair, 'passed': True, 'canvas_size': [height, width],
                   'final_unassigned_pixels': int(np.sum(~(masks['a', 'final'] | masks['b', 'final'])))})
out = {'passed': len(checks), 'checks': checks,
       'scope': 'PNG integrity, canvas dimensions, exclusive masks and saved intermediates; not paper metric reproduction.'}
(root / 'results' / f'{args.prefix}_artifact_validation.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
print(json.dumps({'passed': len(checks), 'scope': out['scope']}))
