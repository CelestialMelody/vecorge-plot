"""等距分组点图与对齐数表。见 doc/mirror/src/grouped.py.md。"""

from dataclasses import dataclass, replace
from math import ceil

from matplotlib.backends.backend_agg import RendererAgg
from matplotlib.font_manager import FontProperties
from matplotlib.markers import MarkerStyle
from matplotlib.transforms import ScaledTranslation

from .export import _save_figure
from .layout import WIDE_MM, _configure_axis, _observations, _style_context, chart_figure
from .model import Style, error_lengths, validate_series


_GROUP_SPAN = .72


@dataclass(frozen=True)
class ValueTable:
    value_format: str = '.2f'
    emphasis: tuple[int, ...] = ()


def _blocks(categories, series, style, table, max_columns, reference_label):
    """按磅估算每列最小宽度，按连续区间均分，前几行可多一档。"""
    renderer = RendererAgg(1, 1, 72)

    def width(label, size, bold=False):
        font = FontProperties(size=size, weight='bold' if bold else 'normal')
        return renderer.get_text_width_height_descent(str(label), font, False)[0]

    if max_columns is not None and (type(max_columns) is not int or max_columns < 1):
        raise ValueError('max_columns must be a positive integer')
    left = 50
    gap = max(style.marker_size, 3) + 2
    cell = max(max(width(c, style.tick_font_size) for c in categories) + 10, gap * len(series) / _GROUP_SPAN)
    if table is not None:
        left = max(left, max(width(s.label, style.legend_font_size, True) for s in series) + 24)
        widest = max(width(format(v, table.value_format), style.tick_font_size, True)
                     for line in series for v in line.values)
        cell = max(cell, widest + 10)
    right = 12 + (width(reference_label, style.tick_font_size) if reference_label else 0)
    capacity = int((WIDE_MM * 72 / 25.4 - left - right) / cell)
    if capacity < 1:
        raise ValueError('a group cannot fit the page, shorten labels or reduce the number of series')
    n = len(categories)
    count = ceil(n / min(capacity, max_columns or n))
    return [slice(ceil(i * n / count), ceil((i + 1) * n / count)) for i in range(count)]


def _draw_table(grid, series, block, table, style):
    grid.set_ylim(len(series) - .5, -.5)
    grid.set_yticks(range(len(series)), [s.label for s in series])
    grid.tick_params(length=0, labelsize=style.legend_font_size, pad=11)
    grid.set_xticks([])
    grid.spines[:].set_visible(False)
    offset = ScaledTranslation(-5 / 72, 0, grid.figure.dpi_scale_trans)
    for i, line in enumerate(series):
        weight = 'bold' if i in table.emphasis else 'normal'
        grid.get_yticklabels()[i].set_weight(weight)
        grid.plot(-.5, i, marker=line.marker, color=line.color, markersize=style.marker_size,
                  clip_on=False, transform=grid.transData + offset)
        for j, value in enumerate(line.values[block]):
            grid.text(j, i, format(value, table.value_format), ha='center', va='center',
                      fontsize=style.tick_font_size, weight=weight, color=style.title_color)


def save_grouped_point_plot(stem, categories, series, *, x_label, y_axis, reference=None,
                            reference_label=None, table=None, max_columns=None, details=None, style=Style()):
    """每档内按系列顺序错开点和区间。各行共用纵轴，数表直接取自点值。"""
    validate_series(categories, series)
    for line in series:
        if not MarkerStyle(line.marker).get_path().vertices.size:
            raise ValueError(f'{line.label}: grouped points require a visible marker')
    if table and any(type(i) is not int or not 0 <= i < len(series) for i in table.emphasis):
        raise ValueError('emphasis must contain valid zero-based series indices')
    if reference_label and reference is None:
        raise ValueError('reference_label requires a reference')
    values = _observations(series, reference)
    if y_axis.limits and len(y_axis.limits) == 2:
        if min(values) < y_axis.limits[0] or max(values) > y_axis.limits[1]:
            raise ValueError('y limits exclude observations or reference')
    with _style_context(style):
        blocks = _blocks(categories, series, style, table, max_columns, reference_label)
        table_height = len(series) * max(style.legend_font_size, style.tick_font_size) * .028
        heights = [2.1, table_height] if table else [2.1]
        fig = chart_figure(details, style, len(blocks) * (sum(heights) + .65))
        layout = fig.add_gridspec(len(heights) * len(blocks), 1, height_ratios=heights * len(blocks))
        first = None
        for k, block in enumerate(blocks):
            labels = categories[block]
            row = k * len(heights)
            ax = fig.add_subplot(layout[row], sharey=first)
            if first is None:
                first = ax
                _configure_axis(y_axis, values, set_scale=ax.set_yscale, set_limits=ax.set_ylim, axis=ax.yaxis)
            ax.set_ylabel(y_axis.label)
            ax.set_xticks(range(len(labels)), labels)
            ax.set_axisbelow(True)
            ax.grid(axis='y', linewidth=.5, color=style.grid_color)
            if reference is not None:
                ax.axhline(reference, color=style.reference_color, linewidth=.8, linestyle='--')
                if reference_label:
                    ax.annotate(reference_label, (1, reference), xycoords=('axes fraction', 'data'),
                                xytext=(4, 0), textcoords='offset points', va='center',
                                fontsize=style.tick_font_size, color=style.text_color)
            for i, line in enumerate(series):
                shift = ((i + .5) / len(series) - .5) * _GROUP_SPAN
                xs = [j + shift for j in range(len(labels))]
                bounds = None if line.bounds is None else tuple(edge[block] for edge in line.bounds)
                part = replace(line, values=line.values[block], bounds=bounds)
                ax.errorbar(xs, part.values, yerr=error_lengths(part) if bounds else None,
                            marker=line.marker, color=line.color, label=line.label, linestyle='none',
                            ms=style.marker_size, elinewidth=style.line_width * .8, capsize=1.5,
                            markeredgewidth=.75)
            panels = [ax]
            if table is not None:
                grid = fig.add_subplot(layout[row + 1])
                _draw_table(grid, series, block, table, style)
                panels.append(grid)
            else:
                ax.legend(loc='lower center', bbox_to_anchor=(.5, 1), frameon=False, ncols=min(len(series), 3))
            for panel in panels:
                panel.set_xlim(-.5, len(labels) - .5)
                for j in range(0, len(labels), 2):
                    panel.axvspan(j - .5, j + .5, color=style.grid_color, alpha=.32, lw=0, zorder=0)
            if k == len(blocks) - 1:
                panels[-1].set_xlabel(x_label)
        return _save_figure(fig, stem)
