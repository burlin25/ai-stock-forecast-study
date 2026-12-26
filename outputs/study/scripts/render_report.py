"""Render an existing study report.json without modifying study records."""
import argparse
import html
import json
from pathlib import Path


def render(report, synthetic=False):
    esc = lambda value: html.escape(str(value), quote=True)
    pct = lambda value: '—' if value is None else f'{100 * value:.3f}%'
    daily = report.get('daily', [])
    rows = []
    for day in daily:
        cells = [day['session'], day.get('planned', 30), day.get('published', 0),
                 day.get('abstained', 0), day.get('missing', 0), day.get('pending_actual', 0),
                 day.get('scored', 0), pct(day.get('mean_improvement'))]
        rows.append('<tr>' + ''.join(f'<td>{esc(v)}</td>' for v in cells) + '</tr>')
    total = sum(d.get('planned', 30) for d in daily)
    published = sum(d.get('published', 0) for d in daily)
    scored = sum(d.get('scored', 0) for d in daily)
    value = report.get('primary_mean_improvement')
    result = 'No evaluation results yet' if value is None else 'Mean paired improvement: ' + pct(value)
    title = 'SYNTHETIC EXAMPLE — not study results' if synthetic else 'Stock forecast study'
    # Only allowlisted aggregate fields are exported; raw reasons may contain private paths.
    reasons = 'Abstentions, missing forecasts, and pending actual closes are shown separately below. Detailed source errors remain in the private audit archive.'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>
<style>body{{font:16px system-ui;max-width:1100px;margin:40px auto;padding:0 20px;color:#172b36;background:#f7fafb}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #ccd5da}}.scroll{{overflow:auto}}progress{{width:100%;height:24px}}</style>
<h1>{esc(title)}</h1><p>Status: {esc(report.get('config', {}).get('status', 'Unknown'))} · Phase: {esc(report.get('config', {}).get('phase', 'Unknown'))}</p>
<p>Snapshot: {esc(report.get('as_of', 'Unavailable'))}. This viewer does not refresh or collect data.</p>
<h2>{esc(result)}</h2><p>{len(daily)} planned sessions · {published}/{total} published attempts · {scored} scored pairs.</p>
<label>Publication coverage across all planned sessions <progress max="{max(total, 1)}" value="{published}">{published}/{total}</progress></label>
<p>Future sessions remain in the planned denominator. Practice forecasts are excluded by the source report's evaluation filter.</p><p>{reasons}</p>
<div class="scroll"><table><caption>Evaluation by planned session</caption><thead><tr>{''.join('<th scope="col">'+s+'</th>' for s in ['Session','Planned','Published','Abstained','Missing','Pending actual','Scored','Paired improvement'])}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<h2>Interpretation</h2><p>Positive paired improvement favors the forecasting arm. The primary result averages paired stocks within each day, then days equally. Coverage is essential context; missing predictions are not backfilled. This observational pilot uses dependent trading-day observations, a purposive stock sample, and an agent-assisted workflow with limited reproducibility. Results do not establish broad outperformance. This compact report does not display uncertainty intervals; consult the full study report before interpreting estimates.</p></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--synthetic', action='store_true')
    args = parser.parse_args()
    if args.output.suffix.lower() != '.html' or args.output.exists():
        parser.error('Output must be a new .html file; existing files are never overwritten')
    report = json.loads(args.input.read_text())
    with args.output.open('x', encoding='utf-8') as out:
        out.write(render(report, args.synthetic))


if __name__ == '__main__':
    main()
