# CMU 10-414/714 · 深度学习系统中文作业

[CMU Deep Learning Systems](https://dlsyscourse.org/assignments/) 的非官方中文翻译。

## HW0 · 作业 0

| 版本 | 适用场景 | 作业入口 |
| --- | --- | --- |
| MoGrade 自测版 | 自学，按题测试、提交和查看成绩，无需 CMU 账号 | [在 Colab 做题](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-mograde.ipynb) · [在线阅读](hw0/hw0-mograde.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw0/hw0-mograde.ipynb) |
| 中文直译版 | 对照原课，保留原版单元、代码、运行输出和 mugrade 提交命令 | [在 Colab 打开](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-zh.ipynb) · [在线阅读](hw0/hw0-zh.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw0/hw0-zh.ipynb) |
| 英文原版 | 课程官方发布的笔记本 | [dlsyscourse/hw0 · 6486205](https://github.com/dlsyscourse/hw0/blob/64862053e2d82ca465307a76b25ef0bd30dd08fb/hw0.ipynb) |

### 用 MoGrade 自测

1. 在 Colab 将自测版保存到自己的云端硬盘，运行开头的准备单元。已有 `10714/hw0` 作业目录时会沿用它。
2. 按原课说明在 `src/simple_ml.py` 和 `src/simple_ml_ext.cpp` 中写代码，回到笔记本运行题目下的 `pytest` 单元。
3. 在第 1 题从 [MoGrade 获取密钥](https://mograde-hw0.mograde-hw0.workers.dev/#key)，运行 `mograde.login()`，在隐藏输入框中输入一次。不要把密钥写进代码或分享给他人。
4. 逐题运行提交单元，直接查看各检查点的结果。最后一个单元可查询六题成绩，也可以打开[成绩页](https://mograde-hw0.mograde-hw0.workers.dev/)查看历史。

密钥有效期为 24 小时。重连运行时后重新运行准备和连接单元。访客成绩关联浏览器 Cookie，有效期 30 天。MoGrade 只接收计算结果，不向 CMU 提交作业。

### 维护两个版本

在仓库根目录运行 `python3 scripts/build_hw0.py` 可从直译版生成自测版。自测版沿用题面、公式、本地测试和训练代码，单独调整环境准备及提交说明，并添加连接和查分单元。[MoGrade 客户端与测评服务源码](https://github.com/moxiao11/testTools) 在独立仓库维护。
