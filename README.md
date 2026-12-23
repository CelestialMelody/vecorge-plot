# vecorge-plot

- 用 Python 和 Matplotlib 绘制科研折线图、共用纵轴的双子图、带数表的分组点图和分类热力图。调用方提供点值、上下界和说明，库处理坐标、图例、误差棒及 PNG、SVG、PDF 导出。

## 安装和演示

- 从库源码根[安装并检查导入](doc/integration.md#安装并检查导入)，再用同一 Python 环境[运行合成示例](doc/integration.md#运行合成示例)。

- `plot-demo/paper/` 和 `plot-demo/detail/` 分别生成同一组数据的论文版和详版，每版有 PNG、SVG 和 PDF。单图折线论文版宽 90 mm，其他论文版及所有详版宽 172 mm。详版附运行说明[^demo-output]。

## 调用接口

| 接口 | 用途 |
| --- | --- |
| `Axis` | 轴名、尺度、可选范围和刻度 |
| `Series` | 系列名称、点值、颜色、标记和可选的误差棒上下界 |
| `PlotPanel` | 子图的横轴、系列、标题及是否连线 |
| `Details` | 详版的标题、条件和说明 |
| `Style` | 字体、字号、颜色和线宽 |
| `save_line_plot()` | 生成一个版式，按 PNG、SVG、PDF 的顺序返回路径 |
| `save_two_panel_plot()` | 导出左右子图，共用纵轴、图例和可选水平参考线 |
| `ColorScale` | 颜色尺度、调色板、中心、参考值、范围和刻度 |
| `save_heatmap()` | 按行列顺序标注实测值与缺测项 |
| `ValueTable` | 数表格式与加粗的行号 |
| `save_grouped_point_plot()` | 分组错位点、可选误差棒、数表与自动分行 |

## 文档和验收

- 复制[绘图技能目录](.agents/skills/vecorge-plot/)到调用项目，按[项目入口验收](.agents/skills/vecorge-plot/SKILL.md#从项目入口验收)重绘实际数据。
- 安装元数据、公开入口、布局、误差棒和示例的说明见[逐文件索引](doc/mirror/README.md)。

## 参考资料

[^demo-output]: [合成示例的输入和六个导出文件](doc/mirror/example/demo.py.md)
