# 绘图库打包与安装

## 发行名与源码

- setuptools 从 `src/` 组装 Python 包。发行名为 `vecorge-plot`，导入名为 `vecorge_plot`，声明的依赖为 Python 3.11 和 Matplotlib 3.6 或更新版本[^packaging]。
- 以下配置把两个源码文件放在已安装包的 `vecorge_plot/` 下。安装后可从[公开入口](src/__init__.py.md)核对导入名称。

~~~toml
[tool.setuptools.package-dir]
vecorge_plot = "src"
~~~

## 安装与检查

- 从库源码根执行[安装命令](../integration.md#安装并检查导入)。使用同一解释器检查默认坐标轴比例，预期打印 `linear`。

~~~bash
.venv/bin/python -c 'from vecorge_plot import Axis; print(Axis("Input size").scale)'
~~~

## 参考资料

[^packaging]: [发行元数据、构建后端和包目录](../../pyproject.toml)
