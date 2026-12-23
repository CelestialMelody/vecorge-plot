# 系列与观测区间

[原文件](../../../src/model.py)

`validate_series` 检查同一面板内的图例名、长度、有限值和端点顺序。折线、双图和分组点图均使用相同端点定义。

```python
    below = [value - bound for value, bound in zip(line.values, low, strict=True)]
    above = [bound - value for value, bound in zip(line.values, high, strict=True)]
```

点值 2.1 和端点 1.9、2.5 得到向下 0.2 和向上 0.4。
