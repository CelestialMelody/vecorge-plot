"""绘制科研折线图和共用纵轴的双子图。

save_line_plot() 和 save_two_panel_plot() 导出论文版或详版的 PNG、SVG 和 PDF。
文件说明见 doc/mirror/src/line.py.md。
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from textwrap import wrap

from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import is_color_like
from matplotlib.figure import Figure
from matplotlib.ticker import FixedFormatter, FixedLocator


_RENDER = {
    'axes.linewidth': .65,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'svg.fonttype': 'none',
    'pdf.fonttype': 42,
}


@dataclass(frozen=True)
class Style:
    font_family: str = 'DejaVu Sans'
    font_size: float = 8
    tick_font_size: float = 7.5
    legend_font_size: float = 7.5
    title_font_size: float = 14
    line_width: float = 1.25
    marker_size: float = 3.6
    grid_color: str = '#dce2e9'
    reference_color: str = '#758192'
    title_color: str = '#253348'
    text_color: str = '#425268'

    def __post_init__(self):
        if not isinstance(self.font_family, str) or not self.font_family.strip():
            raise ValueError('font_family must be a nonempty font name')
        for name in ('font_size', 'tick_font_size', 'legend_font_size', 'title_font_size',
                     'line_width', 'marker_size'):
            value = getattr(self, name)
            if type(value) not in (int, float) or not isfinite(value) or value <= 0:
                raise ValueError(f'{name} must be a positive finite number')
        for name in ('grid_color', 'reference_color', 'title_color', 'text_color'):
            if not is_color_like(getattr(self, name)):
                raise ValueError(f'{name} must be a Matplotlib color')


@dataclass(frozen=True)
class Axis:
    label: str
    scale: str = 'linear'
    limits: tuple[float, float] | None = None
    ticks: Sequence[tuple[float, str]] | None = None


@dataclass(frozen=True)
class Series:
    label: str
    values: Sequence[float]
    color: str
    marker: str
    bounds: tuple[Sequence[float], Sequence[float]] | None = None


@dataclass(frozen=True)
class Details:
    title: str
    context: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class PlotPanel:
    x: Sequence[float]
    series: Sequence[Series]
    x_axis: Axis
    title: str
    connect: bool = True


def _figure(details, style, *, paper_size_mm=(90, 63)):
    if details is None:
        width, height = paper_size_mm
        return Figure(figsize=(width / 25.4, height / 25.4), facecolor='white', layout='constrained')

    body_scale = style.font_size / 8
    title_scale = style.title_font_size / 14
    titles = wrap(details.title, width=max(1, round(52 / title_scale)))
    context = [line for paragraph in details.context
               for line in wrap(paragraph, width=max(1, round(88 / body_scale)))]
    notes = [line for paragraph in details.notes
             for line in wrap(paragraph, width=max(1, round(105 / body_scale)))]
    title_bottom = (.26 + .24 * (len(titles) - 1)) * title_scale
    context_top = title_bottom + .24 * body_scale
    line_step = .15 * body_scale
    header = context_top + .24 * body_scale + line_step * len(context)
    footer = .55 * body_scale + line_step * len(notes)
    # 分别给页首、坐标区和页脚留出物理高度，长说明增加画布高度。
    height = header + 2.65 + footer
    figure = Figure(figsize=(172 / 25.4, height), facecolor='white')
    figure.subplots_adjust(left=.12, right=.98, top=1 - header / height, bottom=footer / height)
    for index, line in enumerate(titles):
        figure.text(.12, 1 - ((.26 + index * .24) * title_scale) / height, line,
                    fontsize=style.title_font_size, fontweight='bold', color=style.title_color)
    for index, line in enumerate(context):
        figure.text(.12, 1 - (context_top + index * line_step) / height, line, color=style.text_color)
    for index, line in enumerate(notes):
        offset = .13 * body_scale + (len(notes) - index - 1) * line_step
        figure.text(.12, offset / height, line, color=style.text_color)
    return figure


def _configure_axis(spec, values, *, set_scale, set_limits, axis):
    if spec.scale not in ('linear', 'log2', 'log10'):
        raise ValueError(f'unknown axis scale: {spec.scale}')
    limits = spec.limits
    if limits is not None and (len(limits) != 2 or not all(isfinite(value) for value in limits)
                               or limits[0] >= limits[1]):
        raise ValueError('axis limits must be two increasing finite numbers')
    if spec.scale != 'linear':
        ticks = (value for value, _ in (spec.ticks or ()))
        if any(not 0 < value or not isfinite(value) for value in (*values, *(limits or ()), *ticks)):
            raise ValueError('a logarithmic axis requires strictly positive finite values')
        set_scale('log', base=int(spec.scale[3:]))
        if limits is None and min(values) == max(values):
            value = min(values)
            # 在添加数据前固定单点范围，避免自动定界先访问重合端点。
            limits = (value / 1.25, value * 1.25)
    if limits is not None:
        set_limits(*limits)
    if spec.ticks:
        positions, labels = zip(*spec.ticks)
        # 图上的显式刻度不扩展用户指定的轴范围。
        axis.set_major_locator(FixedLocator(positions))
        axis.set_major_formatter(FixedFormatter(labels))


def _style_context(style):
    return rc_context({**_RENDER, 'font.family': 'sans-serif', 'font.sans-serif': [style.font_family],
                       'font.size': style.font_size, 'xtick.labelsize': style.tick_font_size,
                       'ytick.labelsize': style.tick_font_size, 'legend.fontsize': style.legend_font_size})


def _observations(series, reference):
    y = [reference] if reference is not None else []
    for line in series:
        y.extend(line.values)
        if line.bounds is not None:
            y.extend(value for bound in line.bounds for value in bound)
    return y


def _draw_plot(axis, x, series, *, x_label, y_label, reference, style, connect=True):
    if reference is not None:
        axis.axhline(reference, color=style.reference_color, linestyle=(0, (4, 3)), linewidth=.8, zorder=1)
    line_options = {} if connect else {'linestyle': 'None'}
    for line in series:
        if line.bounds is not None:
            low, high = line.bounds
            below = [value - bound for value, bound in zip(line.values, low, strict=True)]
            above = [bound - value for value, bound in zip(line.values, high, strict=True)]
            axis.errorbar(x, line.values, yerr=(below, above), fmt='none', color=line.color,
                          elinewidth=.6, capsize=1.7, alpha=.5, zorder=2)
        axis.plot(x, line.values, label=line.label, color=line.color, marker=line.marker,
                  linewidth=style.line_width, markersize=style.marker_size, markerfacecolor='white', markeredgewidth=.85,
                  zorder=3, **line_options)
    axis.set(xlabel=x_label, ylabel=y_label)
    axis.margins(x=.07, y=.06)
    axis.set_axisbelow(True)
    axis.grid(axis='y', color=style.grid_color, linewidth=.5)


def _save_figure(figure, stem):
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    png, svg, pdf = (stem.with_suffix(ext) for ext in ('.png', '.svg', '.pdf'))
    figure.savefig(png, dpi=600)
    figure.savefig(svg)
    figure.savefig(pdf)
    return png, svg, pdf


def save_line_plot(stem, x, series, *, x_axis, y_axis, reference=None, details=None, style=Style()):
    """导出共用横轴的折线图，区间上下界由调用方提供。"""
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
    with _style_context(style):
        figure = _figure(details, style, paper_size_mm=(172, 70))
        bottom, top = (0, .99) if details is None else (figure.subplotpars.bottom, figure.subplotpars.top)
        legend_height = (style.legend_font_size + 10) / (72 * figure.get_figheight())
        figure.set_layout_engine('constrained', rect=(0, bottom, 1, top - bottom - legend_height))
        FigureCanvasAgg(figure)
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
        figure.legend(legend.values(), legend.keys(), loc='upper center', bbox_to_anchor=(.5, top),
                      ncols=min(3, len(legend)), frameon=False, borderaxespad=0,
                      handlelength=1.4, handletextpad=.45, columnspacing=1.1)
        if reference is not None and reference_label:
            axes[1].annotate(reference_label, (1, reference), xycoords=('axes fraction', 'data'),
                             xytext=(4, 0), textcoords='offset points', va='center',
                             annotation_clip=False, fontsize=style.tick_font_size, color=style.text_color)
        return _save_figure(figure, stem)
