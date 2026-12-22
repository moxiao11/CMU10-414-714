"""从 HW1–HW4 中文直译版生成 MoGrade 版。只依赖 Python 标准库。"""
import json
from pathlib import Path
import re

from extra import CLIENT, append_extra

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://mograde-hw0.mograde-hw0.workers.dev/"
MUGRADE = "717e300a5c2ddc0c729746946f8dc9f0d1c0ecea"
REVISIONS = {
    "hw1": "aef53fc0a64652fb280a392d9194ee70d14d093a",
    "hw2": "efd456b97e22fd3ce49d338bad1249a104147816",
    "hw3": "b8e8825b983e7f0ef494d978a1e272406b482b72",
    "hw4": "f12d0b734e3663c8ceb63c4ade615bfd9e9f87af",
}
# 按原课提交项顺序记录对应的题面。HW2 的两种图像变换共用一个提交单元。
SECTIONS = {
    "hw1": [4, 7, 14, 17, 22, 25],
    "hw2": [6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 49, 51, 54, 57],
    "hw3": [6, 9, 13, 17, 21, 28, 32, 36, 40],
    "hw4": [8, 11, 14, 51, 54, 69, 79, 82, 85, 88],
}
SUBMIT = re.compile(r'!python3 -m mugrade submit [^\n]+? -k "([^"]+)"')


def build(hw):
    doc = json.loads((ROOT / hw / f"{hw}-zh.ipynb").read_text(encoding="utf-8"))
    cells = doc["cells"]
    url = SITE + "?hw=" + hw

    def source(index):
        return "".join(cells[index]["source"])

    def replace(index, text):
        cells[index]["source"] = text.strip().splitlines(keepends=True)

    def anchor(cell, name):
        cell["metadata"]["id"] = f"{hw}-{name}"
        if doc["nbformat_minor"] >= 5:
            cell["id"] = f"{hw}-{name}"

    def extra(kind, name, text):
        cell = {"cell_type": kind, "metadata": {}, "source": text.strip().splitlines(keepends=True)}
        anchor(cell, name)
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        return cell

    count = 0
    for i, cell in enumerate(cells):
        anchor(cell, f"part-{i:02}")
        if cell["cell_type"] == "code":
            cell["execution_count"] = None
            text, matches = SUBMIT.subn(rf'!python3 -m mograde submit {hw} -k "\1"', source(i))
            if matches:
                count += matches
                replace(i, text)
    assert count == len(SECTIONS[hw])
    for q, index in enumerate(SECTIONS[hw], 1):
        anchor(cells[index], f"q{q}")

    heading, rest = source(0).split("\n", 1)
    replace(0, f"""
{heading} · MoGrade 自测版

> [MoGrade 成绩页]({url}) · [中文直译版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/{hw}/{hw}-zh.ipynb)
>
> [可选加测](#scrollTo={hw}-extra) 单独计分。保存副本后，先运行环境准备和连接单元。按题面编辑云端硬盘中的源文件，保存后运行对应的测试和提交单元。
>
> 本版沿用原课的 {count} 个提交项。原题提交时在 Colab 重跑课程公开测试，每个测试函数计一个检查点，只同步测试计数。原题分值供对照，不代表 CMU 官方成绩，也不会向 CMU 提交。
{rest}""")
    packages = ' pybind11 "cmake>=3.27,<4"' if hw in ("hw3", "hw4") else ""
    replace(1, f"""
from google.colab import drive
from pathlib import Path
import os
import subprocess

drive.mount('/content/drive')
work = Path('/content/drive/MyDrive/10714/{hw}')
work.parent.mkdir(parents=True, exist_ok=True)
if not work.exists():
    subprocess.run(['git', 'clone', '--no-checkout', 'https://github.com/dlsyscourse/{hw}.git', str(work)], check=True)
    subprocess.run(['git', 'checkout', '--detach', '{REVISIONS[hw]}'], cwd=work, check=True)
elif not (work / 'python/needle').is_dir() or not (work / 'tests/{hw}').is_dir():
    raise RuntimeError('已有的 10714/{hw} 目录不完整，未覆盖任何文件。请先检查并备份该目录。')
os.chdir(work)
print('当前作业目录', work)
%pip install -q --no-deps git+https://github.com/dlsyscourse/mugrade.git@{MUGRADE}
%pip install -q pytest numdifftools{packages} git+https://github.com/moxiao11/testTools.git@{CLIENT}
""")
    instructions = f"""### 连接 MoGrade

[获取 MoGrade 密钥]({url}#key)，运行下方单元，在隐藏输入框中粘贴并按回车。看到「已连接」即可继续。密钥有效期为 24 小时，各作业共用。请勿输入课程密钥，也不要把密钥写进代码或分享给他人。

每个运行时只需连接一次。重连后请重新运行准备和连接单元。同一运行时的代码可读取环境变量，请只运行可信代码。"""
    if hw == "hw3":
        instructions += "\n\n第 6–9 部分需要 GPU。切换运行时后，请按第 6 部分之前的说明重新连接和编译。全部跳过的 CUDA 测试不会提交。"
        replace(26, source(26).replace("设置 `MY_API_KEY`", "重新连接 MoGrade"))
        replace(44, "## 导出代码（可选）\n\n自测成绩已按项同步，无需上传压缩包。\n\n" + source(44).split("\n\n")[-1])
    if hw == "hw4":
        instructions += "\n\n若未启用 GPU，课程标为可选的 GPU 测试会跳过。首次编译前，请先按下面的说明补全之前作业的代码。"
        # 原课先 make，后提示复制 HW3 实现。空模板缺少 C++ 函数定义。
        for i in (48, 65, 74):
            replace(i, source(i).replace("向 mugrade 提交", "向 MoGrade 提交"))
        cells.insert(3, cells.pop(7))
    start = {"hw1": 2, "hw2": 4, "hw3": 3, "hw4": 3}[hw]
    cells[2:start] = [
        extra("markdown", "connect", instructions),
        extra("code", "login", f'import mograde\nmograde.login(hw="{hw}")'),
    ]
    append_extra(doc, hw, SITE)
    cells.append(extra("markdown", "scores", f"### 查询原题自测成绩\n\n[查看提交记录]({url})。以下汇总显示各项单次最佳成绩。"))
    cells.append(extra("code", "status", f"!python3 -m mograde status {hw}"))
    assert len(set(c["metadata"]["id"] for c in cells)) == len(cells)
    result = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    assert all(x not in result for x in ["-m mugrade submit", "MY_API_KEY", "YOUR_GRADER_KEY_HERE"])
    (ROOT / hw / f"{hw}-mograde.ipynb").write_text(result, encoding="utf-8")


if __name__ == "__main__":
    for assignment in REVISIONS:
        build(assignment)
