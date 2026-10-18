"""Interactive paper builders: library key mapping and single-file bundling."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parents[2] / 'docs/explainer/interactive-paper'


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_library_key_matches_stored_format():
    key = load('build_atlas').key
    assert key(('m01', 'reflectivity')) == "'m01'|'reflectivity'"
    coupled = [('mr11_ml12', 'length'), ('mr21_ml22', 'length'), ('mr31_ml32', 'length')]
    assert key(coupled) == "['mr11_ml12', 'length']|['mr21_ml22', 'length']"


def test_bundle_inlines_every_local_asset():
    load('bundle').main()
    html = (HERE / 'dist/index.html').read_text()
    for name in ('paper.css', 'grid.js', 'content.js', 'charts.js', 'app.js'):
        assert f'"{name}"' not in html
    assert '<title>Transplanted Interferometers</title>' in html
    assert 'cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js' in html
