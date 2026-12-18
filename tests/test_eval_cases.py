"""No-key tests for eval.py --cases (spec.md 3.5): the cheap-vs-strong critique comparison."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from fakes import run_async

import critique
import eval as evaluation

BRIEF = {'occasion': 'Wrestling match', 'aesthetic': 'Sporty', 'styling_preference': 'masculine',
         'notes': 'Clean, comfortable, steeze, young'}


class KeyedProvider:
    def configured(self):
        return True


def test_cases_send_the_same_requirements_the_app_sends(monkeypatch):
    """The comparison is only fair if each critic sees what the app's critic sees (services.py)."""
    seen = []

    async def fake_critique(provider, image, brief, weather, refs, attempt=1, model=None, *, requirements=None):
        seen.append({'model': model, 'requirements': requirements, 'refs': len(refs)})
        return {'model': model}

    monkeypatch.setattr(evaluation, 'OpenRouter', KeyedProvider)
    monkeypatch.setattr(evaluation, 'read_image', lambda path: f'data:{path}')
    monkeypatch.setattr(evaluation, 'critique_image', fake_critique)
    cases = [{'image': 'out.png', 'brief': BRIEF, 'references': ['shirt.png']}]

    results = run_async(lambda: evaluation.evaluate(cases, ['cheap', 'strong']))

    expected = critique.derive_requirements(BRIEF)
    assert expected, 'the brief should produce requirements'
    assert [s['model'] for s in seen] == ['cheap', 'strong']
    assert all(s['requirements'] == expected for s in seen)
    assert all(s['refs'] == 1 for s in seen)
    assert [r['model'] for r in results] == ['cheap', 'strong']


def test_cases_carry_the_case_label_into_results(monkeypatch):
    """CHECKS.md needs to say which case a critique belongs to, not just its index."""
    async def fake_critique(provider, image, brief, weather, refs, attempt=1, model=None, *, requirements=None):
        return {'model': model}

    monkeypatch.setattr(evaluation, 'OpenRouter', KeyedProvider)
    monkeypatch.setattr(evaluation, 'read_image', lambda path: path)
    monkeypatch.setattr(evaluation, 'critique_image', fake_critique)
    cases = [{'name': 'wrestling-retry', 'image': 'out.png', 'brief': BRIEF}]

    results = run_async(lambda: evaluation.evaluate(cases, ['cheap']))

    assert results[0]['name'] == 'wrestling-retry'
