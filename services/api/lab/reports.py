"""Measured tables, grouped statistics, genuine XLSX/CSV/JSON and standalone SVG charts."""
import csv
import html
import io
import json
from pathlib import Path
import statistics
import zipfile
from xml.sax.saxutils import escape
from .common import write

FIELDS = ['id', 'status', 'model_id', 'checkpoint', 'dataset_id', 'scene_id', 'views', 'resolution', 'precision', 'optimization', 'repeat', 'start_type', 'warmup', 'model_loading_seconds', 'preprocessing_seconds', 'inference_seconds', 'geometry_processing_seconds', 'export_seconds', 'total_seconds', 'gpu_peak_allocated_bytes', 'gpu_peak_reserved_bytes', 'cpu_peak_rss_bytes', 'raw_points', 'refined_points', 'vertices', 'triangles', 'boundary_edges', 'components', 'degenerate_faces', 'output_bytes', 'accuracy', 'error', 'comparison_group']


def excel(path, rows):
    data = [FIELDS] + [[row.get(key) for key in FIELDS] for row in rows]
    sheet = ['<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
    for index, values in enumerate(data, 1):
        cells = []
        for col, value in enumerate(values):
            letter = ''; number = col + 1
            while number:
                number, rem = divmod(number - 1, 26); letter = chr(65 + rem) + letter
            ref = letter + str(index)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                cells.append(f'<c r="{ref}"><v>{value}</v></c>')
            else:
                value = '' if value is None else str(value)
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(value)}</t></is></c>')
        sheet.append(f'<row r="{index}">' + ''.join(cells) + '</row>')
    sheet.append('</sheetData></worksheet>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        archive.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Measured runs" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', ''.join(sheet))


def aggregate(rows):
    groups = {}
    for row in rows:
        if row.get('warmup'): continue
        key = (row.get('model_id'), row.get('configuration_id'), row.get('scene_id'), row.get('views'), row.get('start_type'), row.get('comparison_group'))
        groups.setdefault(key, []).append(row)
    summaries = []
    for key, selected in groups.items():
        good = [row for row in selected if row['status'] == 'completed']
        record = {'model_id': key[0], 'configuration_id': key[1], 'scene_id': key[2], 'views': key[3], 'start_type': key[4], 'comparison_group': key[5],
                  'completed': len(good), 'failed': len(selected) - len(good), 'success_rate': len(good) / len(selected), 'failure_rate': 1 - len(good) / len(selected), 'metrics': {}}
        for field in ['inference_seconds', 'total_seconds', 'gpu_peak_allocated_bytes', 'output_bytes']:
            values = [r[field] for r in good if r.get(field) is not None]
            if values:
                record['metrics'][field] = {'mean': statistics.mean(values), 'std_sample': statistics.stdev(values) if len(values) > 1 else None, 'median': statistics.median(values), 'min': min(values), 'max': max(values), 'count': len(values)}
        summaries.append(record)
    return summaries


def save_reports(directory, rows, experiment):
    directory = Path(directory)
    write(directory / 'summary.json', {'experiment': experiment['id'], 'rows': rows, 'statistics': aggregate(rows)})
    with (directory / 'summary.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream); writer.writerow(FIELDS)
        for row in rows:
            values = [row.get(key, '') for key in FIELDS]
            writer.writerow(["'" + value if isinstance(value, str) and value.startswith(('=', '+', '-', '@')) else value for value in values])
    excel(directory / 'summary.xlsx', rows)
    charts = directory / 'charts'; charts.mkdir(exist_ok=True)
    good = [r for r in rows if r['status'] == 'completed' and not r.get('warmup')]
    for field in ['inference_seconds', 'total_seconds', 'gpu_peak_allocated_bytes', 'checkpoint_bytes', 'output_bytes', 'boundary_edges', 'components', 'refined_points']:
        values = [row for row in good if isinstance(row.get(field), (int, float))][:100]
        maximum = max((row[field] for row in values), default=1) or 1
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{max(140, 70 + len(values) * 32)}" viewBox="0 0 1000 {max(140, 70 + len(values) * 32)}"><rect width="100%" height="100%" fill="#fff"/><g font-family="sans-serif" font-size="12"><text x="20" y="25">{field} — measured runs; differing configurations are not a ranking</text>']
        for i, row in enumerate(values):
            y = 55 + 32 * i
            label = html.escape(f"{row['model_id']} / {row['views']}v / {row['id'][-6:]}")
            svg.append(f'<text x="20" y="{y+14}">{label}</text><rect x="310" y="{y}" width="{row[field]/maximum*540:.2f}" height="20" fill="#6b55df"/><text x="{320+row[field]/maximum*540:.2f}" y="{y+14}">{row[field]:.4g}</text>')
        svg.append('</g></svg>'); (charts / (field + '.svg')).write_text(''.join(svg), encoding='utf-8')
    # Geometry diagnostics are not accuracy or a ranking. Preserve configuration
    # labels so different resolution/precision/settings are visible at each point.
    for name, xfield, yfield in [('views_time', 'views', 'total_seconds'), ('views_geometry', 'views', 'boundary_edges'), ('geometry_compute', 'inference_seconds', 'boundary_edges')]:
        selected = [r for r in good if isinstance(r.get(xfield), (int, float)) and isinstance(r.get(yfield), (int, float))]
        xmax = max((r[xfield] for r in selected), default=1) or 1
        ymax = max((r[yfield] for r in selected), default=1) or 1
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="420" viewBox="0 0 1000 420"><rect width="100%" height="100%" fill="white"/><g font-family="sans-serif" font-size="12"><text x="20" y="25">{name}: measured diagnostics; boundary edges are not accuracy</text><path d="M80 55V350H940" stroke="#333" fill="none"/><text x="360" y="395">{xfield}: 0 to {xmax:.4g}</text><text x="85" y="48">{yfield}: 0 to {ymax:.4g}</text>']
        for r in selected:
            title = html.escape(f"{r['model_id']} {r['views']}v {r['resolution']}px {r['precision']} config={r.get('configuration_id')} x={r[xfield]:.6g} y={r[yfield]:.6g}")
            svg.append(f'<circle cx="{80+r[xfield]/xmax*850:.2f}" cy="{350-r[yfield]/ymax*280:.2f}" r="5" fill="#6b55df" opacity=".65"><title>{title}</title></circle>')
        svg.append('</g></svg>'); (charts / (name + '.svg')).write_text(''.join(svg), encoding='utf-8')
    evaluated = [r for r in good if r.get('accuracy')]
    label = 'Accuracy N/A: no executed aligned reference evaluation' if not evaluated else f'{len(evaluated)} evaluated runs; see accuracy.json for metric-specific protocols'
    (charts / 'accuracy.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="140"><rect width="100%" height="100%" fill="white"/><text x="20" y="60" font-family="sans-serif" font-size="16">{html.escape(label)}</text></svg>', encoding='utf-8')
    lines = ['# ' + experiment['name'], '', experiment.get('description', ''), '', 'Generated from actual durable run records. Accuracy is N/A unless aligned reference evaluation was executed.', '', '| Run | Model | Status | Views | Inference s | Total s | Error |', '| --- | --- | --- | ---: | ---: | ---: | --- |']
    for row in rows:
        lines.append('| ' + ' | '.join(str(row.get(k, 'N/A')).replace('|', '\\|').replace('\n', ' ') for k in ['id', 'model_id', 'status', 'views', 'inference_seconds', 'total_seconds', 'error']) + ' |')
    lines += ['', 'Cold/warm starts and warmups are recorded separately. Point/triangle counts and self-consistency are not accuracy. Geometry coordinates may have arbitrary or learned uncalibrated scale. Energy is unavailable unless device power sampling succeeds. Cost is unavailable without explicit tariff and measured energy.']
    (directory / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
