"""共用画布、坐标与字体。见 doc/mirror/src/layout.py.md。"""

from math import isfinite
from textwrap import wrap
from warnings import warn

from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.ticker import FixedFormatter, FixedLocator


WIDE_MM = 172

_RENDER = {
    'savefig.bbox': None,
    'axes.linewidth': .65,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'svg.fonttype': 'none',
    'pdf.fonttype': 42,
}


def _figure(details, style, *, paper_size_mm=(90, 63), body_height=2.65):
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
    height = header + body_height + footer
    figure = Figure(figsize=(WIDE_MM / 25.4, height), facecolor='white')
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
    if not all(map(isfinite, values)) or any(not isfinite(tick) for tick, _ in (spec.ticks or ())):
        raise ValueError('axis observations and ticks must be finite')
    limits = spec.limits
    if limits is not None and (len(limits) != 2 or not all(isfinite(value) for value in limits)
                               or limits[0] >= limits[1]):
        raise ValueError('axis limits must be two increasing finite numbers')
    if limits is not None and (min(values) < limits[0] or max(values) > limits[1]):
        warn(f'{spec.label}: axis limits exclude observations or reference', UserWarning, stacklevel=3)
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


def chart_figure(details, style, height):
    """为固定宽度的分类图保留独立的图内、页首和页脚空间。高度单位为英寸。"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = _figure(details, style, paper_size_mm=(WIDE_MM, height * 25.4), body_height=height)
    FigureCanvasAgg(fig)
    if details is not None:
        bottom, top = fig.subplotpars.bottom, fig.subplotpars.top
        fig.set_layout_engine('constrained', rect=(0, bottom, 1, top - bottom))
    return fig
