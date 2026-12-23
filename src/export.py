"""导出一版图的三种格式。见 doc/mirror/src/export.py.md。"""

from pathlib import Path


def _save_figure(figure, stem):
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    png, svg, pdf = (stem.with_suffix(ext) for ext in ('.png', '.svg', '.pdf'))
    figure.savefig(png, dpi=600)
    figure.savefig(svg)
    figure.savefig(pdf)
    return png, svg, pdf
