# 分类热力图

[原文件](../../../src/heatmap.py)

`save_heatmap` 的 `row_labels` 从上到下，`column_labels` 从左到右。矩阵中只有 `None` 是缺测。颜色取原始值，`value_format` 默认保留三位小数。

```python
        if log:
            factor = max(hi / pivot, pivot / lo)
```

设 `ColorScale("A / B (×)", "log10", "RdBu", center=1)`，观测 0.5 和 1.5 时自动范围为 0.5 至 2。手工 `limits` 要覆盖观测和参考值，指定中心时两侧须在线性或对数尺度上对称。`reference` 单独标出参考线，`ticks` 接受位置和标签对。见[选择色标](../../../.agents/skills/vecorge-plot/references/heatmap.md)。

自动色标从三位有效数字开始增加精度，直到刻度可区分。参考线与中心过近时保留中心刻度和参考线。
