# CMU 10-414/714 · 深度学习系统中文作业

[CMU Deep Learning Systems](https://dlsyscourse.org/assignments/) 的非官方中文翻译。

## 本地写代码，Colab 运行

从博客下载 [HW0](https://moxiao11.github.io/courses/dlsys-hw0/) · [HW1](https://moxiao11.github.io/courses/dlsys-hw1/) · [HW2](https://moxiao11.github.io/courses/dlsys-hw2/) · [HW3](https://moxiao11.github.io/courses/dlsys-hw3/) · [HW4](https://moxiao11.github.io/courses/dlsys-hw4/) 的本地作业包。解压到桌面，用本机编辑器完成作业。[同步指南和配套 Colab](local/README.md) 默认从 MoGrade 个人空间自动拉取代码。可选 Google Drive 备份或手动上传。原来的云端编辑版与直译版仍可使用。

维护时先生成自测版，再运行 `python3 scripts/build_local.py` 更新本地同步版。加上 `--output /path/to/downloads` 可生成五份完整作业包及 HW0–HW2 不带 MNIST 的轻量包，起始文件仅取自固定版本的官方 Git 仓库。若已有五份上游仓库，使用 `--repos /path/to/repos` 指定它们的父目录。

运行 `python3 scripts/check_local.py` 核对测试和提交单元。加上 `--repos /path/to/repos --downloads /path/to/downloads` 可离线核对起始包和个人源码清单。

## MoGrade 加测（可选）

HW0–HW4 每份作业另有 3 组自编小样本测试，每组 3 个检查点。使用同一个账号和密钥，原题与加测分别记录最佳成绩和历史。新版自测笔记本末尾可以按组运行，或在成绩页选择「加测」查看每一项。无需 GPU，HW3 和 HW4 需先编译 CPU 后端。

[HW0 加测](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw0&track=extra) · [HW1 加测](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw1&track=extra) · [HW2 加测](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw2&track=extra) · [HW3 加测](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw3&track=extra) · [HW4 加测](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw4&track=extra)

已保存旧版副本时，请从本页重新打开最新版自测笔记本，保存副本并运行准备和连接单元。云端硬盘中已有的源文件会继续使用。

## HW1–HW4

| 作业 | MoGrade 自测版 | 中文直译版 | 自测进度 | 课程原版 |
| --- | --- | --- | --- | --- |
| HW1 · 自动微分 | [做题](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw1/hw1-mograde.ipynb) · [阅读](hw1/hw1-mograde.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw1/hw1-mograde.ipynb) | [打开](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw1/hw1-zh.ipynb) · [阅读](hw1/hw1-zh.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw1/hw1-zh.ipynb) | [6 项](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw1) | [aef53fc](https://github.com/dlsyscourse/hw1/blob/aef53fc0a64652fb280a392d9194ee70d14d093a/hw1.ipynb) |
| HW2 · 神经网络库 | [做题](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw2/hw2-mograde.ipynb) · [阅读](hw2/hw2-mograde.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw2/hw2-mograde.ipynb) | [打开](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw2/hw2-zh.ipynb) · [阅读](hw2/hw2-zh.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw2/hw2-zh.ipynb) | [19 项](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw2) | [efd456b](https://github.com/dlsyscourse/hw2/blob/efd456b97e22fd3ce49d338bad1249a104147816/hw2.ipynb) |
| HW3 · NDArray 与 CUDA | [做题](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw3/hw3-mograde.ipynb) · [阅读](hw3/hw3-mograde.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw3/hw3-mograde.ipynb) | [打开](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw3/hw3-zh.ipynb) · [阅读](hw3/hw3-zh.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw3/hw3-zh.ipynb) | [9 项](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw3) | [b8e8825](https://github.com/dlsyscourse/hw3/blob/b8e8825b983e7f0ef494d978a1e272406b482b72/hw3.ipynb) |
| HW4 · 卷积与序列模型 | [做题](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw4/hw4-mograde.ipynb) · [阅读](hw4/hw4-mograde.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw4/hw4-mograde.ipynb) | [打开](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw4/hw4-zh.ipynb) · [阅读](hw4/hw4-zh.ipynb) · [下载](https://github.com/moxiao11/CMU10-414-714/raw/refs/heads/main/hw4/hw4-zh.ipynb) | [10 项](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw4) | [f12d0b7](https://github.com/dlsyscourse/hw4/blob/f12d0b734e3663c8ceb63c4ade615bfd9e9f87af/hw4.ipynb) |

在 Colab 打开自测版，保存副本，运行环境准备和连接单元。已有的 `10714/hwN` 目录会继续使用。各作业共用同一个 MoGrade 密钥，24 小时内无需重置。将密钥粘贴到隐藏输入框即可，切勿写入代码。密钥保留在当前运行时的环境变量里，请只运行可信代码。

每个原题提交单元会在 Colab 重新运行该项的课程公开测试。一个测试函数对应一个检查点，必测用例全部通过才计入。评分接口仅同步测试计数。另行绑定电脑后，源码会上传到 MoGrade 个人空间。页面记录各项单次最佳成绩。自测结果与课程私有评分独立，不向 CMU 提交。

- HW2 请先迁移 HW1 的实现。两种图像变换在同一单元中分别提交。
- HW3 前五项使用 CPU，后四项切换到 GPU。重新准备环境、连接和编译后再测。全部跳过的 CUDA 项不会记为通过。
- HW4 请先按提示补全前几次作业的代码，再编译后端。未启用 GPU 时，课程标为可选的 GPU 用例会跳过。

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

密钥有效期为 24 小时。重连运行时后重新运行准备和连接单元。访客成绩关联浏览器 Cookie，有效期 30 天。MoGrade 评分接口只接收计算结果，不向 CMU 提交作业。

### 维护两个版本

在仓库根目录运行 `python3 scripts/build_hw0.py` 可从直译版生成 HW0 自测版，运行 `python3 scripts/build_course.py` 可生成 HW1–HW4 自测版。自测版沿用题面、公式、本地测试和训练代码，单独调整环境准备及提交说明，并添加连接和查分单元。[MoGrade 客户端与测评服务源码](https://github.com/moxiao11/testTools) 在独立仓库维护。
