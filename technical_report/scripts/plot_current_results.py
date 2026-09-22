"""Regenerate current verified figures, table and their provenance manifest."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab.search_view.paper import render
from plot_search_reasoning import render as render_reasoning


def main():
    render()
    render_reasoning()
    source = ROOT / 'run_data/architecture-search/search-view-20260922'
    report = ROOT / 'technical_report'
    data = json.loads((source / 'curves.json').read_text())
    table = ['\\begin{tabular}{@{}lrrrrr@{}}', '\\toprule',
             'Method & 423 loss & $\\Delta_{423}$ & 424 loss & $\\Delta_{424}$ & Mean $\\Delta$ \\\\', '\\midrule']
    for method in ('Native', 'Fixed + Adam', 'BASIN', 'QN'):
        a, b = [data['panels'][k][method]['endpoint'] for k in ('423', '424')]
        da, db = [data['panels'][k][method]['endpoint']-data['panels'][k]['Native']['endpoint'] for k in ('423', '424')]
        table.append(f'{method} & ${a:.6f}$ & ${da:+.6f}$ & ${b:.6f}$ & ${db:+.6f}$ & ${(da+db)/2:+.6f}$ \\\\')
    table.extend(['\\bottomrule', '\\end{tabular}'])
    (report / 'tables').mkdir(exist_ok=True)
    (report / 'tables/architecture_endpoints.tex').write_text('\n'.join(table)+'\n')
    for extension in ('pdf', 'svg', 'png'):
        shutil.copy2(source / f'loss-curves.{extension}', report / f'figures/architecture_anytime.{extension}')
    shutil.copy2(source / 'curves.json', report / 'figures/architecture_anytime-data.json')
    names = [f'figures/{name}.{ext}' for name in ('architecture_anytime', 'search_reasoning')
             for ext in ('pdf', 'svg', 'png')]
    names += ['figures/architecture_anytime-data.json', 'tables/architecture_endpoints.tex']
    manifest = dict(verification_sha256=data['verification_sha256'],
                    style=dict(package='tueplots==0.2.4', width_inches=6.55,
                               inspiration='https://github.com/ChenLiu-1996/figures4papers',
                               source='lab/search_view/publication_style.py'),
                    files={n: hashlib.sha256((report/n).read_bytes()).hexdigest() for n in names},
                    concept_figure='Analytic toy surface and hypothetical branches; not fitted to detector data.')
    (report / 'figures/current-evidence-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    # Include the conceptual figure in the same lightweight reading page.
    svg = (report / 'figures/search_reasoning.svg').read_text()
    section = '<h2>How we reason about search</h2><figure>'+svg[svg.index('<svg'):]+'<figcaption>Conceptual diagram: a shared toy landscape illustrates refinement and proposal branches. It is not a reconstruction of a detector or a comparison of measured trajectories.</figcaption></figure>'
    page = source / 'index.html'
    page.write_text(page.read_text().replace('<h2>Four-hour results</h2>', section+'<h2>Four-hour results</h2>'))
    view_manifest = json.loads((source / 'manifest.json').read_text())
    view_manifest['files']['index.html'] = hashlib.sha256(page.read_bytes()).hexdigest()
    view_manifest['concept_svg_sha256'] = hashlib.sha256((report / 'figures/search_reasoning.svg').read_bytes()).hexdigest()
    (source / 'manifest.json').write_text(json.dumps(view_manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
