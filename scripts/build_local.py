"""从 MoGrade 自测版生成本地同步版。可选生成独立作业包，仅导出固定的上游 Git 对象。"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local"
SPECS = json.loads((LOCAL / "sources.json").read_text(encoding="utf-8"))
PREFIX = "CSer/Lectures/CMU10714/"
SITE = "https://mograde-hw0.mograde-hw0.workers.dev/"


HW0_IMPORT_SETUP = """# 训练在当前内核执行，切换版本时要让导入路径与命令行测试一致。
import importlib
src_dir = str(work / "src")
sys.path[:] = [src_dir] + [p for p in sys.path if p != src_dir and
                           not (p.startswith(str(root) + "/") and p.endswith("/src"))]
for module_name in ("simple_ml", "simple_ml_ext"):
    sys.modules.pop(module_name, None)
importlib.invalidate_caches()
"""


def notebook(hw, spec):
    doc = json.loads((ROOT / hw / f"{hw}-mograde.ipynb").read_text(encoding="utf-8"))
    cells = doc["cells"]

    def src(i):
        return "".join(cells[i]["source"])

    def update(i, text):
        cells[i]["source"] = text.strip().splitlines(keepends=True)

    assert spec["commit"] in src(1)
    title, rest = src(0).split("\n", 1)
    rest = rest.replace("按题面编辑云端硬盘中的源文件", "在本机编辑源文件").replace(
        "按原课要求编辑云端硬盘中的源文件", "按原课要求在本机编辑源文件")
    rest = rest.replace("先运行环境准备和连接单元", "先运行环境准备、载入代码和连接单元").replace(
        "保存后运行对应的测试和提交单元", "同步后重新载入代码，再运行对应的测试和提交单元")
    if hw == "hw0":
        rest = rest.replace("（自动）下载到 Google 云端硬盘的", "桌面作业目录的")
        rest = rest.replace("这会将你的 Google 云端硬盘文件夹加载到 Colab 笔记本环境中，创建一个 `/10714/hw0` 目录，并将 HW0 的公开仓库克隆到这个目录中。",
                            "第二个代码单元会读取你的源码，并在运行时中用课程仓库的固定版本准备测试和数据。")
        update(4, src(4).replace("你的 `10714/hw0` 目录", "本次运行时的 `/content/10714-run/hw0/<版本号>` 目录"))
    if hw == "hw3":
        for i, cell in enumerate(cells):
            if cell["cell_type"] == "markdown" and i:
                text = src(i).replace("挂载云端硬盘、用 `%cd` 进入 hw3 文件夹，以及重新连接 MoGrade",
                                      "环境准备、载入代码、重新连接 MoGrade").replace(
                    "你的代码保存在云端硬盘里，不会丢失。", "重新编译前，核对版本号。").replace(
                    "压缩包也保存在云端硬盘的 `hw3` 文件夹中", "可在当前运行时的工作目录中找到压缩包，请在断开前保存")
                if text != src(i):
                    update(i, text)
    title = title.replace("MoGrade 自测版", "MoGrade 本地同步版")
    update(0, f"""{title}

[下载作业包和同步指南](https://moxiao11.github.io/courses/dlsys-{hw}/) · [查看原题成绩]({SITE}?hw={hw}) · [查看加测]({SITE}?hw={hw}&track=extra)

如已启用后台同步，可直接编辑作业。手动启动同步时，在电脑的 `{PREFIX}` 下运行 `/usr/bin/python3 sync.py {hw} --watch`。确认同步成功后，先运行「环境准备」，再运行「载入代码」。默认从云端硬盘的 `{PREFIX}{hw}.zip` 读取。Drive 不可用时可选择「只从电脑上传」，上传本机的 `upload/{hw}.zip`。

**每次修改后重新运行「载入代码」，核对版本号后再提交。** 代码运行在临时磁盘。编译和训练按题面执行，重要输出请另存。测试和提交命令各自开启新进程。若之前已在当前内核导入旧版模块，请先重启会话再运行训练。请只运行你信任的代码。
{rest}""")
    install = "\n".join(s for s in src(3 if hw == "hw0" else 1).splitlines() if s.startswith("%pip"))
    assert len(install.splitlines()) == 2
    update(1, "# @title 环境准备 · 每个运行时执行一次\n" + install)
    code = (ROOT / "scripts/load_local.py.in").read_text(encoding="utf-8").strip()
    code = code.replace("@HW@", hw).replace("@SHA@", spec["commit"]).replace("@FILES@", "\n".join(spec["files"]))
    code = code.replace("@IMPORT_SETUP@\n", HW0_IMPORT_SETUP if hw == "hw0" else "")
    compile(code, hw, "exec")
    if hw == "hw0":
        update(2, "重连运行时后请重新运行环境准备、载入代码和[连接单元](#scrollTo=hw0-login)。")
        update(3, code)
    else:
        anchor = f"{hw}-load-source"
        cell = dict(cell_type="code", metadata={"id": anchor}, execution_count=None, outputs=[],
                    source=code.splitlines(keepends=True))
        if doc["nbformat_minor"] >= 5:
            cell["id"] = anchor
        cells.insert(2, cell)
    for i in ([1, 3] if hw == "hw0" else [1, 2]):
        cells[i].update(outputs=[], execution_count=None)
    doc["metadata"].setdefault("colab", {})["name"] = f"{hw.upper()} · MoGrade 本地同步版"
    path = ROOT / hw / f"{hw}-local.ipynb"
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def bundle(hw, spec, path, checkout, output):
    if checkout is None:
        checkout = output / hw
        subprocess.run(["git", "clone", "--no-checkout", f"https://github.com/dlsyscourse/{hw}.git", str(checkout)], check=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(checkout), *args])

    sha = spec["commit"]
    entries = git("ls-tree", "-r", "--name-only", sha).decode().splitlines()
    assert sorted(spec["files"]) == sorted(f for f in entries if f.startswith(("src/", "apps/", "python/")))
    destination = output / f"CMU10714-{hw}.zip"
    with zipfile.ZipFile(destination, "w") as z:
        def add(name, data):
            z.writestr(zipfile.ZipInfo(PREFIX + name), data, compress_type=zipfile.ZIP_DEFLATED)
        for name in ("sync.py", "sources.json", "README.md"):
            add(name, (LOCAL / name).read_bytes())
        add("colab/" + path.name, path.read_bytes())
        for name in entries:
            if name.startswith(".") or name.endswith(".ipynb"):
                continue
            add(hw + "/" + name, git("show", sha + ":" + name))
    return destination


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, help="同时把每份作业的起始 ZIP 写入此目录")
    p.add_argument("--repos", type=Path, help="可选的上游 Git 仓库缓存，子目录分别为 hw0 至 hw4")
    args = p.parse_args()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
    for key, data in SPECS.items():
        file = notebook(key, data)
        if args.output:
            with tempfile.TemporaryDirectory() as temp:
                repo = args.repos / key if args.repos else None
                result = bundle(key, data, file, repo, Path(temp))
                (args.output / result.name).write_bytes(result.read_bytes())
                if key in ("hw0", "hw1", "hw2"):
                    lite = args.output / f"CMU10714-{key}-code.zip"
                    with zipfile.ZipFile(result) as src, zipfile.ZipFile(lite, "w") as dest:
                        for entry in src.namelist():
                            if not entry.startswith(PREFIX + key + "/data/"):
                                dest.writestr(zipfile.ZipInfo(entry), src.read(entry),
                                              compress_type=zipfile.ZIP_DEFLATED)
        print(file.name)
