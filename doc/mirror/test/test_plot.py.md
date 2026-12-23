# 绘图回归

[原文件](../../../test/test_plot.py)

从库根[执行自动测试](../../integration.md#比较图)。`test_center_and_range` 以一侧观测、跨等速点和常量矩阵验证反向倍率。

```python
            self.assertAlmostEqual(norm(.5) + norm(2), 1)
```

`test_shared_scale_and_table` 检查分行共用范围、表格文字、误差棒和列中心。`test_exports` 在临时目录检查四种图的两版文件。

- `test_exports` 在外部启用自动裁边的环境里检查各版实际宽度。`test_multiline_shared_legend` 检查多行图例与子图标题的边界。
- `test_grouped_requires_visible_markers` 防止分组点消失。`test_near_equal_color_ticks` 和 `test_color_center_survives_reference` 检查接近等速的刻度精度及参考线附近的中心文字。
