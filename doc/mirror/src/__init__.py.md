# 绘图库公开入口

- [包入口](../../../src/__init__.py)统一导出四个保存函数和数据对象。使用者从 `vecorge_plot` 导入，安装后执行[导入检查](../../integration.md#安装并检查导入)。
- 折线和双图保留原调用方式。分类图增加下列入口。

```python
from vecorge_plot import ColorScale, ValueTable, save_grouped_point_plot, save_heatmap
```
