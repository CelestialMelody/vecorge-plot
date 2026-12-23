"""按指定分类顺序绘制热图。见 doc/mirror/src/heatmap.py.md。"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isclose, isfinite

from matplotlib import colormaps
from matplotlib.colors import LogNorm, Normalize
from matplotlib.ticker import MaxNLocator

from .export import _save_figure
from .layout import _style_context, chart_figure
from .model import Style


@dataclass(frozen=True)
class ColorScale:
    label: str
    scale: str = 'linear'
    cmap: str = 'viridis'
    center: float | None = None
    reference: float | None = None
    limits: tuple[float, float] | None = None
    ticks: Sequence[tuple[float, str]] | None = None


def _normalization(spec, observations):
    if spec.scale not in ('linear', 'log10'):
        raise ValueError('expected linear or log10 color scale')
    log = spec.scale == 'log10'
    center = spec.center
    values = [*observations, *(v for v in (center, spec.reference) if v is not None)]
    ticks = [x for x, _ in (spec.ticks or ())]
    for v in (*values, *(spec.limits or ()), *ticks):
        if not isfinite(v) or (log and v <= 0):
            raise ValueError('expected finite values, strictly positive for logarithmic colors')
    lo, hi = min(values), max(values)
    if spec.limits is not None:
        a, b = spec.limits
        if a >= b or a > lo or b < hi:
            raise ValueError('color limits must increase and include all values and references')
        lo, hi = a, b
    elif center is not None or lo == hi:
        pivot = lo if center is None else center
        if log:
            factor = max(hi / pivot, pivot / lo)
            if factor == 1:
                factor = 1.25
            lo, hi = pivot / factor, pivot * factor
        else:
            delta = max(hi - pivot, pivot - lo) or abs(pivot) * .05 or 1
            lo, hi = pivot - delta, pivot + delta
    if not (isfinite(lo) and isfinite(hi) and lo < hi) or (log and lo <= 0):
        raise ValueError('cannot represent color limits')
    norm = (LogNorm if log else Normalize)(lo, hi)
    if center is not None and not isclose(float(norm(center)), .5):
        raise ValueError('color limits must be symmetric around center in the selected scale')
    if any(t < lo or t > hi for t in ticks):
        raise ValueError('color ticks must be within limits')
    return norm


def _colorbar(fig, ax, mesh, spec, style):
    bar = fig.colorbar(mesh, ax=ax, label=spec.label, pad=.035)
    norm = mesh.norm
    if spec.ticks:
        ticks, labels = zip(*spec.ticks)
    else:
        if spec.scale == 'log10':
            ticks = [float(norm.inverse(i / 4)) for i in range(5)]
        else:
            ticks = MaxNLocator(5).tick_values(norm.vmin, norm.vmax)
            ticks = [x for x in ticks if norm.vmin <= x <= norm.vmax]
        # 普通刻度给中心和参考让位。两个标记极近时保留中心文字及参考线。
        marks = []
        for mark in (spec.center, spec.reference):
            if mark is not None and all(abs(norm(t) - norm(mark)) > .06 for t in marks):
                ticks = [t for t in ticks if abs(norm(t) - norm(mark)) > .12]
                marks.append(mark)
        ticks = sorted(ticks + marks)
        for precision in range(3, 18):
            labels = [f'{t:.{precision}g}' for t in ticks]
            if len(set(labels)) == len(labels):
                break
    bar.set_ticks(ticks, labels=labels)
    bar.minorticks_off()
    if bar.solids is not None:
        bar.solids.set_rasterized(False)
        # 重叠相邻色带的边缘，避免矢量阅读器在拼接处留下细线。
        bar.solids.set_edgecolor('face')
        bar.solids.set_linewidth(.35)
    if spec.reference is not None:
        bar.ax.axhline(spec.reference, color=style.text_color, linewidth=1.2)


def save_heatmap(stem, values, *, row_labels, column_labels, color_scale, value_format='.3f',
                 missing_label='—', details=None, style=Style()):
    """行从上到下，列从左到右。仅 None 表示缺测，颜色取未舍入值。"""
    rows, cols = len(row_labels), len(column_labels)
    if not rows or not cols or len(values) != rows or any(len(row) != cols for row in values):
        raise ValueError('expected a nonempty rectangle matching row and column labels')
    observed = [v for row in values for v in row if v is not None]
    if not observed:
        raise ValueError('expected at least one observed cell')
    norm = _normalization(color_scale, observed)
    cmap = colormaps[color_scale.cmap].with_extremes(bad='#e7ebee')
    with _style_context(style):
        fig = chart_figure(details, style, max(2.7, .9 + rows * style.font_size * .042))
        ax = fig.subplots()
        data = [[float('nan') if v is None else v for v in row] for row in values]
        mesh = ax.pcolormesh(data, cmap=cmap, norm=norm, shading='flat', edgecolors='face', linewidth=.25)
        ax.invert_yaxis()
        ax.set_xticks([j + .5 for j in range(cols)], column_labels)
        ax.set_yticks([i + .5 for i in range(rows)], row_labels)
        ax.tick_params(length=0, pad=5)
        ax.spines[:].set_visible(False)
        for i, row in enumerate(values):
            for j, v in enumerate(row):
                r, g, b, _ = cmap(float('nan') if v is None else norm(v))
                # 在线性光下比较与黑字、白字的对比度。
                light = sum(weight * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
                            for weight, c in zip((.2126, .7152, .0722), (r, g, b)))
                ax.text(j + .5, i + .5, missing_label if v is None else format(v, value_format),
                        ha='center', va='center', color='black' if (light + .05) ** 2 > .05 * 1.05 else 'white')
        _colorbar(fig, ax, mesh, color_scale, style)
        return _save_figure(fig, stem)
