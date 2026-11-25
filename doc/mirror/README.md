# 逐文件说明

- `src/` 安装后对应 Python 包 `vecorge_plot`。先[安装并检查导入](pyproject.toml.md#安装与检查)，再查[公开入口](src/__init__.py.md)。
- 接入项目时使用[绘图技能](../../.agents/skills/vecorge-plot/SKILL.md)。从库源码根可[运行示例和验收导出](../integration.md)。

| 文件 | 可复核的内容 |
| --- | --- |
| [`pyproject.toml`](pyproject.toml.md) | 发行名、依赖和源码映射 |
| [`src/__init__.py`](src/__init__.py.md) | 对外导入的名称 |
| [`src/line.py`](src/line.py.md) | 坐标、误差棒、版式和格式 |
| [`example/demo.py`](example/demo.py.md) | 同一组数据怎样生成两种版式 |
| [`.gitignore`](.gitignore.md) | 本机环境、构建结果和默认演示产物 |
