"""绘制科研折线图和共用纵轴的双子图。

save_line_plot() 和 save_two_panel_plot() 导出论文版或详版的 PNG、SVG 和 PDF。
文件说明见 doc/mirror/src/line.py.md。
"""

from matplotlib.backends.backend_agg import FigureCanvasAgg

from .export import _save_figure
from .layout import WIDE_MM, _configure_axis, _figure, _observations, _style_context
from .model import Axis, Details, PlotPanel, Series, Style, error_lengths, validate_series


def _draw_plot(axis, x, series, *, x_label, y_label, reference, style, connect=True):
    if reference is not None:
        axis.axhline(reference, color=style.reference_color, linestyle=(0, (4, 3)), linewidth=.8, zorder=1)
    line_options = {} if connect else {'linestyle': 'None'}
    for line in series:
        if line.bounds is not None:
            axis.errorbar(x, line.values, yerr=error_lengths(line), fmt='none', color=line.color,
                          elinewidth=.6, capsize=1.7, alpha=.5, zorder=2)
        axis.plot(x, line.values, label=line.label, color=line.color, marker=line.marker,
                  linewidth=style.line_width, markersize=style.marker_size, markerfacecolor='white', markeredgewidth=.85,
                  zorder=3, **line_options)
    axis.set(xlabel=x_label, ylabel=y_label)
    axis.margins(x=.07, y=.06)
    axis.set_axisbelow(True)
    axis.grid(axis='y', color=style.grid_color, linewidth=.5)


def save_line_plot(stem, x, series, *, x_axis, y_axis, reference=None, details=None, style=Style()):
    """导出共用横轴的折线图，区间上下界由调用方提供。"""
    validate_series(x, series)
    with _style_context(style):
        figure = _figure(details, style)
        FigureCanvasAgg(figure)
        axis = figure.subplots()
        _configure_axis(x_axis, x, set_scale=axis.set_xscale, set_limits=axis.set_xlim, axis=axis.xaxis)
        _configure_axis(y_axis, _observations(series, reference),
                        set_scale=axis.set_yscale, set_limits=axis.set_ylim, axis=axis.yaxis)
        _draw_plot(axis, x, series, x_label=x_axis.label, y_label=y_axis.label, reference=reference, style=style)
        location, anchor_x = ('lower center', .5) if details is None else ('lower left', 0)
        axis.legend(loc=location, bbox_to_anchor=(anchor_x, 1.015), ncols=min(3, len(series)),
                    frameon=False, borderaxespad=0, handlelength=1.4, handletextpad=.45,
                    columnspacing=1.1)
        return _save_figure(figure, stem)


def save_two_panel_plot(stem, left, right, *, y_axis, reference=None, reference_label=None,
                        details=None, style=Style()):
    """导出共用纵轴和图例的左右子图。各子图分别选择横轴和是否连线。"""
    appearances = {}
    for panel in (left, right):
        validate_series(panel.x, panel.series)
        for line in panel.series:
            key = (line.color, line.marker)
            if appearances.setdefault(line.label, key) != key:
                raise ValueError(f'{line.label}: inconsistent color or marker for a shared legend')
    with _style_context(style):
        figure = _figure(details, style, paper_size_mm=(WIDE_MM, 70))
        bottom, top = (0, .99) if details is None else (figure.subplotpars.bottom, figure.subplotpars.top)
        canvas = FigureCanvasAgg(figure)
        axes = figure.subplots(1, 2, sharey=True)
        common_y = _observations((*left.series, *right.series), reference)
        _configure_axis(y_axis, common_y,
                        set_scale=axes[0].set_yscale, set_limits=axes[0].set_ylim, axis=axes[0].yaxis)
        legend = {}
        for axis, panel in zip(axes, (left, right), strict=True):
            _configure_axis(panel.x_axis, panel.x, set_scale=axis.set_xscale,
                            set_limits=axis.set_xlim, axis=axis.xaxis)
            _draw_plot(axis, panel.x, panel.series, x_label=panel.x_axis.label,
                       y_label=y_axis.label if axis is axes[0] else '', reference=reference, style=style,
                       connect=panel.connect)
            axis.set_title(panel.title, loc='left', fontsize=style.font_size, fontweight='bold')
            handles, labels = axis.get_legend_handles_labels()
            for handle, label in zip(handles, labels, strict=True):
                legend.setdefault(label, handle)
        shared = figure.legend(legend.values(), legend.keys(), loc='upper center', bbox_to_anchor=(.5, top),
                               ncols=min(3, len(legend)), frameon=False, borderaxespad=0,
                               handlelength=1.4, handletextpad=.45, columnspacing=1.1)
        # 保持原单行图例的留白，多行时按实际高度给子图标题留出空间。
        measured = shared.get_window_extent(canvas.get_renderer()).height / figure.bbox.height
        legend_height = max((style.legend_font_size + 10) / (72 * figure.get_figheight()), measured)
        figure.set_layout_engine('constrained', rect=(0, bottom, 1, top - bottom - legend_height))
        if reference is not None and reference_label:
            axes[1].annotate(reference_label, (1, reference), xycoords=('axes fraction', 'data'),
                             xytext=(4, 0), textcoords='offset points', va='center',
                             annotation_clip=False, fontsize=style.tick_font_size, color=style.text_color)
        return _save_figure(figure, stem)
