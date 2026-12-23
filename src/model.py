"""共用绘图对象和观测区间校验。见 doc/mirror/src/model.py.md。"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from matplotlib.colors import is_color_like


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


def validate_series(x, series):
    if not len(x) or not len(series):
        raise ValueError('expected at least one point and one series')
    if len({line.label for line in series}) != len(series):
        raise ValueError('series labels must be distinct within a panel')
    for line in series:
        if len(line.values) != len(x) or not all(map(isfinite, line.values)):
            raise ValueError(f'{line.label}: expected one finite value per position')
        if line.bounds is None:
            continue
        low, high = line.bounds
        for lo, value, hi in zip(low, line.values, high, strict=True):
            if not (isfinite(lo) and isfinite(hi) and lo <= value <= hi):
                raise ValueError(f'{line.label}: expected finite low <= value <= high')


def error_lengths(line):
    low, high = line.bounds
    below = [value - bound for value, bound in zip(line.values, low, strict=True)]
    above = [bound - value for value, bound in zip(line.values, high, strict=True)]
    return below, above
