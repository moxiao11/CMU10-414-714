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


KEY_FILE = Path.home() / ".config/cser/cmu10714-upload"


def bind():
    import getpass
    import re
    if not sys.stdin.isatty():
        raise ValueError("请在交互式终端绑定。")
    key = getpass.getpass("请粘贴 MoGrade「代码同步」中的设备上传密钥（隐藏输入）：").strip()
    if not re.fullmatch(r"ms_[a-f0-9]{64}", key):
        raise ValueError("请使用设备上传密钥，不要使用 Colab 密钥。")
    KEY_FILE.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=KEY_FILE.parent, mode="w", delete=False) as tmp:
        tmp.write(key)
    os.replace(tmp.name, KEY_FILE)
    print("已保存设备密钥，请运行 python3 sync.py --backend mograde --watch 开始同步。")


def send_source(hw, raw):
    try:
        import requests
    except ImportError:
        raise ValueError("请安装 requests 后重试。") from None
    if not KEY_FILE.is_file() or KEY_FILE.is_symlink() or KEY_FILE.stat().st_mode & 0o077:
        raise ValueError("请运行 python3 sync.py --bind 安全保存设备密钥。")
    if len(raw) > 256 * 1024:
        raise ValueError("源码包超过 256 KiB，请检查是否误写入了数据。")
    digest = hashlib.sha256(raw).hexdigest()
    headers = {"Authorization": "Bearer " + KEY_FILE.read_text().strip(),
               "X-Source-SHA256": digest, "Content-Type": "application/zip"}
    try:
        response = requests.put(GRADE + "api/source/" + hw, data=raw, headers=headers,
                                timeout=(6, 15), allow_redirects=False)
        if response.status_code == 401:
            raise ValueError("设备密钥已撤销或过期，请在 MoGrade 重新绑定。")
        if response.status_code != 200:
            raise OSError(f"MoGrade 返回 HTTP {response.status_code}")
        if response.json().get("revision") != digest:
            raise OSError("MoGrade 回传版本不匹配")
    except requests.RequestException as exc:
        raise OSError(f"MoGrade 网络异常（{type(exc).__name__}）") from None


def watch_sources(names):
    """按作业合并连续保存。慢请求和重试只阻塞对应的作业。"""
    from concurrent.futures import ThreadPoolExecutor
    states = dict.fromkeys(names, "等待首次上传")
    previous, due, inflight, sent, failures = {}, {}, {}, {}, {}
    print("MoGrade 正在监听", ", ".join(names), flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        while True:
            for hw in names:
                now = time.monotonic()
                try:
                    if hw in inflight:
                        future, digest, started = inflight[hw]
                        if not future.done():
                            continue
                        del inflight[hw]
                        future.result()
                        sent[hw] = digest
                        failures[hw] = 0
                        update_status(states, hw, f"已校验    {digest[:12]}  ·  {now-started:.1f} 秒", True)
                        print(hw, "已校验", digest[:12], flush=True)
                    # 先检查文件元数据，避免空闲时反复压缩。
                    stamp = []
                    for name in COURSES[hw]["files"]:
                        info = (ROOT / hw / name).lstat()
                        stamp.append((info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns))
                    if previous.get(hw) != stamp:
                        previous[hw] = stamp
                        due[hw] = now + 0.8
                        update_status(states, hw, "等待保存完成", True)
                    if hw not in due or now < due[hw]:
                        continue
                    raw = archive(hw)
                    digest = hashlib.sha256(raw).hexdigest()
                    del due[hw]
                    if sent.get(hw) == digest:
                        update_status(states, hw, "已校验    " + digest[:12], True)
                        continue
                    save(hw, raw)
                    update_status(states, hw, "正在上传  " + digest[:12], True)
                    inflight[hw] = (pool.submit(send_source, hw, raw), digest, now)
                except (OSError, ValueError, RuntimeError) as exc:
                    if due.get(hw, 0) > now:
                        continue
                    failures[hw] = failures.get(hw, 0) + 1
                    delay = min(60, 2 ** min(failures[hw], 6))
                    due[hw] = now + delay
                    update_status(states, hw, f"未同步，{delay} 秒后重试  {exc}", True)
                    print(hw, "未同步", exc, file=sys.stderr, flush=True)
            time.sleep(0.5)


def upload(hw, path, raw, backend):
    if backend == "mograde":
        return send_source(hw, raw)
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


def update_status(states, hw, message, mograde=False):
    states[hw] = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {message}"
    destination = "MoGrade" if mograde else "Google Drive"
    lines = [f"CMU10714 · 最近一次同步记录（本机 → {destination}）", ""]
    lines.extend(f"{key.upper()}  {value}" for key, value in states.items())
    lines.extend(["", "请在 Colab 中核对 12 位版本号。", "关闭监听后，这份记录会保留。"])
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ROOT, delete=False) as tmp:
            tmp.write("\n".join(lines) + "\n")
        os.replace(tmp.name, ROOT / ("MoGrade同步状态.txt" if mograde else "同步状态.txt"))
    except OSError:
        print("无法写入同步状态文件，请查看终端日志。", file=sys.stderr, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hw", nargs="?", choices=[*COURSES, "all"], default="all")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--watch", action="store_true", help="持续同步，按 Ctrl+C 停止")
    mode.add_argument("--push", action="store_true", help="上传一次并回读校验")
    parser.add_argument("--backend", choices=["ubuntu", "rclone", "mograde"], default="ubuntu")
    mode.add_argument("--bind", action="store_true", help="保存 MoGrade 上传专用密钥")
    args = parser.parse_args()
    if args.bind:
        try:
            return bind()
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
    names = [h for h in COURSES if (ROOT / h).is_dir()] if args.hw == "all" else [args.hw]
    if not names:
        parser.error("请先解压至少一份作业。")
    if args.watch and args.backend == "mograde":
        return watch_sources(names)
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
                    location = "MoGrade" if args.backend == "mograde" else f"Drive/{DEST}/{path.name}"
                    print(f"已校验 {location} · 版本 {version}", flush=True)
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
