"""用合成数据演示双图、分类热图和分组点图。见 doc/mirror/example/comparison.py.md。

从库根运行 .venv/bin/python example/comparison.py --output ./plot-demo。
"""

from argparse import ArgumentParser
from pathlib import Path

from vecorge_plot import (Axis, ColorScale, Details, PlotPanel, Series, ValueTable,
                          save_grouped_point_plot, save_heatmap, save_two_panel_plot)


def main():
    parser = ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    output = parser.parse_args().output
    rows = ['Cold', 'Warm']
    columns = ['Local', 'Remote', 'Mixed']
    ratios = [[.5, 1, 2], [.75, None, 1.5]]
    series = (
        Series('A', [1, 1.4, .9, 1.1, 1.6], '#0072b2', 's',
               ([.8, 1.2, .7, 1, 1.5], [1.3, 1.8, 1, 1.4, 1.8])),
        Series('B', [1.3, 1.1, 1.2, 1.5, 1.8], '#cc5a16', '^'),
    )
    left = PlotPanel([0, 1, 2], [Series('A', [1, 1.4, .9], '#0072b2', 's')],
                     Axis('Items', ticks=[(0, '7'), (1, '8'), (2, '9')]), 'a  Boundary', connect=False)
    right = PlotPanel([8, 16, 32], [Series('A', [1.4, 1.1, 1.6], '#0072b2', 's')],
                      Axis('Items', 'log2', ticks=[(n, str(n)) for n in (8, 16, 32)]), 'b  Size scaling')
    y = Axis('Baseline / candidate (×)')
    for version in ('paper', 'detail'):
        root = output / version

        def details(title, note):
            return Details(title, ('Synthetic measurements',), (note,)) if version == 'detail' else None

        save_heatmap(root / 'ratio', ratios, row_labels=rows, column_labels=columns,
                     color_scale=ColorScale(y.label, 'log10', 'RdBu', center=1),
                     details=details('Time ratio by condition', 'Above 1× the candidate is faster. A dash marks an untested case.'))
        save_two_panel_plot(root / 'panels', left, right, y_axis=y, reference=1, reference_label='1×',
                            details=details('Boundary and scaling', 'Both panels show the same observation at 8 items.'))
        save_grouped_point_plot(root / 'groups', ['7', '8', '9', '16', '32'], series, x_label='Items',
                                y_axis=y, reference=1, table=ValueTable(emphasis=(0,)), max_columns=3,
                                details=details('Comparison by size', 'Whiskers show supplied bounds for A.'))


if __name__ == '__main__':
    main()
