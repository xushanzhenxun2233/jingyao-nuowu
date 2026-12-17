# 靖妖傩舞 · Android 安全清理工具（App + PC）

> 一个用 Root / adb 权限清理安卓设备垃圾的轻量工具：**靖妖傩舞**。
> 只清缓存、日志、回收站；**游戏目录与系统核心应用写死排除**。

<p align="center"><img src="docs/icon.png" width="120" alt="icon"></p>

## ✨ 特性

### 手机端（靖妖傩舞 App）
- **Material Design 3**：深/浅色主题跟随系统，圆角大卡片、胶囊按钮、MD3 对话框与消息条
- **强制壁纸取色（Material You）**：Android 12+ 读取系统 Monet 动态色（`system_accent*` / `system_neutral*`），配色随壁纸变化；Android 9–11 无动态取色接口，自动使用品牌青色方案
- **首次使用先授权**：首次启动进入引导页，说明用途与安全边界；授权 Root 成功后才进入主页并自动扫描
- **清理前可选、可看**：每个可清理目录是一张卡片，带复选框、类别、App、完整路径、大小和「这是干啥的」说明；清理确认框按类别逐条列出清什么、有什么用、几项、多大、预计释放多少
- **RAM 清理**：`am kill-all` + 释放页缓存，清理前后对比可用 RAM
- 包名 `com.wb.qingyu`，最低 Android 9（API 28）

### PC 端（adb）
- 开头显示 **Powered By 椰子味 · 靖妖傩舞 Android 专项清理工具**
- 纯 Python 3 标准库实现，**无第三方依赖**
- **自带 adb 与 Google USB 驱动**（`pc/adb/`、`pc/drivers/`），空白电脑也能直接运行；识别不到手机时运行 `pc/安装驱动.bat` 一键装驱动
- **内置 USB 调试教程**：启动时若无设备自动显示，交互中按 `t` 随时查看（连点版本号 7 次 → 开发者选项 → 开启 USB 调试）
- 支持 **普通模式（免 root）** 与 **Root 模式**（先检测 `su`，未授权会提示去 KernelSU/Magisk 给 Shell 授权）
- 自动扫描并列表，每个类别带 `[x]/[ ]` 勾选与说明；`d` 查看目录明细，`m` 清理 RAM，`r` 重扫
- **疑似广告弹窗风险 App 检查**（按 `x` 或 `--risk`）：逐个检查第三方应用的无障碍服务、悬浮窗权限、通知使用权、包名关键词（极速版 / WiFi / 天气 / 清理 / 赚钱 等）以及是否主流厂商应用，列出风险原因，可直接输入编号卸载
  - 作者本人的 App（`com.wb.qingyu`、`com.fenglunshi.clock`、`com.jinpengchuike.app`、`com.yanqijian.budgettracker`、`com.xiafengguan`、`com.yechahujian.app`）与游戏已白名单排除，不会误报
- 支持非交互参数，方便脚本化

## 🗂 清理范围与安全边界

| # | 类别 | 路径 | 普通模式 | Root 模式 | 说明 |
|---|------|------|:---:|:---:|------|
| 1 | 外部应用缓存 | `Android/data/*/cache` | ✅ | ✅ | App 外部缓存，删后首次打开会重建 |
| 2 | 应用内部缓存 | `/data/data/*/cache`、`code_cache` | ❌ | ✅ | 纯临时文件，不影响登录与聊天记录 |
| 3 | 应用日志 | `/data/data/*/files/{xlog,logs,log,antdlog,aloginstances,tlog_v9,sofire_tmp,crash,crashlogs}` | ❌ | ✅ | 诊断日志，不影响功能 |
| 4 | 商店安装包缓存 | `com.heytap.market/.../instantinstall`、`tbl_video_cache` | ✅ | ✅ | 商店下载的 APK 与视频缓存 |
| 5 | 系统日志 | `/data/persist_log`、`/data/oplus/psw/powermonitor_backup` | ❌ | ✅ | 系统日志与电池统计备份 |
| 6 | 回收站 | `/sdcard/.FileManagerRecycler`、`.SoundRecordRecycler` | ✅ | ✅ | 清空后不可恢复 |

**硬性保护：**
- 跳过游戏包名：`com.miHoYo.*`、`com.tencent.tmgp.*`、`com.netease.dwrg`
- 跳过 uid < 10000 的系统核心应用
- 只清空目录内容、保留目录本身；不执行 `pm clear`；不碰 `dalvik-cache`；不碰 `/data/oplus` 系统资源

## 📦 目录结构

```
.
├── app/                      # Android 端源码（无 Gradle，aapt2 + javac + d8 直接构建）
│   ├── AndroidManifest.xml
│   ├── build.sh              # 一键构建脚本
│   ├── gen_icons.py          # 由图标原图生成各密度 PNG / 自适应前景 / 单色图标
│   ├── res/
│   └── src/com/wb/qingyu/MainActivity.java
├── pc/
│   ├── qingyu_pc.py          # PC 版清理工具（清理 + 广告风险 App 检查）
│   ├── 启动-靖妖傩舞PC版.bat  # Windows 一键启动（自动探测 Python）
│   ├── 安装驱动.bat          # 一键安装自带 Google USB 驱动（需管理员）
│   ├── 使用教程.txt          # USB 调试教程与功能说明
│   ├── adb/                  # 自带 adb（adb.exe + DLL）
│   └── drivers/usb_driver/   # Google USB 驱动
├── releases/
│   └── 靖妖傩舞-v2.1.apk
└── docs/icon.png
```

## 🚀 使用

### 安装 App
```bash
adb install -r releases/靖妖傩舞-v2.1.apk
```
首次打开：在引导页点「授权 Root 并开始」，在 KernelSU / Magisk 管理器里允许「靖妖傩舞」即可。

### 构建 App（可选）
需要 JDK 17 + Android SDK（`platforms;android-34`、`build-tools;34.0.0`）：
```bash
export JAVA_HOME=/path/to/jdk17
export ANDROID_SDK_ROOT=/path/to/android-sdk
bash app/build.sh
```

### PC 版
```bash
python pc/qingyu_pc.py                              # 交互式，默认普通模式
python pc/qingyu_pc.py --mode root                  # 交互式 + Root 模式
python pc/qingyu_pc.py --mode root --clean 2,3,6 --yes    # 直接清指定类别
python pc/qingyu_pc.py --mode normal --clean all --yes    # 普通模式清全部可用类别
```
Windows 可直接双击 `pc/启动-靖妖傩舞PC版.bat`。设备需开启 USB 调试并授权本电脑。

**手机开启 USB 调试（第一次用）：**
1. 设置 → 关于手机 → 连续点击「版本号」7 次（小米/红米点「OS 版本」，vivo 点「软件版本号」）直到提示已处于开发者模式
2. 返回 设置 → 系统 / 更多设置 → 开发者选项 → 打开「USB 调试」（小米/红米再开「USB 安装」「USB 调试（安全设置）」）
3. 数据线连电脑 → 手机弹窗「允许 USB 调试吗？」→ 勾选「一律允许」→ 允许
4. 双击 `pc/启动-靖妖傩舞PC版.bat`；识别不到手机先运行 `pc/安装驱动.bat`

```bash
python pc/qingyu_pc.py --risk                      # 只检查疑似广告弹窗风险 App
python pc/qingyu_pc.py --uninstall 包名 --yes       # 卸载指定包名（谨慎）
```

## ⚠️ 免责声明
- 清理前请确认已勾选的类别与说明；回收站清空后不可恢复。
- 工具按「白名单目录 + 黑名单包名」执行，但仍建议先看扫描结果与明细。
- 使用 Root 权限带来的风险由使用者自行承担。

## 📄 License
[MIT](LICENSE)
