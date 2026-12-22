# CMU 10-414/714 · 在本机写，在 Colab 跑

把网站下载的作业包解压到桌面，打开 `CSer/Lectures/CMU10714`。每个包只含对应作业、测试、中文版笔记本和同步工具。重复下载时请保留已写过的源文件。已有的 Drive 作业可手动下载后合并，这个工具不会从云端覆盖本机答案。

| 作业 | 本机从哪里开始 | 运行和提交 | 成绩 |
| --- | --- | --- | --- |
| HW0 | `hw0/src/simple_ml.py` | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw0) |
| HW1 | `hw1/python/needle/ops/ops_mathematic.py` | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw1/hw1-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw1) |
| HW2 | `hw2/python/needle/`，先迁移 HW1 代码 | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw2/hw2-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw2) |
| HW3 | `hw3/python/needle/backend_ndarray/ndarray.py` 和 `hw3/src/` | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw3/hw3-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw3) |
| HW4 | `hw4/python/needle/`、`hw4/src/` 和 `hw4/apps/`，先迁移之前的实现 | [Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw4/hw4-local.ipynb) | [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw4) |

## 用 MoGrade 同步

已经绑定并启用后台同步的电脑可直接做题。新设备用 GitHub 登录 [MoGrade](https://mograde-hw0.mograde-hw0.workers.dev/)，展开「代码同步」，生成设备密钥。在终端中执行以下命令，按提示粘贴设备密钥。需要 Python 3 和 requests。

```bash
cd ~/Desktop/CSer/Lectures/CMU10714
python3 sync.py --bind
python3 sync.py all --backend mograde --watch
```

首次会上传已解压的 HW0–HW4，之后自动合并连续保存，网络异常会重试。可将 `all` 换成 `hw0` 等单份作业。按 Ctrl+C 停止，单次上传用 `--push` 替换 `--watch`。只上传 [清单](sources.json) 内的源码，请勿在这些文件中写入密钥。设备密钥只负责上传，有效期 180 天，保存在本机 `~/.config/cser/cmu10714-upload`。重新绑定会使旧设备密钥失效。

每份源码 ZIP 上限 256 KiB，保留最近 10 个版本。「代码同步」可以下载历史源码或选择让 Colab 读取的版本。下一次上传不同内容会恢复跟随最新版本。选择版本不会写回本机或 Drive。

## 运行与查分

1. 保存后等 `MoGrade同步状态.txt` 显示「已校验」。从上表打开本地同步版，运行「环境准备」和「载入代码」，默认选择「MoGrade 云端同步」。无需挂载 Drive。
2. 在同一 GitHub 账号下[获取 Colab 密钥](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw0#key)，勾选允许读取源码，粘贴到隐藏输入框。旧版仅评分密钥需重新生成。有效期 24 小时，重置后旧密钥失效。请只在可信运行时使用，切勿将密钥写进笔记本。
3. 先运行测试，核对 12 位版本号，再运行提交单元。测试、提交和加测前都会自动拉取选定版本。拉取失败会停止。原题和加测分别记录，均为独立自测。更换 Google 账号后重新准备和载入即可。
4. HW0–HW2 主要用 CPU。HW3 的 CUDA 部分需要 GPU，HW4 要先按题面迁入前序实现（含 C++ 后端）并下载数据集。按题面编译，新版本缺少 CPU 扩展时测试会尝试编译。切换运行时后重新准备和载入。模型等输出请另存。

## 可选的独立 Google Drive 备份

Ubuntu 用户按 Alt + F2，输入 `gnome-control-center online-accounts`，回车。选 Google，登录与 Colab 相同的账号，启用「文件」。打开文件管理器，在左侧进入该账号的「我的云端硬盘」。若有多个账号，请只挂载需要同步的那一个。详见 [Ubuntu 在线账户说明](https://help.ubuntu.com/stable/ubuntu-help/accounts-add.html.en)。

在课程目录打开终端，运行以下命令。将 hw0 换成其他作业编号即可。

```bash
cd ~/Desktop/CSer/Lectures/CMU10714
/usr/bin/python3 sync.py hw0 --watch
```

第一次会上传一份，之后每 4 秒检查本地保存的修改。终端会显示 12 位版本号、上传校验结果、Colab 和成绩链接。监听时也可打开课程文件夹下的 `同步状态.txt` 查看最近一次记录，以「已校验」为准。按 Ctrl+C 停止。只想同步一次用 `--push` 代替 `--watch`。省略作业编号会处理所有已解压的作业。若已配置过 rclone 的个人云盘连接 `gdrive`，也可以追加 `--backend rclone`。

只把 [sources.json](sources.json) 列出的课程源文件写入「我的云端硬盘」下的 `CSer/Lectures/CMU10714/hw0.zip`，同一作业更新同名文件。不上传数据、模型、测试、编译产物和额外文件，不会动原来的 `10714/hw0`。不要在同步文件写入密钥。以本机为准，保留重要版本请单独备份。

在「载入代码」中选「读取自动同步」可使用 Drive 备份。Drive 和手动上传模式均需在修改后重跑「载入代码」，提交前运行笔记本的连接单元。

## 手动上传

执行 `python3 sync.py hw0` 只在本地生成 `upload/hw0.zip`。在「载入代码」中选「只从电脑上传」，选择这个小 ZIP。请勿选择网站下载的整个起始包。也可用「电脑上传并备份」写入独立的 `10714-manual/hw0.zip`，下次选「读取上次备份」。

起始源码、测试和配套数据来自 [CMU Deep Learning Systems](https://dlsyscourse.org/assignments/) 的 [HW0](https://github.com/dlsyscourse/hw0)、[HW1](https://github.com/dlsyscourse/hw1)、[HW2](https://github.com/dlsyscourse/hw2)、[HW3](https://github.com/dlsyscourse/hw3) 和 [HW4](https://github.com/dlsyscourse/hw4)。版本见清单。中文笔记本和 MoGrade 为非官方自学工具。
