# 折线图布局与导出

## 坐标和观测区间

- `save_line_plot()` 在同一组 `x` 上绘制各个系列。两个 `Axis` 分别给出轴名、尺度、范围和刻度。水平参考值由 `reference` 提供。使用对数轴时，参与绘制和定界的值须为有限正数[^line-source]。
- `Series.bounds` 传递各点对应的上下界。以下语句把端点转换为 Matplotlib 接收的误差棒长度[^line-source]。

~~~python
                low, high = line.bounds
                below = [value - bound for value, bound in zip(line.values, low, strict=True)]
                above = [bound - value for value, bound in zip(line.values, high, strict=True)]
~~~

- 点值为 20、上下界为 18 和 25 时，向下画 2、向上画 5。两端和点值应使用同一单位。显示范围由点值、端点、参考线和调用方给出的轴范围决定[^line-source]。

## 版式和导出

- 省略 `details` 时画布宽 90 mm、高 63 mm。传入 `Details` 时画布宽 172 mm，高度随标题和说明的折行数变化。两种版式共用按 `Style` 设置的字体、颜色及线宽[^line-source]。
- `stem` 指定目标目录和基名。函数创建父目录并依次返回 PNG、SVG 和 PDF 路径。PNG 按 600 dpi 导出，SVG 保留文字元素，PDF 使用嵌入字体[^line-source]。[核对导出格式](../../integration.md#检查导出)

## 参考资料

[^line-source]: [坐标校验、误差棒、版式和保存实现](../../../src/line.py)
