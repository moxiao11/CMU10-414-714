"""离线核对同步笔记本、官方起始包及只包含源码的个人 ZIP。"""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

from build_local import HW0_IMPORT_SETUP, LOCAL, PREFIX, ROOT, SPECS


def check_hw0_imports(loader):
    """在同一会话切换源码版本，包含首次直接运行训练单元的情况。"""
    import sys
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    from textwrap import indent
    assert indent(HW0_IMPORT_SETUP, " " * 12) in loader
    with TemporaryDirectory() as temp, patch.object(sys, "path", list(sys.path)), patch.dict(sys.modules):
        root = Path(temp)
        for tag in ("first", "second", "first"):
            work = root / tag
            src = work / "src"
            src.mkdir(parents=True, exist_ok=True)
            (src / "simple_ml.py").write_text(f"version = {tag!r}\n")
            exec(HW0_IMPORT_SETUP, {"root": root, "work": work, "sys": sys})
            import simple_ml
            assert simple_ml.version == tag and Path(simple_ml.__file__).parent == src



def check_refresh(loader, hw, spec):
    """断网、权限过期或哈希不符时，不能留在上一份作业的目录中。"""
    from contextlib import chdir, redirect_stdout
    import hashlib
    import os
    import sys
    from tempfile import TemporaryDirectory
    from unittest.mock import Mock, patch
    from io import StringIO

    server = "https://mograde-hw0.mograde-hw0.workers.dev"
    req = Mock(RequestException=OSError)
    client = Mock()
    response = req.get.return_value

    def version(text):
        buf = BytesIO()
        with ZipFile(buf, "w") as z:
            for name in spec["files"]:
                z.writestr(name, text)
        response.content = buf.getvalue()
        sha = hashlib.sha256(response.content).hexdigest()
        response.headers = {"X-Source-SHA256": sha}
        response.status_code = 200
        return sha[:12]

    with TemporaryDirectory() as tmp, chdir(tmp), redirect_stdout(StringIO()), \
            patch.dict(os.environ, MOGRADE_SERVER=server, MOGRADE_TOKEN="test"), \
            patch.object(sys, "path", list(sys.path)), \
            patch.dict(sys.modules, requests=req, mograde=client):
        base = Path(tmp) / "10714-run" / hw / "starter"
        for name in spec["files"]:
            (base / name).parent.mkdir(parents=True, exist_ok=True)
        original = version("first")
        context = {}
        exec(loader.replace("/content", tmp), context)
        refresh = context["_mg_refresh"]
        assert context["tag"] == original
        second = version("second")
        refresh(hw)
        assert context["tag"] == second and Path.cwd().name == second
        assert all(Path(name).read_text() == "second" for name in spec["files"])
        assert not req.get.call_args.kwargs["allow_redirects"]
        for status in (200, 404, 429, 401):
            response.status_code = status
            response.headers = {}
            try:
                refresh(hw)
            except (RuntimeError, ValueError):
                assert Path.cwd() == Path(tmp)
            else:
                raise AssertionError("载入失败后不应继续运行旧版")
        client.logout.assert_called_once()


def check(hw, spec, repo, downloads):
    doc = (ROOT / hw / f"{hw}-local.ipynb").read_bytes()
    original = (ROOT / hw / f"{hw}-mograde.ipynb").read_bytes()

    def code(data):
        return ["".join(c["source"]) for c in json.loads(data)["cells"] if c["cell_type"] == "code"]

    new = code(doc)
    baseline = code(original)[2 if hw == "hw0" else 1:]
    assert len(new[2:]) == len(baseline)
    for modified, old in zip(new[2:], baseline):
        if "mograde.login(" in old:
            from textwrap import indent
            assert modified.endswith("else:\n" + indent(old, "    "))
            continue
        if any(x in old for x in ("pytest", "mograde submit", "mograde extra", "import needle", "from simple_ml", "!make")):
            assert modified.startswith(f'_mg_refresh("{hw}"')
        assert modified in (old, f'_mg_refresh("{hw}")\n' + old, f'_mg_refresh("{hw}", build=True)\n' + old), "原题命令被修改"
    compile(new[1], hw, "exec")
    check_refresh(new[1], hw, spec)
    assert spec["commit"] in new[1] and PREFIX.rstrip("/") in new[1]
    if hw == "hw0":
        check_hw0_imports(new[1])
    if not downloads:
        return

    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo / hw), *args])

    expected = {name: (LOCAL / name).read_bytes() for name in ("sync.py", "sources.json", "README.md")}
    expected[f"colab/{hw}-local.ipynb"] = doc
    for name in git("ls-tree", "-r", "--name-only", spec["commit"]).decode().splitlines():
        if not name.startswith(".") and not name.endswith(".ipynb"):
            expected[f"{hw}/{name}"] = git("show", spec["commit"] + ":" + name)
    with ZipFile(downloads / f"CMU10714-{hw}.zip") as archive:
        assert sorted(archive.namelist()) == sorted(PREFIX + name for name in expected)
        for name, data in expected.items():
            assert archive.read(PREFIX + name) == data, name

    if hw in ("hw0", "hw1", "hw2"):
        with ZipFile(downloads / f"CMU10714-{hw}-code.zip") as archive:
            lite = [name for name in expected if not name.startswith(hw + "/data/")]
            assert sorted(archive.namelist()) == sorted(PREFIX + name for name in lite)
            for name in lite:
                assert archive.read(PREFIX + name) == expected[name], name

    from local import sync
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    with TemporaryDirectory() as folder, patch.object(sync, "ROOT", Path(folder)):
        for name in [*spec["files"], "password.txt", "src/scratch.py"]:
            path = Path(folder) / hw / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected.get(hw + "/" + name, b"test"))
        raw = sync.archive(hw)
        assert raw == sync.archive(hw)
        with ZipFile(BytesIO(raw)) as sources:
            assert sorted(sources.namelist()) == sorted(spec["files"])
            for name in spec["files"]:
                assert sources.read(name) == expected[hw + "/" + name]
        first = Path(folder) / hw / spec["files"][0]
        first.unlink()
        first.symlink_to(Path(folder) / hw / "password.txt")
        try:
            sync.archive(hw)
        except ValueError:
            pass
        else:
            raise AssertionError("不应跟随符号链接")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos", type=Path)
    parser.add_argument("--downloads", type=Path)
    args = parser.parse_args()
    if bool(args.downloads) != bool(args.repos):
        parser.error("--repos 与 --downloads 需要一起提供")
    for key, data in SPECS.items():
        check(key, data, args.repos, args.downloads)
        print(key, "OK")
