# 绘图接入演示与验收

- 将整个 `vecorge-plot/` 技能目录复制到调用项目的 `.agents/skills/`，从项目的 `AGENTS.md` 引用[技能入口](../.agents/skills/vecorge-plot/SKILL.md)。

## 安装并检查导入

- 下列命令从包含 `pyproject.toml` 的 vecorge-plot 库源码根目录 执行。用 `uv` 创建 Python 3.11 或更新版本的项目环境，并把绘图库及其依赖安装到该环境。已有 `.venv/` 时从第二行开始。

```bash
uv venv .venv
uv pip install --python .venv/bin/python .
```

- 用该环境的解释器确认导入成功，预期输出 `vecorge_plot ready`。

```bash
.venv/bin/python -c 'from vecorge_plot import Axis, Details, PlotPanel, Series, Style, ColorScale, ValueTable, save_line_plot, save_two_panel_plot, save_heatmap, save_grouped_point_plot; print("vecorge_plot ready")'
```

- 开发时可另建环境，从源码根执行下列命令。可编辑安装直接读取工作树。普通安装使用安装时的副本，修改源码后须重新安装。发布前在两个解释器中分别执行导入检查、示例和测试。

```bash
uv venv .venv-edit
uv pip install --python .venv-edit/bin/python -e .
```

## 运行合成示例

- 从库源码根继续用项目环境运行示例。用 `--output` 指定导出位置。

```bash
.venv/bin/python example/demo.py --output ./plot-demo
```

- 脚本绘制同一组人工指定的数据。终端列出六个输出路径，分别为 `plot-demo/paper/response.{png,svg,pdf}` 和 `plot-demo/detail/response.{png,svg,pdf}`。两个版式的纵轴都用毫秒，水平虚线标出 2 ms。详版增加标题、合成数据说明和误差棒定义。
- 在横轴 4 处，`Candidate` 的点值为 2.1 ms，上下界为 1.9 和 2.5 ms。绘图器接收两个端点，绘制向下 0.2 ms、向上 0.4 ms 的误差棒。脚本中的 `Series`、`Axis` 与两次保存调用可作为项目接入的示例。

### 比较图

- 从库根运行[比较图示例](mirror/example/comparison.py.md)。两版分别新增 `panels`、`ratio`、`groups` 三组 PNG、SVG 和 PDF，共 18 个文件。

```bash
.venv/bin/python example/comparison.py --output ./plot-demo
```

- 比较图宽 172 mm。双图重复的 8 项均为 1.4。热图的 0.5 和 2 在等速色两侧等距，第二行的中间一格为缺测。分组图将五档排成三档和两档，方法 A 的第二档为 1.40，区间为 1.2 至 1.8。
- 从库根运行[回归测试](mirror/test/test_plot.py.md)。测试使用临时输出目录，终端应显示 `OK`。

```bash
.venv/bin/python -m unittest discover -v -s test
```

### 对照可编辑安装

- 在库根用开发环境重复检查。输出放入独立的 `plot-demo/edit/`，方便和普通安装逐项对照。确认 `__file__` 指向本机源码目录，两组示例成功导出且测试显示 `OK`。

```bash
.venv-edit/bin/python -c 'import vecorge_plot as p; print(p.__file__, p.__all__)'
.venv-edit/bin/python example/demo.py --output ./plot-demo/edit
.venv-edit/bin/python example/comparison.py --output ./plot-demo/edit
.venv-edit/bin/python -m unittest discover -v -s test
```

## 检查导出

| 项目   | 核对方法                                                                                                 |
| ------ | -------------------------------------------------------------------------------------------------------- |
| 论文版 | 单图折线宽 90 mm、高 63 mm，双图宽 172 mm、高 70 mm。检查轴名、单位、图例、标记、误差棒和参考线。                                 |
| 详版   | 默认宽 172 mm，高度随说明调整。核对与论文版共用的数值、轴和图例，以及详版增加的标题、条件和说明。        |
| PNG    | 核对 600 dpi 与像素尺寸。单图折线论文版约为 2,126 × 1,488 像素。                                                |
| SVG    | 查看文字仍可选择，确认使用环境可显示所需字体。                                                           |
| PDF    | 查看物理页面尺寸、字体嵌入和文字清晰度。有 Poppler 时，可用 `pdfinfo` 和 `pdffonts` 核对尺寸与字体。 |

接入项目后，从[项目入口](../.agents/skills/vecorge-plot/SKILL.md#从项目入口验收)用本项目的数据和配置复核。按项目的图注写明点值、区间和参考线的含义。
