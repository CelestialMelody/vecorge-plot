"""合成观测回归。运行 python -m unittest discover -s test。见 doc/mirror/test/test_plot.py.md。"""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from xml.etree import ElementTree

from matplotlib import rc_context
from PIL import Image

from vecorge_plot import (Axis, ColorScale, Details, PlotPanel, Series, Style, ValueTable,
                          save_grouped_point_plot, save_heatmap, save_line_plot, save_two_panel_plot)
from vecorge_plot.grouped import _blocks
from vecorge_plot.heatmap import _normalization


class PlotTests(TestCase):
    def setUp(self):
        self.line = Series('Method', (1, 2), 'navy', 's', ((.5, 1.8), (1.5, 2.4)))
        self.scale = ColorScale('Ratio', 'log10', 'RdBu', center=1)

    def test_center_and_range(self):
        for values in ([.2, .8], [2, 3], [.5, 1, 3], [1]):
            norm = _normalization(self.scale, values)
            self.assertAlmostEqual(norm(1), .5)
            self.assertAlmostEqual(norm(.5) + norm(2), 1)
            self.assertGreater(norm.vmin, 0)
        linear = _normalization(replace(self.scale, scale='linear'), [.5, 1.2])
        self.assertEqual((linear.vmin, linear.vmax), (.5, 1.5))
        self.assertEqual(_normalization(ColorScale('s', 'log10'), [.001, .002]).vmin, .001)
        self.assertEqual(_normalization(ColorScale('×', 'log10', reference=1), [2, 4]).vmin, 1)

    def test_bad_matrix(self):
        for values in ([], [[1]], [[1, None], [2]], [[None, None]], [[1, 0]], [[1, -1]],
                       [[1, float('inf')]], [[float('nan'), 2]]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                save_heatmap('unused', values, row_labels=['A'], column_labels=['C', 'D'], color_scale=self.scale)
        for scale in (replace(self.scale, limits=(.5, 4)), replace(self.scale, ticks=[(0, '0')]),
                      replace(self.scale, reference=-1), replace(self.scale, limits=(1, 1))):
            with self.assertRaises(ValueError):
                _normalization(scale, [.5, 2])

    def test_bad_series(self):
        for line in (replace(self.line, values=[1]), replace(self.line, values=[1, float('nan')]),
                     replace(self.line, bounds=([0, 3], [1, 4])), replace(self.line, bounds=([0], [1, 2]))):
            with self.assertRaises(ValueError):
                save_line_plot('unused', [1, 2], [line], x_axis=Axis('n'), y_axis=Axis('v'))
        for kw in (dict(reference=0), dict(table=ValueTable(emphasis=(1,))), dict(max_columns=0)):
            with self.assertRaises(ValueError):
                save_grouped_point_plot('unused', ['b', 'a'], [self.line], x_label='N', y_axis=Axis('Y', 'log2'), **kw)

    def test_manual_limits_and_legend(self):
        axis = Axis('Y', limits=(0, 2))
        with patch('vecorge_plot.line._save_figure'), self.assertWarnsRegex(UserWarning, 'limits exclude'):
            save_line_plot('unused', [1, 2], [self.line], x_axis=Axis('Size'), y_axis=axis)
        with self.assertRaisesRegex(ValueError, 'limits exclude'):
            save_grouped_point_plot('unused', ['A', 'B'], [self.line], x_label='Case', y_axis=axis)
        left = PlotPanel([1, 2], [self.line], Axis('X'), 'First')
        right = replace(left, series=[replace(self.line, marker='o')])
        with self.assertRaisesRegex(ValueError, 'shared legend'):
            save_two_panel_plot('unused', left, right, y_axis=Axis('Y'))

    def test_grouped_requires_visible_markers(self):
        with patch('vecorge_plot.grouped._save_figure'), self.assertRaisesRegex(ValueError, 'marker'):
            save_grouped_point_plot('unused', ['A', 'B'], [replace(self.line, marker='None', bounds=None)],
                                    x_label='Case', y_axis=Axis('Y'))

    def test_near_equal_color_ticks(self):
        with patch('vecorge_plot.heatmap._save_figure', side_effect=lambda fig, stem: fig):
            fig = save_heatmap('unused', [[1, 1.005]], row_labels=['Time'], column_labels=['A', 'B'],
                               color_scale=self.scale)
        labels = [tick.get_text() for tick in fig.axes[1].get_yticklabels()]
        self.assertEqual(len(set(labels)), 5)
        self.assertEqual(labels[2], '1')
        self.assertLessEqual(max(map(len, labels)), 8)

    def test_color_center_survives_reference(self):
        with patch('vecorge_plot.heatmap._save_figure', side_effect=lambda fig, stem: fig):
            fig = save_heatmap('unused', [[.5, 2]], row_labels=['Time'], column_labels=['A', 'B'],
                               color_scale=replace(self.scale, reference=1.1))
        self.assertIn(1, fig.axes[1].get_yticks())
        self.assertIn(1.1, fig.axes[1].get_yticks())

    def test_multiline_shared_legend(self):
        lines = [replace(self.line, label=f'Group {i}') for i in range(7)]
        panel = PlotPanel([1, 2], lines, Axis('X'), 'Boundary')
        with patch('vecorge_plot.line._save_figure', side_effect=lambda fig, stem: fig):
            fig = save_two_panel_plot('unused', panel, panel, y_axis=Axis('Y'))
        fig.canvas.draw()
        legend = fig.legends[0].get_window_extent()
        for ax in fig.axes:
            self.assertLess(ax.get_tightbbox(fig.canvas.get_renderer()).y1, legend.y0)

    def test_blocks(self):
        for n, expected in [(7, [7]), (11, [6, 5]), (17, [9, 8]), (23, [8, 8, 7])]:
            labels = list(range(n))
            parts = _blocks(labels, [self.line], Style(), None, 10, None)
            self.assertEqual([len(labels[b]) for b in parts], expected)
            self.assertEqual([v for b in parts for v in labels[b]], labels)
        self.assertGreater(len(_blocks(['Long category name'] * 7, [self.line], Style(), None, None, None)), 1)

    def test_shared_scale_and_table(self):
        for count in (1, 2, 3, 5):
            series = [replace(self.line, label=str(i), bounds=None if i else self.line.bounds) for i in range(count)]
            with patch('vecorge_plot.grouped._save_figure', side_effect=lambda fig, stem: fig):
                fig = save_grouped_point_plot('unused', ['X', 'Y'], series, x_label='Case',
                                              y_axis=Axis('Time', 'log10'), table=ValueTable(emphasis=(0,)),
                                              reference=1, reference_label='Equal', max_columns=1)
            fig.canvas.draw()
            a, grid, b, last = fig.axes
            self.assertEqual(a.get_ylim(), b.get_ylim())
            self.assertLess(a.get_ylim()[0], .5)
            self.assertGreater(a.get_ylim()[1], 2.4)
            self.assertEqual([t.get_text() for t in grid.texts], ['1.00'] * count)
            self.assertEqual(last.texts[0].get_text(), '2.00')
            self.assertEqual(grid.texts[0].get_weight(), 'bold')
            self.assertAlmostEqual(grid.transData.transform((0, 0))[0], a.transData.transform((0, 1))[0])
            xs = [c.lines[0].get_xdata()[0] for c in a.containers]
            self.assertEqual(len(set(xs)), count)
            self.assertAlmostEqual(sum(xs), 0)
            self.assertEqual(list(a.collections[0].get_segments()[0][:, 1]), [.5, 1.5])

    def test_exports(self):
        panel = PlotPanel([1, 2], [self.line], Axis('X'), 'Boundary', connect=False)
        with TemporaryDirectory() as tmp, rc_context({'savefig.bbox': 'tight'}):
            for details in (None, Details('Synthetic', ('Test run',), ('Observed range',))):
                root = Path(tmp) / ('detail' if details else 'paper')
                options = dict(y_axis=Axis('Y'), details=details, reference=1)
                outputs = [
                    save_line_plot(root / 'line', panel.x, panel.series, x_axis=panel.x_axis, **options),
                    save_two_panel_plot(root / 'dual', panel, replace(panel, connect=True), **options),
                    save_grouped_point_plot(root / 'group', ['B', 'A'], panel.series, x_label='Size', **options),
                    save_heatmap(root / 'heat', [[.5, None], [1.00024, 2]], row_labels=['Q', 'P'],
                                 column_labels=['Z', 'A'], color_scale=self.scale, details=details),
                ]
                for png, svg, pdf in outputs:
                    with Image.open(png) as im:
                        self.assertAlmostEqual(im.info['dpi'][0], 600, places=1)
                        width = float(ElementTree.parse(svg).getroot().get('width')[:-2])
                        mm = 90 if details is None and png.stem == 'line' else 172
                        self.assertAlmostEqual(width / 72 * 25.4, mm, places=4)
                        self.assertLessEqual(abs(im.width - width / 72 * 600), 1)
                    self.assertEqual(pdf.read_bytes()[:5], b'%PDF-')
                    self.assertIn('<text', svg.read_text())
                heat = ElementTree.parse(outputs[-1][1])
                self.assertFalse(heat.findall('.//{*}image'))
                labels = [t.text for t in heat.findall('.//{*}text')]
                self.assertEqual(labels[:8], ['Z', 'A', 'Q', 'P', '0.500', '—', '1.000', '2.000'])
