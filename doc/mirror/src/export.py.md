# 三种文件格式

[原文件](../../../src/export.py)

保存函数在目标目录创建同名文件。传入无扩展名的 `paper/ratio`，依次得到 `ratio.png`、`ratio.svg`、`ratio.pdf`。同名文件会被覆盖。

```python
    figure.savefig(png, dpi=600)
    figure.savefig(svg)
    figure.savefig(pdf)
```
