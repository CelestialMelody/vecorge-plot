# 绘图库公开入口

- `vecorge_plot` 从折线模块导出坐标、观测系列、样式、详版说明和保存函数。调用代码可以在同一导入语句中取得这些对象[^source]。

~~~python
from .line import Axis, Details, PlotPanel, Series, Style, save_line_plot, save_two_panel_plot

__all__ = ['Axis', 'Details', 'PlotPanel', 'Series', 'Style', 'save_line_plot', 'save_two_panel_plot']
~~~

- [安装后检查导入](../pyproject.toml.md#安装与检查)，再看示例如何把同一组点值交给两种版式[^demo]。

## 参考资料

[^source]: [公开导入名称](../../../src/__init__.py)
[^demo]: [示例的坐标、上下界与版式调用](../example/demo.py.md)
