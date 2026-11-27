"""Summarise ReBench results as a table: one row per benchmark, and for each
VM (executor) the average and standard deviation of the 'total' criterion.
Every VM other than BASELINE also gets a speedup column:
BASELINE avg / VM avg (> 1 means the VM is faster than the baseline).

Usage (from the build directory, like generatePlots.py):
    python ../scripts/generateTable.py [data_dir] [output_dir]

Defaults: data_dir=./data, output_dir=./tables
Writes <output_dir>/summary.md (Markdown table), <output_dir>/summary.png
(the rendered table, needs matplotlib) and <output_dir>/summary.csv, and
prints the Markdown table to stdout.
"""
import csv
import os
import statistics
import sys

DATA_FILES = ['pharo', 'bloc', 'cormas', 'microdown', 'dataFrame', 'honeyGinger']
CRITERION = 'total'
BASELINE = 'pharo-10'


def read_file(file_path, results, units):
    if not os.path.exists(file_path):
        print(f'Skipping {file_path}. File does not exists', file=sys.stderr)
        return

    with open(file_path, 'r') as file:
        lines = [line for line in file if not line.startswith('#')]

    for row in csv.DictReader(lines, dialect='excel-tab'):
        if row['criterion'] != CRITERION:
            continue
        key = (row['suite'], row['benchmark'])
        results.setdefault(key, {}).setdefault(row['executor'], []).append(float(row['value']))
        units[key] = row['unit']


def stats(values):
    if not values:
        return None, None
    avg = statistics.mean(values)
    std = statistics.stdev(values) if len(values) > 1 else 0.0
    return avg, std


def fmt(kind, v):
    if v is None:
        return '-'
    if kind == 'speedup':
        return f'{v:.2f}x'
    return f'{v:,.2f}'


def main():
    data_dir = sys.argv[1] if len(sys.argv) > 1 else './data'
    output_dir = sys.argv[2] if len(sys.argv) > 2 else './tables'

    results = {}
    units = {}
    for name in DATA_FILES:
        read_file(os.path.join(data_dir, name + '.data'), results, units)

    if not results:
        print('No data found', file=sys.stderr)
        return

    vms = sorted({vm for per_vm in results.values() for vm in per_vm})
    has_baseline = BASELINE in vms
    if not has_baseline:
        print(f'Baseline VM {BASELINE} not found, no speedup columns', file=sys.stderr)

    # Column groups: (VM, [sub-columns]). Non-baseline VMs get a speedup column.
    groups = []
    for vm in vms:
        subs = ['avg', 'stddev']
        if has_baseline and vm != BASELINE:
            subs.append('speedup')
        groups.append((vm, subs))
    kinds = [k for _, subs in groups for k in subs]

    rows = []
    for key in sorted(results):
        per_vm = {vm: stats(results[key].get(vm, [])) for vm in vms}
        base_avg = per_vm[BASELINE][0] if has_baseline else None
        values = []
        for vm, subs in groups:
            avg, std = per_vm[vm]
            values += [avg, std]
            if 'speedup' in subs:
                values.append(base_avg / avg if base_avg and avg else None)
        rows.append((list(key) + [units[key]], values))

    os.makedirs(output_dir, exist_ok=True)

    # CSV: two header rows, the first one groups the columns by VM.
    with open(os.path.join(output_dir, 'summary.csv'), 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['', '', ''] + [vm if i == 0 else '' for vm, subs in groups for i in range(len(subs))])
        writer.writerow(['suite', 'benchmark', 'unit'] + kinds)
        for labels, values in rows:
            writer.writerow(labels + ['' if v is None else f'{v:.4f}' if k == 'speedup' else f'{v:.2f}'
                                      for k, v in zip(kinds, values)])

    # Markdown: the VM name goes in each column header to keep the grouping.
    header = ['Suite', 'Benchmark', 'Unit'] + [f'{vm} {k}' for vm, subs in groups for k in subs]
    md = ['| ' + ' | '.join(header) + ' |',
          '|' + '---|' * 3 + '---:|' * len(kinds)]
    for labels, values in rows:
        md.append('| ' + ' | '.join(labels + [fmt(k, v) for k, v in zip(kinds, values)]) + ' |')
    if has_baseline:
        md.append('')
        md.append(f'speedup = {BASELINE} avg / VM avg (> 1 means faster than {BASELINE}).')
    text = '\n'.join(md) + '\n'

    with open(os.path.join(output_dir, 'summary.md'), 'w') as file:
        file.write(text)
    print(text)

    body = [labels + [fmt(k, v) for k, v in zip(kinds, values)] for labels, values in rows]
    render_png(groups, body, os.path.join(output_dir, 'summary.png'))


def render_png(groups, body, png_path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    header = ['Suite', 'Benchmark', 'Unit'] + [k for _, subs in groups for k in subs]
    n_cols = len(header)

    header_color = '#d9e2f3'
    stripe_color = '#f5f5f5'
    char_w = 0.085   # inches per character at fontsize 9
    row_h = 0.3      # inches per row
    pad = 0.08       # inches of horizontal padding inside cells

    # Column widths (in inches) from the longest text in each column.
    widths = [char_w * (max(len(r[c]) for r in [header] + body) + 2) for c in range(n_cols)]
    spans = []
    col = 3
    for vm, subs in groups:
        span = range(col, col + len(subs))
        extra = char_w * (len(vm) + 2) - sum(widths[c] for c in span)
        if extra > 0:
            widths[col] += extra
        spans.append((vm, col, col + len(subs)))
        col += len(subs)
    xs = [sum(widths[:c]) for c in range(n_cols + 1)]
    total_w = xs[-1]
    n_rows = len(body) + 2
    total_h = n_rows * row_h

    fig = plt.figure(figsize=(total_w, total_h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, total_w)
    ax.set_ylim(total_h, 0)  # row 0 at the top
    ax.axis('off')

    def cell(x0, x1, r, text, loc, color, bold=False, rows=1):
        y = r * row_h
        ax.add_patch(Rectangle((x0, y), x1 - x0, rows * row_h, facecolor=color,
                               edgecolor='black', linewidth=0.8))
        tx = {'left': x0 + pad, 'right': x1 - pad, 'center': (x0 + x1) / 2}[loc]
        ax.text(tx, y + rows * row_h / 2, text, ha=loc, va='center', fontsize=9,
                weight='bold' if bold else 'normal')

    # Header: the first three columns span both header rows.
    for c in range(3):
        cell(xs[c], xs[c + 1], 0, header[c], 'center', header_color, bold=True, rows=2)
    for vm, c0, c1 in spans:
        cell(xs[c0], xs[c1], 0, vm, 'center', header_color, bold=True)
    for c in range(3, n_cols):
        cell(xs[c], xs[c + 1], 1, header[c], 'center', header_color, bold=True)
    # Body.
    for r, row in enumerate(body, start=2):
        color = stripe_color if r % 2 == 1 else 'white'
        for c, text in enumerate(row):
            cell(xs[c], xs[c + 1], r, text, 'left' if c < 3 else 'right', color)

    plt.savefig(png_path, dpi=200, bbox_inches='tight', pad_inches=0.1)
    plt.close(fig)


if __name__ == '__main__':
    main()
