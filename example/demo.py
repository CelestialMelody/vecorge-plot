"""用合成响应时间绘制论文版和详版，分别导出 PNG、SVG 和 PDF。

运行 .venv/bin/python example/demo.py --output ./plot-demo。
文件说明见 doc/mirror/example/demo.py.md。
"""

from argparse import ArgumentParser
from pathlib import Path

from vecorge_plot import Axis, Details, Series, save_line_plot


def main():
    parser = ArgumentParser(description="Export publication and detailed plots from synthetic data.")
    parser.add_argument("--output", type=Path, required=True, help="directory for the six figures")
    args = parser.parse_args()

    sizes = (1, 2, 4, 8)
    series = (
        Series("Baseline", (1.4, 2.0, 3.0, 4.6), "#46576d", "o",
               ((1.3, 1.8, 2.8, 4.3), (1.6, 2.3, 3.3, 5.0))),
        Series("Candidate", (1.2, 1.6, 2.1, 3.3), "#0072b2", "s",
               ((1.1, 1.5, 1.9, 3.0), (1.4, 1.9, 2.5, 3.6))),
    )
    x_axis = Axis("Input size (items)", scale="log2", ticks=[(size, str(size)) for size in sizes])
    y_axis = Axis("Response time (ms)")
    details = Details(
        "Response time by input size",
        ("Synthetic data for the plotting example.",),
        ("Whiskers show the supplied lower and upper bounds. The dashed line marks 2 ms.",),
    )
    for version, annotation in (("paper", None), ("detail", details)):
        paths = save_line_plot(args.output / version / "response", sizes, series,
                               x_axis=x_axis, y_axis=y_axis, reference=2, details=annotation)
        for path in paths:
            print(path)


if __name__ == "__main__":
    main()
