#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Powered By 椰子味
靖妖傩舞 Android 专项清理工具（PC 版）

通过 adb 连接安卓设备清理缓存 / 日志 / 回收站，支持「普通模式」与「Root 模式」。
只清理白名单目录内的内容（保留目录本身），不碰游戏目录与系统核心应用。
额外提供：疑似广告弹窗风险 App 检查（无障碍 / 悬浮窗 / 通知使用权 / 关键词 / 不常见应用），可一键卸载。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

APP_OWNER = "椰子味"
APP_TITLE = "靖妖傩舞 Android 专项清理工具"

GAME_SKIP = ("com.miHoYo.", "com.tencent.tmgp.", "com.netease.dwrg")

# 作者（椰子味）自己的 App 白名单：https://github.com/xushanzhenxun2233
USER_WHITELIST = (
    "com.wb.qingyu",              # 靖妖傩舞
    "com.fenglunshi.clock",       # 风轮时
    "com.jinpengchuike.app",      # 厨房计时器 KitchenTimer
    "com.yanqijian.budgettracker",  # 超级魈的记账工具
    "com.xiafengguan",            # 遐风观（天气）
    "com.yechahujian.app",        # 夜叉护笺
)

# 常见正规厂商 / 流行应用前缀：不在其中的第三方应用会被标为「不常见」
KNOWN_PREFIXES = (
    "com.tencent.", "com.eg.android.alipaygphone", "com.alipay.", "com.ant.",
    "com.taobao.", "com.tmall.", "com.aliyun.", "com.alibaba.", "com.aliuser.",
    "com.xunmeng.", "com.achievo.vipshop", "com.jingdong.", "com.suning.",
    "com.dangdang.", "com.kaola.", "com.taobao.idlefish", "com.zhuanzhuan.",
    "com.baidu.", "com.quark.", "com.UCMobile", "com.ucmobile.",
    "com.ss.android.", "com.bytedance.", "com.luna.", "com.phoenix.read",
    "com.tiktok.", "com.zhiliaoapp.", "com.smile.gifmaker", "com.kuaishou.",
    "com.xingin.", "com.sina.", "com.immomo.", "com.zhihu.", "com.douban.",
    "com.bilibili.", "tv.danmaku.", "com.qiyi.", "com.youku.", "com.mgtv.",
    "com.hunantv.", "com.netease.", "com.sankuai.", "com.meituan.",
    "com.didiglobal.", "com.autonavi.", "com.job.", "com.zhipin.",
    "com.unionpay.", "com.icbc.", "com.chinamworld.", "com.ccb.",
    "com.bankcomm.", "com.cmbchina.", "com.spdb.", "com.pingan.",
    "com.google.", "com.android.", "com.microsoft.", "com.spotify.",
    "com.netflix.", "com.amazon.", "com.facebook.", "com.instagram.",
    "com.whatsapp.", "com.twitter.", "org.telegram.", "com.discord.",
    "com.adobe.", "com.dropbox.", "com.evernote.", "com.trello.",
    "com.slack.", "com.linkedin.", "com.pinterest.", "com.reddit.",
    "com.snapchat.", "com.imo.android.", "com.uber.", "com.airbnb.",
    "com.booking.", "com.paypal.", "com.ebay.", "com.walmart.",
    "com.huawei.", "com.hihonor.", "com.mi.", "com.xiaomi.", "com.miui.",
    "com.oppo.", "com.heytap.", "com.coloros.", "com.oplus.", "com.vivo.",
    "com.bbk.", "com.mediatek.", "com.qualcomm.", "com.qti.", "com.samsung.",
    "com.sec.", "com.sony.", "com.motorola.", "com.lenovo.", "com.zte.",
    "com.meizu.", "com.smartisan.", "com.iflytek.", "com.wps.", "cn.wps.",
    "com.kingsoft.", "com.qihoo.", "com.360.", "com.sohu.", "com.cctv.",
    "com.people.", "com.xinhua.", "com.apple.", "com.tencent.mtt",
    "com.larus.", "com.coolapk.", "com.youdao.", "com.mojang.", "app.landrop.",
)

# 包名里出现这些词，大概率是「极速版 / WiFi / 天气 / 清理 / 赚钱」类应用
RISK_WORDS = (
    "jisu", "speed", "lite", "wifi", "wi-fi", "wlan", "weather", "tianqi",
    "qingli", "clean", "boost", "jiasu", "zhushou", "dashi", "mianfei",
    "free", "zhuanqian", "hongbao", "fuli", "coupon", "shengqian",
    "xiaoshuo", "novel", "shipin", "liulanqi", "shurufa", "bizhi",
    "suoping", "laidian", "lingsheng", "duanxin", "kuaikan", "jibu",
    "wannianli", "rili",
)

# 少量常见包名的中文显示名（方便识别；不认识的直接显示包名）
APP_NAMES = {
    "com.phoenix.read": "番茄免费小说",
    "com.tiktok.lite.go": "TikTok Lite",
    "com.ss.android.article.lite": "今日头条极速版",
    "com.ss.android.article.news": "今日头条",
    "com.ss.android.ugc.aweme": "抖音",
    "com.ss.android.ugc.aweme.lite": "抖音极速版",
    "com.smile.gifmaker": "快手",
    "com.kuaishou.nebula": "快手极速版",
    "com.xunmeng.pinduoduo": "拼多多",
    "com.taobao.taobao": "淘宝",
    "com.tencent.mm": "微信",
    "com.tencent.mobileqq": "QQ",
    "com.eg.android.alipaygphone": "支付宝",
    "com.baidu.searchbox": "百度",
    "com.baidu.searchbox.lite": "百度极速版",
    "com.quark.browser": "夸克",
    "com.UCMobile": "UC浏览器",
    "com.tencent.mtt": "QQ浏览器",
    "com.xiafengguan": "遐风观（我的天气 App）",
    "com.fenglunshi.clock": "风轮时（我的时钟 App）",
    "com.wb.qingyu": "靖妖傩舞（本工具）",
}

TUTORIAL = """
======================== 手机开启 USB 调试教程 ========================
1. 打开手机「设置」→「关于手机」
   （小米/红米在「我的设备 → 全部参数与信息」，OPPO/一加/真我在「关于本机」）。
2. 连续点击「版本号」7 次
   （小米/红米点「OS 版本」，vivo 点「软件版本号」，华为/荣耀点「版本号」），
   直到屏幕提示「您已处于开发者模式 / 无需进行更多操作」。
3. 返回「设置」→「系统 / 更多设置 / 其他设置」→ 进入「开发者选项」。
4. 打开「USB 调试」。
   · 小米/红米：再打开「USB 安装」和「USB 调试（安全设置）」
   · OPPO/一加/真我：部分系统还需打开「禁止权限监控」
   · 华为/荣耀：打开「仅充电时允许 ADB 调试」（如有）
5. 用数据线把手机连到电脑（必须是能传数据的线，不是充电线），
   手机弹出「允许 USB 调试吗？」→ 勾选「一律允许」→ 点「允许」。
   （没弹窗：拔插一次数据线，或开发者选项里点「撤销 USB 调试授权」后重插。）
6. 回到电脑，双击「启动-靖妖傩舞PC版.bat」即可。

提示：电脑识别不到手机时，先运行本目录的「安装驱动.bat」（需管理员权限），
      再换一根数据线或换一个 USB 口重试。
======================================================================
"""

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

# 广告弹窗风险 App 扫描脚本：逐个第三方应用读取权限 / 悬浮窗状态 / 安装时间
RISK_SCRIPT = r'''
echo "ACCESS|$(settings get secure enabled_accessibility_services 2>/dev/null)"
echo "NOTIF|$(settings get secure enabled_notification_listeners 2>/dev/null)"
for p in $(pm list packages -3 2>/dev/null | sed 's/^package://'); do
  d=$(dumpsys package "$p" 2>/dev/null)
  v=$(printf '%s\n' "$d" | grep -m1 'versionName=' | sed 's/.*versionName=//' | tr -d '\r')
  fi=$(printf '%s\n' "$d" | grep -m1 'firstInstallTime=' | sed 's/.*firstInstallTime=//' | tr -d '\r')
  ins=$(printf '%s\n' "$d" | grep -m1 'installerPackageName=' | sed 's/.*installerPackageName=//' | tr -d '\r')
  rp=$(printf '%s\n' "$d" | awk '/requested permissions:/{f=1;next} f&&/^    [a-z]/{f=0} f{print}' | tr -d ' \r')
  sw=$(printf '%s\n' "$rp" | grep -c 'SYSTEM_ALERT_WINDOW$')
  ab=$(printf '%s\n' "$rp" | grep -c 'BIND_ACCESSIBILITY_SERVICE$')
  qa=$(printf '%s\n' "$rp" | grep -c 'QUERY_ALL_PACKAGES$')
  ip=$(printf '%s\n' "$rp" | grep -c 'REQUEST_INSTALL_PACKAGES$')
  rb=$(printf '%s\n' "$rp" | grep -c 'RECEIVE_BOOT_COMPLETED$')
  ao=$(appops get "$p" SYSTEM_ALERT_WINDOW 2>/dev/null | head -1 | tr -d '\r')
  echo "APP|$p|$v|$fi|$ins|$sw|$ab|$qa|$ip|$rb|$ao"
done
echo "RISK_DONE"
'''


def script_dir():
    return os.path.dirname(os.path.abspath(__file__))


def find_adb():
    """系统里可能装了多个 adb（例如 System32 里那个老版本无法启动 daemon）。
    优先使用本目录自带的 adb，其次逐个用 `adb devices` 实测，选能列出设备的那个。"""
    cands = []
    env = os.environ.get("ADB_PATH")
    if env:
        cands.append(env)
    bundled = os.path.join(script_dir(), "adb", "adb.exe")
    cands += [bundled, os.path.join(script_dir(), "adb", "adb")]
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
            pr = subprocess.run([c, "devices"], capture_output=True, timeout=20, stdin=subprocess.DEVNULL)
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


def banner():
    print("=" * 72)
    print("  Powered By %s" % APP_OWNER)
    print("  %s" % APP_TITLE)
    print("=" * 72)


def adb(args, timeout=90, binary=False):
    if not ADB:
        raise RuntimeError("找不到 adb，请安装 platform-tools 或把 adb 加入 PATH")
    p = subprocess.run([ADB] + args, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL)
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
        print(TUTORIAL)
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
            code, out, err = adb(["-s", dev, "shell", "su -c 'sh " + path + "'"], timeout=300)
        else:
            code, out, err = adb(["-s", dev, "shell", "sh " + path], timeout=300)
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


# ----------------------------- 广告弹窗风险 App 检查 -----------------------------

def is_protected(pkg):
    """游戏与作者自己的 App 永远不列入风险名单。"""
    for pre in GAME_SKIP:
        if pkg.startswith(pre):
            return True
    for w in USER_WHITELIST:
        if pkg == w or pkg.startswith(w + "."):
            return True
    return False


def is_known(pkg):
    for pre in KNOWN_PREFIXES:
        if pkg.startswith(pre):
            return True
    return False


def parse_pkg_list(s):
    s = (s or "").strip()
    if not s or s == "null":
        return set()
    out = set()
    for part in s.split(":"):
        part = part.strip()
        if not part:
            continue
        out.add(part.split("/")[0])
    return out


def risk_words_hit(pkg):
    low = pkg.lower()
    hits = []
    for w in RISK_WORDS:
        if w in low:
            hits.append(w)
    return hits


def scan_risk(dev):
    """扫描第三方应用，返回 (风险列表, 全部第三方数量)。"""
    code, out, _ = adb(["-s", dev, "shell", "pm list packages -3 | wc -l"], timeout=30)
    try:
        total_third = int(out.strip().splitlines()[-1])
    except Exception:
        total_third = 0
    print("正在检查 %d 个第三方应用（逐个读取权限与悬浮窗状态），约需 %d 秒…" % (total_third, max(3, total_third * 1 // 2)))
    out = run_script(dev, RISK_SCRIPT, False)
    a11y = set()
    notif = set()
    apps = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("ACCESS|"):
            a11y = parse_pkg_list(line[7:])
        elif line.startswith("NOTIF|"):
            notif = parse_pkg_list(line[6:])
        elif line.startswith("APP|"):
            p = line.split("|")
            if len(p) < 11:
                continue
            pkg = p[1]
            try:
                sw = int(p[5]) > 0
                ab = int(p[6]) > 0
                qa = int(p[7]) > 0
                ip = int(p[8]) > 0
                rb = int(p[9]) > 0
            except ValueError:
                continue
            ao = p[10].strip().lower()
            overlay_on = ao.endswith(": allow")
            apps.append({
                "pkg": pkg,
                "ver": p[2],
                "inst": p[3],
                "installer": p[4],
                "sw_req": sw,
                "ab_req": ab,
                "qa_req": qa,
                "ip_req": ip,
                "rb_req": rb,
                "overlay_on": overlay_on,
                "a11y_on": pkg in a11y,
                "notif_on": pkg in notif,
            })
    risks = []
    for a in apps:
        pkg = a["pkg"]
        if is_protected(pkg):
            continue
        reasons = []
        score = 0
        sensitive = False
        if a["a11y_on"]:
            score += 5
            sensitive = True
            reasons.append("已开启无障碍服务（可在任意界面弹广告 / 自动点击）")
        elif a["ab_req"]:
            score += 1
            reasons.append("申请了无障碍权限")
        if a["overlay_on"]:
            score += 4
            sensitive = True
            reasons.append("已开启悬浮窗权限（可在其他应用上层显示悬浮广告）")
        elif a["sw_req"]:
            score += 1
            reasons.append("申请了悬浮窗权限")
        if a["notif_on"]:
            score += 3
            sensitive = True
            reasons.append("开启了通知使用权（可读取通知栏、推送广告）")
        kws = risk_words_hit(pkg)
        known = is_known(pkg)
        if kws:
            score += 2
            reasons.append("包名含疑似广告关键词：%s" % "/".join(kws[:3]))
        if not known:
            score += 2
            reasons.append("非主流厂商应用（不常见）")
        if a["ip_req"]:
            reasons.append("申请安装未知应用权限（可诱导安装其他 App）")
        if a["qa_req"]:
            reasons.append("申请读取全部应用列表权限")
        if a["rb_req"]:
            reasons.append("开机自启")
        # 判定规则：
        #  · 已开启无障碍 / 悬浮窗 / 通知使用权 → 必报
        #  · 主流正规应用：只有开启敏感权限或命中关键词才报
        #  · 不常见应用：命中关键词，或申请了悬浮窗 / 无障碍权限就报
        if known:
            flagged = sensitive or bool(kws)
        else:
            flagged = sensitive or bool(kws) or a["sw_req"] or a["ab_req"]
        if not flagged:
            continue
        a["score"] = score
        a["reasons"] = reasons
        a["level"] = "高危" if score >= 6 else ("中风险" if score >= 3 else "低风险")
        risks.append(a)
    risks.sort(key=lambda x: (-x["score"], x["pkg"]))
    return risks, len(apps)


def show_risks(risks, total):
    print()
    print("=" * 72)
    print("广告弹窗风险 App 检查：共检查 %d 个第三方应用，发现 %d 个疑似风险应用" % (total, len(risks)))
    print("（游戏与作者本人的 App 已白名单排除；判断依据：无障碍 / 悬浮窗 / 通知使用权 / 关键词 / 不常见）")
    print("=" * 72)
    if not risks:
        print("未发现疑似广告弹窗风险的应用。")
        print("=" * 72)
        return
    for i, a in enumerate(risks, 1):
        name = APP_NAMES.get(a["pkg"], a["pkg"])
        print("[%d] %s  【%s · 评分 %d】" % (i, name, a["level"], a["score"]))
        print("     包名：%s   版本：%s" % (a["pkg"], a["ver"] or "未知"))
        if a["inst"]:
            print("     安装时间：%s%s" % (a["inst"], ("   来源：" + a["installer"]) if a["installer"] else ""))
        for r in a["reasons"]:
            print("     · %s" % r)
    print("=" * 72)


def safe_pkg(pkg):
    return bool(re.match(r"^[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+$", pkg or ""))


def uninstall_app(dev, pkg, root):
    if not safe_pkg(pkg):
        return False, "包名不合法"
    code, out, err = adb(["-s", dev, "shell", "pm uninstall --user 0 " + pkg], timeout=60)
    msg = (out + " " + err).strip()
    if "Success" in msg:
        return True, "已卸载"
    if root:
        code, out, err = adb(["-s", dev, "shell", "su -c 'pm uninstall " + pkg + "'"], timeout=60)
        msg = (out + " " + err).strip()
        if "Success" in msg:
            return True, "已卸载（Root）"
    return False, msg or "卸载失败"


def risk_menu(dev, root):
    risks, total = scan_risk(dev)
    show_risks(risks, total)
    if not risks:
        return
    while True:
        s = input("\n输入要卸载的应用编号（如 1,3，多个用逗号；直接回车返回）：").strip()
        if not s:
            return
        idxs = []
        ok = True
        for part in s.replace("，", ",").split(","):
            part = part.strip()
            if not part:
                continue
            if not part.isdigit() or not (1 <= int(part) <= len(risks)):
                ok = False
                break
            idxs.append(int(part) - 1)
        if not ok or not idxs:
            print("输入无效，请输入列表中的编号。")
            continue
        idxs = sorted(set(idxs))
        print("\n即将卸载以下应用（应用及其数据会被删除，无法恢复）：")
        for k in idxs:
            a = risks[k]
            print("  · %s（%s）  风险：%s" % (APP_NAMES.get(a["pkg"], a["pkg"]), a["pkg"], "；".join(a["reasons"])))
        if input("\n确认卸载？(y/N): ").strip().lower() != "y":
            print("已取消。")
            continue
        for k in idxs:
            a = risks[k]
            ok2, msg = uninstall_app(dev, a["pkg"], root)
            print("  %s %s：%s" % ("✓" if ok2 else "✗", a["pkg"], msg))
        print("\n卸载结束。")
        risks, total = scan_risk(dev)
        show_risks(risks, total)
        if not risks:
            return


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
        print("\n操作：编号=切换该类勾选 | a=全选 | n=全不选 | d=看明细 | m=RAM 清理 | x=广告风险App检查 | t=USB调试教程 | r=重新扫描 | q=退出")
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
        elif s == "x":
            risk_menu(dev, root)
            print_table(items, selected, root)
        elif s == "t":
            print(TUTORIAL)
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
    do_risk = False
    uninstall = None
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
        elif a == "--risk":
            do_risk = True
            i += 1
        elif a == "--uninstall":
            uninstall = args[i + 1]
            i += 2
        elif a in ("-h", "--help"):
            banner()
            print(__doc__)
            print("用法：")
            print("  python qingyu_pc.py                     交互式")
            print("  python qingyu_pc.py --mode root         交互式 + Root 模式")
            print("  python qingyu_pc.py --mode root --clean 2,3,6 --yes   直接清理指定类别")
            print("  python qingyu_pc.py --mode normal --clean all --yes   普通模式清理全部可用类别")
            print("  python qingyu_pc.py --risk              只检查疑似广告弹窗风险 App")
            print("  python qingyu_pc.py --uninstall a.b,c.d --yes  卸载指定包名（谨慎）")
            return
        else:
            print("未知参数：" + a)
            return
    banner()
    if not ADB:
        print("找不到 adb：请确认本目录下的 adb\\adb.exe 存在，或安装 platform-tools 并把 adb 加入 PATH。")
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
    if uninstall is not None:
        pkgs = [x.strip() for x in uninstall.split(",") if x.strip()]
        for pkg in pkgs:
            if is_protected(pkg):
                print("跳过（白名单保护）：" + pkg)
                continue
            if not yes and input("确认卸载 %s？(y/N): " % pkg).strip().lower() != "y":
                print("已取消：" + pkg)
                continue
            ok2, msg = uninstall_app(dev, pkg, root)
            print("  %s %s：%s" % ("✓" if ok2 else "✗", pkg, msg))
        return
    if do_risk:
        risks, total = scan_risk(dev)
        show_risks(risks, total)
        return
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
