"""从保留原课流程的中文译本生成 MoGrade 版。只使用 Python 标准库。"""
import json
from pathlib import Path
import re

from extra import CLIENT, append_extra

HW0 = Path(__file__).resolve().parents[1] / "hw0"
SITE = "https://mograde-hw0.mograde-hw0.workers.dev/"
ORIGINAL = "64862053e2d82ca465307a76b25ef0bd30dd08fb"
MUGRADE = "717e300a5c2ddc0c729746946f8dc9f0d1c0ecea"
doc = json.loads((HW0 / "hw0-zh.ipynb").read_text(encoding="utf-8"))
cells = doc["cells"]
assert len(cells) == 41


def source(i):
    return "".join(cells[i]["source"])


def replace(i, text):
    cells[i]["source"] = text.strip().splitlines(keepends=True)


def extra(kind, anchor, text):
    cell = {"cell_type": kind, "metadata": {"id": anchor}, "source": text.strip().splitlines(keepends=True)}
    if kind == "code":
        cell.update(execution_count=None, outputs=[])
    return cell


for i, cell in enumerate(cells):
    cell["metadata"]["id"] = f"hw0-part-{i:02d}"
    if cell["cell_type"] == "code":
        cell["execution_count"] = None

for q, i in enumerate((4, 13, 17, 21, 27, 34), 1):
    assert source(i).startswith(f"## 第 {q} 题")
    cells[i]["metadata"]["id"] = f"hw0-q{q}"

replace(0, source(0).replace("## 10-714：作业 0", f"""## 10-714：作业 0 · MoGrade 自测版

> [MoGrade 成绩页]({SITE}) · [中文直译版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-zh.ipynb)
>
> [可选加测](#scrollTo=hw0-extra) 单独计分。本版用于独立自测，保留原题、公式、测试和训练代码，调整环境准备及评分流程。请先保存副本，再按原课要求编辑云端硬盘中的源文件。第 1 题测试后连接一次 MoGrade，之后逐题运行提交单元。只上传计算结果，不向 CMU 提交。
>
> 笔记本中预先显示的测试和训练输出来自原课，仅供参考。"""))
replace(1, f"""
from google.colab import drive
from pathlib import Path
import os
import subprocess

drive.mount('/content/drive')
hw0 = Path('/content/drive/MyDrive/10714/hw0')
hw0.parent.mkdir(parents=True, exist_ok=True)
if not hw0.exists():
    subprocess.run(['git', 'clone', '--no-checkout', 'https://github.com/dlsyscourse/hw0.git', str(hw0)], check=True)
    subprocess.run(['git', 'checkout', '--detach', '{ORIGINAL}'], cwd=hw0, check=True)
elif not (hw0 / 'src/simple_ml.py').is_file() or not (hw0 / 'tests/test_simple_ml.py').is_file():
    raise RuntimeError('已有的 10714/hw0 目录不完整，未覆盖任何文件。请先检查并备份该目录。')
os.chdir(hw0)
print('当前作业目录', hw0)
""")
replace(2, """接下来的单元会安装所需的库。`mugrade` 是原课测试文件导入的依赖，`mograde` 是本版使用的提交客户端。重连运行时后，请重新运行这两个准备单元和[连接单元](#scrollTo=hw0-login)。""")
replace(3, f"""
%pip install -q --no-deps git+https://github.com/dlsyscourse/mugrade.git@{MUGRADE}
%pip install -q pybind11 numdifftools pytest git+https://github.com/moxiao11/testTools.git@{CLIENT}
""")
replace(10, f"""
### 连接 MoGrade 并提交第 1 题

1. 打开 [MoGrade 获取密钥]({SITE}#key)，生成并复制自己的提交密钥。自测不需要 CMU 账号。请在同一个浏览器里查看成绩。
2. 运行下方连接单元，在隐藏输入框中粘贴密钥并按回车。看到「已连接」后，运行下一格提交第 1 题。不要把密钥写进代码或输出里，也不要输入原课密钥。
3. 每道题先运行 `pytest`，再运行紧随其后的 `mograde submit` 单元。提交后直接显示各检查点的结果。[成绩页]({SITE}) 记录每题单次最佳成绩。

连接信息只保留在当前运行时的环境变量中，同一运行时的代码可读取它，请只运行可信的代码。密钥有效期为 24 小时。密钥失效后重新获取并运行连接单元即可。
""")
for i in (11, 16, 20, 24, 30, 37):
    match = re.fullmatch(r'!python3 -m mugrade submit YOUR_GRADER_KEY_HERE hw0 -k "([^"]+)"', source(i).strip())
    assert match, i
    replace(i, f'!python3 -m mograde submit hw0 -k "{match[1]}"')

# 保留对于本地运行、调试和诚信的说明，区分两套服务的提交要求。
text = source(12).replace("提交给 mugrade 自动评分系统", "的计算结果提交给 MoGrade")
text = text.replace("tests/test_simply_ml.py", "tests/test_simple_ml.py")
text = text.replace("np.array[5,6]", "np.array([5,6])")
text = text.replace("然后将结果发送给 mugrade 服务器。", "MoGrade 客户端会在本地收集这些调用的结果，按题发送给自测服务器。")
text = text.replace("如果你已经登录 mugrade 系统，就可以进入“Homework 0”作业查看更新后的成绩（如果你已经打开了这个页面，请视需要刷新页面）。", f"你可以在 [MoGrade 成绩页]({SITE}) 查看更新后的成绩。")
text = text.split("为了解决这一问题，除了提交自动评分测试之外")[0]
replace(12, text + "\n\n原课另有源码归档和助教复核要求。MoGrade 自测只接收结果，不能代替正式交作业。")
for i in (15, 36):
    replace(i, source(i).replace("提交给 mugrade", "提交给 MoGrade").replace("将你的代码", "将你的计算结果"))

cells.insert(11, extra("code", "hw0-login", "import mograde\nmograde.login()"))
append_extra(doc, "hw0", SITE)
cells.append(extra("markdown", "hw0-summary", f"""### 查看 HW0 原题成绩

下方单元只查询已提交的最佳成绩，不会重新提交。也可以在 [MoGrade]({SITE}) 查看最近的提交记录。使用完毕可运行 `mograde.logout()` 清除当前运行时的连接。"""))
cells.append(extra("code", "hw0-status", "!python3 -m mograde status hw0"))
doc["metadata"]["colab"] = {"name": "HW0 · 深度学习系统 · MoGrade 自测版"}
result = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
assert "YOUR_GRADER_KEY_HERE" not in result and "mugrade.org/" not in result
assert result.count("!python3 -m mograde submit hw0") == 6
(HW0 / "hw0-mograde.ipynb").write_text(result, encoding="utf-8")
