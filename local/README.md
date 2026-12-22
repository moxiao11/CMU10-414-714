# CMU 10-414/714 · 在本机写，在 Colab 跑

把网站下载的作业包解压到桌面，打开 `CSer/Lectures/CMU10714`。每个包只含对应作业、测试、中文版笔记本和同步工具。重复下载时请保留已写过的源文件。已有的 Drive 作业可手动下载后合并，这个工具不会从云端覆盖本机答案。

| 作业 | 本机从哪里开始 | 运行和提交 | 成绩 |
| --- | --- | --- | --- |
| HW0 | `hw0/src/simple_ml.py` | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw0) |
| HW1 | `hw1/python/needle/ops/ops_mathematic.py` | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw1/hw1-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw1) |
| HW2 | `hw2/python/needle/`，先迁移 HW1 代码 | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw2/hw2-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw2) |
| HW3 | `hw3/python/needle/backend_ndarray/ndarray.py` 和 `hw3/src/` | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw3/hw3-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw3) |
| HW4 | `hw4/python/needle/`、`hw4/src/` 和 `hw4/apps/`，先迁移之前的实现 | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw4/hw4-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw4) |

## 同步到个人 Google Drive

Ubuntu 用户按 Alt + F2，输入 `gnome-control-center online-accounts`，回车。选 Google，登录与 Colab 相同的账号，启用「文件」。打开文件管理器，在左侧进入该账号的「我的云端硬盘」。若有多个账号，请只挂载需要同步的那一个。详见 [Ubuntu 在线账户说明](https://help.ubuntu.com/stable/ubuntu-help/accounts-add.html.en)。

在课程目录打开终端，运行以下命令。将 hw0 换成其他作业编号即可。

```bash
cd ~/Desktop/CSer/Lectures/CMU10714
/usr/bin/python3 sync.py hw0 --watch
```

第一次会上传一份，之后每 4 秒检查本地保存的修改。终端会显示 12 位版本号、上传校验结果、Colab 和成绩链接。监听时也可打开课程文件夹下的 `同步状态.txt` 查看最近一次记录，以「已校验」为准。按 Ctrl+C 停止。只想同步一次用 `--push` 代替 `--watch`。省略作业编号会处理所有已解压的作业。若已配置过 rclone 的个人云盘连接 `gdrive`，也可以追加 `--backend rclone`。

只把 [sources.json](sources.json) 列出的课程源文件写入「我的云端硬盘」下的 `CSer/Lectures/CMU10714/hw0.zip`，同一作业更新同名文件。不上传数据、模型、测试、编译产物和额外文件，不会动原来的 `10714/hw0`。不要在同步文件写入密钥。以本机为准，保留重要版本请单独备份。

## 运行与查分

1. 点击上表 Colab 链接。HW0–HW2 主要用 CPU。HW3 第 6–9 部分使用 GPU，HW4 视题目选择。切换运行时后要重新准备和编译。
2. 运行「环境准备」和「载入代码」，默认选择「读取自动同步」。核对版本号与本机一致。运行时磁盘是临时的，模型等输出请另行保存。
3. 用 GitHub 登录 MoGrade，生成密钥并粘贴到笔记本连接单元的隐藏输入框。HW0 在第 1 题连接，其他作业在开头连接。不要把密钥写到代码里。
4. 按题面运行编译、测试和提交单元。HW3、HW4 切换版本后要重新运行 `!make`。提交后立即显示检查点结果，网页记录历史和每项最佳成绩。原题和加测分别记录，均为独立自测。
5. 每次修改后，等终端确认同步，重跑「载入代码」再提交。测试和提交各自启动新进程。已在当前会话导入旧模块的训练单元可能使用缓存，重启会话并重新准备、载入、连接和编译后再训练。

## Drive 不可用时

执行 `python3 sync.py hw0` 只在本地生成 `upload/hw0.zip`。在「载入代码」中选「只从电脑上传」，选择这个小 ZIP。请勿选择网站下载的整个起始包。也可用「电脑上传并备份」写入独立的 `10714-manual/hw0.zip`，下次选「读取上次备份」。

起始源码、测试和配套数据来自 [CMU Deep Learning Systems](https://dlsyscourse.org/assignments/) 的 [HW0](https://github.com/dlsyscourse/hw0)、[HW1](https://github.com/dlsyscourse/hw1)、[HW2](https://github.com/dlsyscourse/hw2)、[HW3](https://github.com/dlsyscourse/hw3) 和 [HW4](https://github.com/dlsyscourse/hw4)。版本见清单。中文笔记本和 MoGrade 为非官方自学工具。
