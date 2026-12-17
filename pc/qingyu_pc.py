#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
靖妖傩舞 · PC 版清理工具
通过 adb 连接安卓设备清理缓存 / 日志 / 回收站，支持「普通模式」与「Root 模式」。
只清理白名单目录内的内容（保留目录本身），不碰游戏目录与系统核心应用。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

GAME_SKIP = ("com.miHoYo.", "com.tencent.tmgp.", "com.netease.dwrg")

CATS = {
    1: ("外部应用缓存", "Android/data 下各 App 的 cache 目录，删掉后 App 首次打开会重建缓存，不影响数据。不含游戏。", "both"),
    2: ("应用内部缓存", "App 私有 cache / code_cache，纯临时文件，删掉不影响登录与聊天记录。跳过系统核心应用。", "root"),
    3: ("应用日志", "App 的 xlog / logs / crash 等诊断日志，只丢排查记录，不影响功能。", "root"),
    4: ("商店安装包缓存", "软件商店下载的 APK 安装包与视频缓存，删掉后商店需要时会重新下载。", "both"),
    5: ("系统日志", "系统持久化日志与电池统计备份，删掉后电池历史统计会重置。", "root"),
    6: ("回收站", "文件管理器与录音机的回收站目录，清空后里面的已删文件无法恢复。", "both"),
}

SCAN_SCRIPT = r'''
echo "UID:$(id -u)"
for d in /sdcard/Android/data/*/cache; do
  [ -d "$d" ] || continue
  case "$d" in *com.miHoYo.*|*com.tencent.tmgp.*|*com.netease.dwrg*) continue;; esac
  s=$(du -sk "$d" 2>/dev/null | cut -f1); [ -n "$s" ] && echo "1|D|$s|$d"
done
for d in /data/data/*/cache /data/data/*/code_cache; do
  [ -d "$d" ] || continue
  u=$(stat -c %u "$d" 2>/dev/null); [ -z "$u" ] && continue; [ "$u" -lt 10000 ] && continue
  s=$(du -sk "$d" 2>/dev/null | cut -f1); [ -n "$s" ] && echo "2|D|$s|$d"
done
for d in $(find /data/data -maxdepth 3 -type d \( -name xlog -o -name logs -o -name log -o -name antdlog -o -name aloginstances -o -name tlog_v9 -o -name sofire_tmp -o -name crash -o -name crashlogs \) 2>/dev/null); do
  s=$(du -sk "$d" 2>/dev/null | cut -f1); [ -n "$s" ] && echo "3|D|$s|$d"
done
for d in /sdcard/Android/data/com.heytap.market/files/pkg/instantinstall /sdcard/Android/data/com.heytap.market/files/tbl_video_cache; do
  [ -d "$d" ] || continue
  s=$(du -sk "$d" 2>/dev/null | cut -f1); [ -n "$s" ] && echo "4|D|$s|$d"
done
for d in /data/persist_log /data/oplus/psw/powermonitor_backup; do
  [ -d "$d" ] || continue
  s=$(du -sk "$d" 2>/dev/null | cut -f1); [ -n "$s" ] && echo "5|D|$s|$d"
done
for d in /sdcard/.FileManagerRecycler /sdcard/.SoundRecordRecycler; do
  [ -d "$d" ] || continue
  s=$(du -sk "$d" 2>/dev/null | cut -f1); [ -n "$s" ] && echo "6|D|$s|$d"
done
echo "SCAN_DONE"
'''


def find_adb():
    """系统里可能装了多个 adb（例如 System32 里那个老版本无法启动 daemon）。
    依次用 `adb devices` 实测，优先选能列出设备的那个。"""
    cands = []
    env = os.environ.get("ADB_PATH")
    if env:
        cands.append(env)
    cands += [r"C:/Android/adb.exe", r"C:/Android/adb"]
    w = shutil.which("adb") or shutil.which("adb.exe")
    if w:
        cands.append(w)
    cands += [
        r"C:/platform-tools/adb.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"),
        os.path.expandvars(r"%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe"),
    ]
    seen = set()
    fallback = None
    for c in cands:
        if not c or c.lower() in seen or not os.path.exists(c):
            continue
        seen.add(c.lower())
        try:
            pr = subprocess.run([c, "devices"], capture_output=True, timeout=20)
            out = pr.stdout.decode("utf-8", "replace")
            if "List of devices attached" in out:
                if "\tdevice" in out:
                    return c
                if fallback is None:
                    fallback = c
        except Exception:
            pass
    if fallback:
        return fallback
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


ADB = find_adb()


def adb(args, timeout=90, binary=False):
    if not ADB:
        raise RuntimeError("找不到 adb，请安装 platform-tools 或把 adb 加入 PATH")
    p = subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    out = p.stdout if binary else p.stdout.decode("utf-8", "replace")
    err = "" if binary else p.stderr.decode("utf-8", "replace")
    return p.returncode, out, err


def fmt(kb):
    kb = float(kb)
    if kb >= 1048576:
        return "%.2f GB" % (kb / 1048576.0)
    if kb >= 1024:
        return "%.1f MB" % (kb / 1024.0)
    return "%d KB" % kb


def list_devices():
    code, out, _ = adb(["devices"])
    devs = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            devs.append(parts[0])
    return devs


def pick_device(arg=None):
    devs = list_devices()
    if not devs:
        print("未发现已连接的设备，请打开 USB 调试并授权本电脑。")
        print("当前使用的 adb：%s" % (ADB or "未找到"))
        print("排查：1) 手机是否弹出「允许 USB 调试」并点了允许；2) 换根数据线或重插；3) 命令行执行 adb devices 看状态是否为 device")
        sys.exit(1)
    if arg and arg in devs:
        return arg
    if len(devs) == 1:
        return devs[0]
    print("发现多台设备：")
    for i, d in enumerate(devs, 1):
        print("  %d) %s" % (i, d))
    s = input("选择设备编号: ").strip()
    try:
        return devs[int(s) - 1]
    except Exception:
        print("输入无效")
        sys.exit(1)


def run_script(dev, script, root):
    path = "/data/local/tmp/qy_task.sh"
    fd, tmp = tempfile.mkstemp(suffix=".sh")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write("#!/system/bin/sh\n" + script)
    try:
        adb(["-s", dev, "push", tmp, path])
        if root:
            code, out, err = adb(["-s", dev, "shell", "su -c 'sh " + path + "'"])
        else:
            code, out, err = adb(["-s", dev, "shell", "sh " + path])
        return out + (("\n" + err) if err.strip() else "")
    finally:
        try:
            adb(["-s", dev, "shell", "rm -f " + path], timeout=15)
        except Exception:
            pass
        try:
            os.unlink(tmp)
        except Exception:
            pass


def check_root(dev):
    try:
        code, out, _ = adb(["-s", dev, "shell", "su -c id -u"], timeout=20)
        return "0" in out.strip().splitlines()[-1:] or out.strip().endswith("0")
    except Exception:
        return False


def mem_available(dev):
    try:
        _, out, _ = adb(["-s", dev, "shell", "grep MemAvailable /proc/meminfo"])
        m = re.search(r"(\d+)", out)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def free_kb(dev):
    try:
        _, out, _ = adb(["-s", dev, "shell", "df -k /data"])
        lines = [l for l in out.splitlines() if l.strip()]
        if len(lines) >= 2:
            cols = lines[-1].split()
            return int(cols[3])
    except Exception:
        pass
    return None


def scan(dev, root):
    out = run_script(dev, SCAN_SCRIPT, root)
    items = []
    for line in out.splitlines():
        line = line.strip()
        if not line or line.startswith("UID:") or line == "SCAN_DONE":
            continue
        p = line.split("|", 3)
        if len(p) < 4:
            continue
        try:
            cat = int(p[0])
            kb = int(p[2])
            if kb >= 1:
                items.append({"cat": cat, "dir": p[1] == "D", "kb": kb, "path": p[3]})
        except ValueError:
            continue
    return items


def app_of(path):
    segs = path.split("/")
    for i, s in enumerate(segs):
        if s == "data" and i + 2 < len(segs) and segs[i + 1] == "data":
            return segs[i + 2]
        if s == "Android" and i + 3 < len(segs) and segs[i + 1] == "data":
            return segs[i + 2]
    return segs[-1] if segs else path


def do_clean(dev, items, root):
    sb = []
    for it in items:
        q = "'" + it["path"].replace("'", "'\\''") + "'"
        if it["dir"]:
            sb.append("rm -rf %s/* %s/.[!.]* %s/..?* 2>/dev/null" % (q, q, q))
        else:
            sb.append("rm -f %s 2>/dev/null" % q)
    sb.append("echo CLEAN_DONE")
    out = run_script(dev, "\n".join(sb) + "\n", root)
    return "CLEAN_DONE" in out


def clean_ram(dev, root):
    before = mem_available(dev)
    script = "am kill-all 2>/dev/null\n"
    if root:
        script += "sync\necho 3 > /proc/sys/vm/drop_caches 2>/dev/null\n"
    run_script(dev, script, root)
    after = mem_available(dev)
    if before and after:
        print("可用 RAM：%d MB → %d MB（+%d MB）" % (before // 1024, after // 1024, (after - before) // 1024))
    else:
        print("已执行 RAM 清理")


def print_table(items, selected, root, detail=False):
    print()
    print("=" * 72)
    for cat in sorted(CATS):
        name, desc, avail = CATS[cat]
        group = [i for i in items if i["cat"] == cat]
        total = sum(i["kb"] for i in group)
        if avail == "root" and not root:
            mark = "—"
            note = "（需 Root 模式）"
        else:
            mark = "x" if cat in selected else " "
            note = ""
        print("[%s] %d. %-10s %10s  %s%s" % (mark, cat, name, fmt(total), desc, note))
        if detail:
            for it in sorted(group, key=lambda x: -x["kb"]):
                print("        %10s  %s  (%s)" % (fmt(it["kb"]), it["path"], app_of(it["path"])))
    print("-" * 72)
    total_sel = sum(i["kb"] for i in items if i["cat"] in selected)
    n_sel = len([i for i in items if i["cat"] in selected])
    print("可清理 ROM 合计：%s    已选：%d 项 / %s" % (fmt(sum(i["kb"] for i in items)), n_sel, fmt(total_sel)))
    print("=" * 72)


def interactive(dev, root):
    items = []
    selected = set()

    def rescan():
        nonlocal items, selected
        print("\n正在扫描，请稍候…")
        items = scan(dev, root)
        avail = [c for c in CATS if CATS[c][2] == "both" or root]
        selected = set(c for c in avail if any(i["cat"] == c for i in items))
        print("扫描完成，共找到 %d 个目录，合计 %s" % (len(items), fmt(sum(i["kb"] for i in items))))

    rescan()
    print_table(items, selected, root)
    while True:
        print("\n操作：编号=切换该类勾选 | a=全选 | n=全不选 | d=看明细 | m=RAM 清理 | r=重新扫描 | q=退出")
        s = input("输入后回车（直接回车=开始清理已勾选项）：").strip().lower()
        if s == "":
            sel_items = [i for i in items if i["cat"] in selected]
            if not sel_items:
                print("没有勾选任何项。")
                continue
            print("\n即将清理以下类别：")
            for c in sorted(selected):
                g = [i for i in sel_items if i["cat"] == c]
                if g:
                    print("  · %s（%d 项，%s）：%s" % (CATS[c][0], len(g), fmt(sum(i["kb"] for i in g)), CATS[c][1]))
            if input("\n确认清理？(y/N): ").strip().lower() != "y":
                print("已取消。")
                continue
            before = free_kb(dev)
            ok = do_clean(dev, sel_items, root)
            after = free_kb(dev)
            print("清理完成。" if ok else "清理执行异常，请检查权限。")
            if before and after:
                print("设备可用 ROM：%s → %s（+%s）" % (fmt(before), fmt(after), fmt(max(0, after - before))))
            rescan()
            print_table(items, selected, root)
        elif s == "a":
            selected = set(c for c in CATS if CATS[c][2] == "both" or root)
            print_table(items, selected, root)
        elif s == "n":
            selected = set()
            print_table(items, selected, root)
        elif s == "d":
            print_table(items, selected, root, detail=True)
        elif s == "r":
            rescan()
            print_table(items, selected, root)
        elif s == "m":
            clean_ram(dev, root)
        elif s == "q":
            break
        elif s.isdigit() and int(s) in CATS:
            c = int(s)
            if CATS[c][2] == "root" and not root:
                print("该类别需要 Root 模式。")
                continue
            if c in selected:
                selected.discard(c)
            else:
                selected.add(c)
            print_table(items, selected, root)
        else:
            print("无法识别的输入。")


def main():
    args = sys.argv[1:]
    mode = "normal"
    clean = None
    dev_arg = None
    detail = False
    yes = False
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--mode", "-m") and i + 1 < len(args):
            mode = args[i + 1]
            i += 2
        elif a == "--clean":
            clean = args[i + 1]
            i += 2
        elif a in ("--device", "-d"):
            dev_arg = args[i + 1]
            i += 2
        elif a == "--detail":
            detail = True
            i += 1
        elif a == "--yes":
            yes = True
            i += 1
        elif a in ("-h", "--help"):
            print(__doc__)
            print("用法：")
            print("  python qingyu_pc.py                     交互式")
            print("  python qingyu_pc.py --mode root         交互式 + Root 模式")
            print("  python qingyu_pc.py --mode root --clean 2,3,6 --yes   直接清理指定类别")
            print("  python qingyu_pc.py --mode normal --clean all --yes   普通模式清理全部可用类别")
            return
        else:
            print("未知参数：" + a)
            return
    if not ADB:
        print("找不到 adb，请安装 platform-tools 并把 adb 加入 PATH。")
        sys.exit(1)
    dev = pick_device(dev_arg)
    root = False
    if mode == "root":
        root = check_root(dev)
        if not root:
            print("Root 模式不可用：su 未授权。请在手机上的 KernelSU / Magisk 管理器里给 Shell 授权后重试。")
            sys.exit(1)
    elif mode != "normal":
        print("--mode 只能是 normal 或 root")
        sys.exit(1)
    print("设备：%s    模式：%s    ADB：%s" % (dev, "Root 模式" if root else "普通模式（免 root，仅外部存储与商店缓存）", ADB))
    if clean is not None:
        items = scan(dev, root)
        avail = set(c for c in CATS if CATS[c][2] == "both" or root)
        if clean == "all":
            cats = avail
        else:
            try:
                cats = set(int(x) for x in clean.split(",")) & avail
            except ValueError:
                print("--clean 参数格式应为 all 或 2,3,6")
                sys.exit(1)
        sel_items = [i for i in items if i["cat"] in cats]
        if not sel_items:
            print("所选类别没有可清理项。")
            return
        print_table(items, set(cats), root, detail=detail)
        if not yes and input("确认清理以上类别？(y/N): ").strip().lower() != "y":
            print("已取消。")
            return
        before = free_kb(dev)
        ok = do_clean(dev, sel_items, root)
        after = free_kb(dev)
        print("清理完成。" if ok else "清理执行异常，请检查权限。")
        if before and after:
            print("设备可用 ROM：%s → %s（+%s）" % (fmt(before), fmt(after), fmt(max(0, after - before))))
        return
    interactive(dev, root)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n已退出。")
