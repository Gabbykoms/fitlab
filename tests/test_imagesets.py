"""No-key checks on the committed image sets (spec.md section 11.4). Reads files only; nothing is billed."""
import json
from pathlib import Path

import pytest

IMAGESETS = Path(__file__).resolve().parents[1] / 'imagesets'
SETS = ['patrick-occasions', 'gabriel-aesthetics']
EXTENSIONS = {'image/jpeg': '.jpg', 'image/png': '.png', 'image/webp': '.webp'}  # as imagesets/generate.py names them


def load(name):
    folder = IMAGESETS / name
    return folder, json.loads((folder / 'prompts.json').read_text()), json.loads((folder / 'manifest.json').read_text())


@pytest.mark.parametrize('name', SETS)
def test_manifest_matches_prompts_and_records_each_image(name):
    folder, prompts, manifest = load(name)
    assert [e['name'] for e in manifest] == [p['name'] for p in prompts]
    for prompt, entry in zip(prompts, manifest):
        for key in ('prompt', 'seed', 'requirements', 'expected_text'):
            assert entry[key] == prompt[key], f'{name}/{entry["name"]}: {key} differs from prompts.json'
        assert (folder / entry['file']).is_file(), f'{name}/{entry["file"]} is missing'
        assert isinstance(entry['cost'], (int, float)) and entry['cost'] > 0, 'cost must come from the reply'
        assert entry['model'] and entry['media_type'].startswith('image/')
        assert Path(entry['file']).suffix == EXTENSIONS[entry['media_type']], \
            f'{name}/{entry["file"]}: extension does not match {entry["media_type"]}'


@pytest.mark.parametrize('name', SETS)
def test_each_prompt_has_yes_no_requirements(name):
    _, prompts, _ = load(name)
    assert len(prompts) == 5
    for p in prompts:
        assert 3 <= len(p['requirements']) <= 4, f'{p["name"]}: three or four requirements'


def test_seeds_do_not_collide_across_sets():
    seeds = [p['seed'] for name in SETS for p in load(name)[1]]
    assert len(seeds) == len(set(seeds))
