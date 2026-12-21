# CMU 10-414/714 · 深度学习系统中文作业

面向中文自学者的非官方练习册。题目根据 [CMU Deep Learning Systems 课程作业](https://dlsyscourse.org/assignments/) 重新编写，保留函数接口和测试要求。仓库提供题面与练习框架，不收录完整答案。

## HW0 · 从像素到手写数字分类

[在 Colab 中打开](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-zh.ipynb) · [在线阅读](hw0/hw0-zh.ipynb) · [下载中文版](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw0/hw0-zh.ipynb) · [英文原版](https://github.com/dlsyscourse/hw0/blob/64862053e2d82ca465307a76b25ef0bd30dd08fb/hw0.ipynb)

1. 打开笔记本，先在「文件」菜单中保存一份副本。使用 CPU 即可。
2. 运行开头的环境准备单元。首次运行会联网获取依赖、MNIST 数据、辅助代码和课程测试。
3. 从第 1 题的加法示例开始。每题编辑以 `%%answer` 开头的单元，运行后再执行下方的测试。运行时断开后，可以从头运行已保存的笔记本恢复进度。

| 题号 | 任务 | 自查重点 |
| --- | --- | --- |
| 1 | 加法与单元测试 | 标量和数组的行为 |
| 2 | 读取 MNIST | 文件头、字节序、形状和类型 |
| 3 | 交叉熵损失 | 每个样本的得分与批次平均 |
| 4 | Softmax 回归 | 按批次原地更新参数 |
| 5 | 两层神经网络 | 反向传播中的梯度和更新顺序 |
| 6 | C++ 扩展 | 行主序、编译和计时 |

## 版本和使用范围

中文练习册使用 [课程 HW0 仓库的 6486205 版本](https://github.com/dlsyscourse/hw0/tree/64862053e2d82ca465307a76b25ef0bd30dd08fb)。数据、测试、训练工具和绑定代码在运行时从原仓库获取。题目、原课程资料和数据的权利归各自权利人所有。

练习不需要课程账号，不会向评分服务发送结果。在读学生请遵循本学期的课程规则，按官方说明独立完成并提交。请勿把评分密钥或个人解答上传到公开仓库。
