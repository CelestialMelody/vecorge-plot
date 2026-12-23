# 折线图布局与导出

## 坐标和观测区间

- `save_line_plot()` 在同一组 `x` 上绘制各个系列。两个 `Axis` 分别给出轴名、尺度、范围和刻度。水平参考值由 `reference` 提供。使用对数轴时，参与绘制和定界的值须为有限正数[^line-source]。
- `Series.bounds` 传递各点对应的上下界。[区间转换](model.py.md)把端点转换为 Matplotlib 接收的误差棒长度。

~~~python
    low, high = line.bounds
    below = [value - bound for value, bound in zip(line.values, low, strict=True)]
    above = [bound - value for value, bound in zip(line.values, high, strict=True)]
~~~

- 点值为 20、上下界为 18 和 25 时，向下画 2、向上画 5。两端和点值应使用同一单位。显示范围由点值、端点、参考线和调用方给出的轴范围决定[^line-source]。

## 左右子图

- `save_two_panel_plot()` 接收左右两个 `PlotPanel`。每个子图提供自己的横轴、实际绘制位置、系列及标题。`connect=False` 绘制独立点和误差棒，适合尺寸档位等离散条件。
- 两侧共用纵轴尺度、范围、刻度和图例。指定 `reference_label` 时，同一参考线的说明显示在右图边缘。论文版宽 172 mm、高 70 mm[^line-source]。

## 版式和导出

- 单图折线省略 `details` 时画布宽 90 mm、高 63 mm。传入 `Details` 时画布宽 172 mm，高度随标题和说明的折行数变化。两种版式共用按 `Style` 设置的字体、颜色及线宽[^line-source]。
- `stem` 指定目标目录和基名。函数创建父目录并依次返回 PNG、SVG 和 PDF 路径。PNG 按 600 dpi 导出，SVG 保留文字元素，PDF 使用嵌入字体[^line-source]。[核对导出格式](../../integration.md#检查导出)

- 共用图例按实际高度留出空间，多个系列换行时仍保留子图标题的位置。

## 参考资料

[^line-source]: [单图和双图入口](../../../src/line.py)
