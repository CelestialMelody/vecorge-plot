# 合成折线图示例

## 一组数据和两种版式

- `example/demo.py` 为四个输入规模提供两组人工指定的响应时间及上下界。横轴按 2 的幂显示，纵轴单位为毫秒。水平参考线位于 2 ms[^demo-source]。
- 横轴为 4 时，候选点为 2.1 ms，上下界为 1.9 和 2.5 ms。由点值到两端的距离分别是 0.2 和 0.4 ms[^demo-source]。
- 同一组坐标、系列和参考值交给两次 `save_line_plot()`。详版额外传入 `Details`，补充标题、合成数据说明和误差棒定义[^demo-source]。

## 导出位置

- 从源码根[运行示例](../../integration.md#运行合成示例)。`--output` 指定目录，终端打印六条路径。每种版式均生成 `response.png`、`response.svg` 和 `response.pdf`[^demo-source]。

## 参考资料

[^demo-source]: [示例源码与实际参数](../../../example/demo.py)
