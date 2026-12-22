#!/usr/bin/env python3
"""在电脑上编辑，单向上传指定的课程源码。"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

TOOLS = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("CSER_COURSE_ROOT", TOOLS))
COURSES = json.loads((TOOLS / "sources.json").read_text(encoding="utf-8"))
DEST = "CSer/Lectures/CMU10714"
COLAB = "https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main"
GRADE = "https://mograde-hw0.mograde-hw0.workers.dev/"


def archive(hw):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as out:
        for name in COURSES[hw]["files"]:
            rel = Path(name)
            if (rel.parts[0] not in ("python", "apps", "src") or ".." in rel.parts or
                    rel.suffix not in (".py", ".cpp", ".cc", ".cu", ".h", ".hpp")):
                raise ValueError(f"不支持的源码路径：{name}")
            path = ROOT / hw / name
            if path.resolve() != path or not path.is_file() or path.stat().st_size > 4_000_000:
                raise ValueError(f"找不到普通源文件或文件过大：{path}")
            out.writestr(zipfile.ZipInfo(name), path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


def drive_home():
    from gi.repository import Gio
    monitor = Gio.VolumeMonitor.get()
    expected = os.environ.get("CSER_DRIVE_ID")

    def selected(root):
        if not root or root.get_uri_scheme() != "google-drive":
            return False
        identity = hashlib.sha256(root.get_uri().rstrip("/").encode()).hexdigest()
        return not expected or identity == expected

    def roots():
        return [m.get_root() for m in monitor.get_mounts()
                if selected(m.get_root())]
    mounted = roots()
    if not mounted:
        volumes = [v.get_activation_root() for v in monitor.get_volumes()]
        google = [g for g in volumes if selected(g)]
        if len(google) == 1:
            subprocess.run(["gio", "mount", google[0].get_uri()], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=25)
            mounted = roots() or [google[0]]
    if len(mounted) != 1:
        raise ValueError("请在 Ubuntu 文件管理器中仅挂载目标 Google 账号，进入「我的云端硬盘」。")
    # GVfs 用 ID 作路径。根目录还有「与我共享」和共享云端硬盘，均不可作为目标。
    home = []
    for info in mounted[0].enumerate_children("standard::name,standard::type", Gio.FileQueryInfoFlags.NONE, None):
        if info.get_file_type() == Gio.FileType.DIRECTORY and not info.get_name().startswith("GVfs"):
            home.append(mounted[0].get_child(info.get_name()))
    if len(home) != 1:
        raise ValueError("无法确定「我的云端硬盘」，请检查文件管理器中的 Google 连接。")
    return home[0]


def desktop_upload(home, hw, raw):
    from gi.repository import Gio
    # GVfs 将按名称访问的 Google Drive 项显示为符号链接，改用真实 ID。
    def lookup(parent, title, kind):
        matches = [info for info in parent.enumerate_children(
            "standard::name,standard::display-name,standard::type",
            Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS, None) if info.get_display_name() == title]
        if not matches:
            return None
        if len(matches) != 1 or matches[0].get_file_type() != kind:
            raise ValueError(f"云端的 {title} 重名或类型不符，请先检查。")
        return parent.get_child(matches[0].get_name())

    directory = home
    for part in DEST.split("/"):
        child = lookup(directory, part, Gio.FileType.DIRECTORY)
        if child is None:
            directory.get_child(part).make_directory(None)
            child = lookup(directory, part, Gio.FileType.DIRECTORY)
            if child is None:
                raise OSError(f"等待 Drive 更新目录 {part}")
        directory = child
    name = hw + ".zip"
    f = lookup(directory, name, Gio.FileType.REGULAR)
    if f is not None:
        _, old, etag = f.load_contents(None)
        if old == raw:
            return
        # 不覆盖同名的无关压缩包。
        with zipfile.ZipFile(io.BytesIO(old)) as z:
            if sorted(z.namelist()) != sorted(COURSES[hw]["files"]):
                raise ValueError("目标 ZIP 的文件清单不符，请先备份并移走同名文件。")
        f.replace_contents(raw, etag, False, Gio.FileCreateFlags.NONE, None)
    else:
        stream = directory.get_child(name).create(Gio.FileCreateFlags.NONE, None)
        try:
            stream.write_all(raw, None)
        finally:
            stream.close(None)
    f = lookup(directory, name, Gio.FileType.REGULAR)
    if f is None or f.load_contents(None)[1] != raw:
        raise OSError("上传后回读不一致，稍后重试。")


def upload(hw, path, raw, backend):
    if backend == "rclone":
        cli = shutil.which("rclone") or str(ROOT / ".tools/rclone")
        dest = "gdrive:" + DEST + "/" + path.name
        subprocess.run([cli, "copyto", str(path), dest, "--checksum"], check=True, timeout=120)
        if subprocess.check_output([cli, "cat", dest], timeout=90) != raw:
            raise OSError("Drive 回读校验失败")
    else:
        try:
            from gi.repository import GLib
        except ImportError:
            raise ValueError("请用 /usr/bin/python3 运行，或选择 --backend rclone。") from None
        try:
            desktop_upload(drive_home(), hw, raw)
        except GLib.Error as exc:
            raise OSError(f"Drive 连接或写入失败（{exc.code}），请在文件管理器中重新打开 Google 账号。") from None


def save(hw, raw):
    target = ROOT / "upload" / (hw + ".zip")
    target.parent.mkdir(exist_ok=True)
    if target.parent.resolve() != target.parent:
        raise ValueError("upload 目录不能是符号链接")
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
        tmp.write(raw)
    os.replace(tmp.name, target)
    return target


def update_status(states, hw, message):
    states[hw] = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {message}"
    lines = ["CMU10714 · 最近一次同步记录（本机 → Google Drive）", ""]
    lines.extend(f"{key.upper()}  {value}" for key, value in states.items())
    lines.extend(["", "请在 Colab 重跑「载入代码」，核对 12 位版本号。", "关闭监听后，这份记录会保留。"])
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ROOT, delete=False) as tmp:
            tmp.write("\n".join(lines) + "\n")
        os.replace(tmp.name, ROOT / "同步状态.txt")
    except OSError:
        print("无法写入同步状态文件，请查看终端日志。", file=sys.stderr, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hw", nargs="?", choices=[*COURSES, "all"], default="all")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--watch", action="store_true", help="持续同步，按 Ctrl+C 停止")
    mode.add_argument("--push", action="store_true", help="上传一次并回读校验")
    parser.add_argument("--backend", choices=["ubuntu", "rclone"], default="ubuntu")
    args = parser.parse_args()
    names = [h for h in COURSES if (ROOT / h).is_dir()] if args.hw == "all" else [args.hw]
    if not names:
        parser.error("请先解压至少一份作业。")
    last = {}
    retry = {}
    states = dict.fromkeys(names, "等待首次检查")
    if args.watch:
        print("正在监听", ", ".join(names), "· Ctrl+C 停止 · 仅上传清单内的源码", flush=True)
    while True:
        failed = False
        for hw in names:
            if time.monotonic() < retry.get(hw, 0):
                continue
            try:
                raw = archive(hw)
                if last.get(hw) == raw:
                    continue
                version = hashlib.sha256(raw).hexdigest()[:12]
                path = save(hw, raw)
                print(f"{hw.upper()} · {version} · {path}", flush=True)
                if args.watch or args.push:
                    if args.watch:
                        update_status(states, hw, f"正在上传  {version}")
                    upload(hw, path, raw, args.backend)
                    if args.watch:
                        update_status(states, hw, f"已校验    {version}")
                    print(f"已校验 Drive/{DEST}/{path.name} · 版本 {version}", flush=True)
                print(f"Colab  {COLAB}/{hw}/{hw}-local.ipynb\n成绩  {GRADE}?hw={hw}", flush=True)
                last[hw] = raw
            except (ValueError, OSError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
                print(f"{hw} 未同步：{exc}", file=sys.stderr, flush=True)
                if args.watch:
                    update_status(states, hw, f"未同步，稍后重试  {exc}")
                failed = True
                retry[hw] = time.monotonic() + 30
                last.pop(hw, None)
        if not args.watch:
            return int(failed)
        time.sleep(4)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("已停止同步。")
