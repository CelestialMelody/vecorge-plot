# 分组点图和数表

[原文件](../../../src/grouped.py)

`save_grouped_point_plot` 接受等距分类、系列、`x_label` 和 `y_axis`。每组的点按系列顺序错开。指定的纵轴范围须覆盖点、端点和参考值。

```python
                shift = ((i + .5) / len(series) - .5) * _GROUP_SPAN
```

组内可用宽度 `_GROUP_SPAN` 为 0.72 个档距。分组点图需要可见的点形，传入 `marker="None"` 会报错。两系列分别位于中心左右 0.18 个档距。`table=None` 显示图例，传入 `ValueTable(".2f", emphasis=(0,))` 后用点值生成两位小数的表，第一行加粗。`max_columns` 是可选上限，实际容量还考虑字体和内容。见[分行检查](../../../.agents/skills/vecorge-plot/references/grouped-point.md)。
