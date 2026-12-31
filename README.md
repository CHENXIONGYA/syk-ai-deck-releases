**简体中文** | [English](README.en.md)

# SYK AI Deck 官方发行版（Releases）

本仓库用于发布 **SYK AI Deck** 官方桌面端安装包、T113 Tina Linux 系统镜像与 QMK 协处理器固件。

- **官方购买链接**：[SYK 淘宝官方店铺](https://shop379444643.taobao.com/category.htm?spm=a21n57.shop_search.0.0.23b775b7kqXF2y)
- **最新版本下载**：https://github.com/CHENXIONGYA/syk-ai-deck-releases/releases/latest
- **软件自动更新源 API**：`https://api.github.com/repos/CHENXIONGYA/syk-ai-deck-releases/releases/latest`
- **Wi-Fi 配网与小智 AI 使用指南**：[查看图文教程（Wi-Fi 配网 / Wi-Fi 状态按键 / 小智 AI）](docs/WIFI_XIAOZHI_GUIDE.md)
- **Stream Deck 插件加载指南**：[查看图文教程（复制插件到 Plugins 目录）](docs/PLUGINS_GUIDE.md)

---

## 核心特性与设备能力

### 支持的硬件型号
| 型号 | 屏幕与交互配置 | 特色 |
| --- | --- | --- |
| **SYK MK10** | 5×2 可视按键屏 + 右侧 240×296 展示副屏 | 副屏支持拖放插件、图片、GIF 与 MP4 硬件解码视频 |
| **SYK MK20** | 5×4 可视按键屏 + 顶部 428×142 宽屏信息条 + 2 个按压旋钮 | 支持旋钮调节与「旋钮堆栈」按压切换多动作 |
| **SYK SK18** | 6×3 大尺寸 158×158 可视按键屏（720×1280 MIPI 高清屏） | 高清大图标显示与流畅动效 |

### 主要功能亮点
- **全平台桌面端支持**：原生支持 **Windows / macOS / Linux**，免驱 USB 即插即用。
- **Wi-Fi 无线连接 & 一机控多电脑（Wireless KVM）**：支持局域网自动发现与 Wi-Fi 无线直连（插入 USB 时自动优先切换）；内置「切换主机」功能，可一键在多台电脑间无缝切换控制权与页面，支持配对码局域网安全保护。
- **兼容 Stream Deck 插件生态**：原生支持主流 **Stream Deck 第三方插件（`.streamDeckPlugin` / `.sdPlugin`）**，兼容按键、旋钮、信息条及属性配置面板（Property Inspector），支持一键导入与重新扫描。
- **硬件离线固化模式**：可将按键图标、副屏画面与 QMK 快捷键/宏一键写入设备硬件；在未运行桌面软件，或接入无宿主设备（如 Linux 服务器、平板、游戏机等）时，仍可作为独立可视化宏键盘与桌面看板使用。
- **内置硬件音频与小智 AI 语音助手**：板载扬声器与麦克风，支持音效板/硬件播音录音、USB 音频桥接，以及内置 **小智 AI** 语音对话与状态联动。
- **内置 Web 控制台**：使用电脑或手机浏览器直接访问设备，即可完成 Wi-Fi 配网、背光与音量调节、屏幕实时预览、推送图片/短视频/文字、查看系统温控与负载、切换 USB 工作模式及管理小智 AI。
- **硬件视频解码与休眠屏保**：内置全志 VPU 硬件解码，支持流畅播放 MP4 视频/动图与自定义休眠屏保。
- **丰富内置动作与便捷体验**：涵盖热键、文本、键鼠宏录制、应用/网址、多媒体、时钟、倒计时、窗口/屏幕捕获、智能随应用切换场景（Profile）、多项操作/文件夹/翻页、悬浮虚拟键盘，以及配置导入导出与整机备份迁移。

---

## 界面预览

### 桌面端主界面（按键、信息条、旋钮与动作编排）
![SYK AI Deck 桌面端主界面](assets/app-main.png)

### 偏好设置与设备管理
![SYK AI Deck 偏好设置与设备管理](assets/app-settings.png)

### 板端 Web 控制台（浏览器直连管理与实时预览）
![SYK AI Deck 板端 Web 控制台](assets/web-console.png)

---

## 发行文件说明

| 类别 | 文件名 | 适用对象 / 说明 |
| --- | --- | --- |
| 桌面端 (Windows) | `SYK-AI-Deck-Setup-6.9.0-x64.exe` | Windows 10/11 (x64) 安装包 |
| 桌面端 (macOS) | `SYK-AI-Deck-6.9.0-macOS.dmg` | macOS 安装镜像（已签名） |
| 桌面端 (Linux) | `syk-ai-deck_6.9.0_amd64.deb` | Ubuntu / Debian (amd64) 安装包，含 udev 规则 |
| Tina 系统镜像 | `tina_t113-mk10_uart3.img` | **MK10** 启动卡镜像 |
| Tina 系统镜像 | `tina_t113-mk20_uart3.img` | **MK20** 启动卡镜像 |
| Tina 系统镜像 | `tina_t113-sk18_uart3.img` | **SK18** 启动卡镜像 |
| QMK 固件 | `syk_mk10_default.bin` | **MK10** 协处理器 QMK 固件 |
| QMK 固件 | `syk_mk20_default.bin` | **MK20** 协处理器 QMK 固件 |
| QMK 固件 | `syk_sk18_default.bin` | **SK18** 协处理器 QMK 固件 |
| 烧录工具 (Windows) | `PhoenixCard.v4.2.4.by.CGR.rar` | 全志 PhoenixCard v4.2.4 启动卡制作工具（解压后使用） |
| 校验清单 | `SHA256SUMS.txt` | 以上全部 10 个文件的 SHA-256 校验值 |

> **警告**：请务必确认设备型号（`MK10` / `MK20` / `SK18`），切勿跨板型混刷 Tina 镜像或 QMK 固件！

---

## 1. 桌面端安装、Stream Deck 插件与自动更新

- **Windows**：双击运行 `SYK-AI-Deck-Setup-6.9.0-x64.exe` 按向导安装。
- **macOS**：打开 `SYK-AI-Deck-6.9.0-macOS.dmg`，将 `SykAiDeck.app` 拖入「应用程序」文件夹。
- **Linux (Ubuntu/Debian)**：
  ```bash
  sudo dpkg -i syk-ai-deck_6.9.0_amd64.deb
  sudo apt-get install -f   # 如缺少依赖时自动补齐
  ```
- **Stream Deck 插件使用**：
  - 打开 **偏好设置 → 通用 → 数据目录 → 打开目录**，将 `.sdPlugin` 插件文件夹复制到 `Plugins` 目录后**完全重启软件**即可加载。详见 [Stream Deck 插件加载指南](docs/PLUGINS_GUIDE.md)。
- **启用软件自动更新**：打开 **偏好设置 → 通用**，在「软件更新源 URL」填入：
  ```
  https://api.github.com/repos/CHENXIONGYA/syk-ai-deck-releases/releases/latest
  ```

---

## 2. 如何刷写 T113 Tina Linux 系统镜像（`.img`）

> 制作启动卡会清空 TF/SD 卡原有数据，请提前备份卡内资料。烧卡过程中**切勿拔卡或中断**。

### 准备工具
- **Windows**：全志官方 **PhoenixCard**（[点击下载 PhoenixCard v4.2.4](https://github.com/CHENXIONGYA/syk-ai-deck-releases/raw/main/tools/PhoenixCard.v4.2.4.by.CGR.rar)，也可在 Release 附件中下载 `PhoenixCard.v4.2.4.by.CGR.rar`，解压后运行）
- **Linux**：[`flash_sd.py`](https://github.com/CHENXIONGYA/syk-ai-deck-releases/raw/main/tools/flash_sd.py)（纯 Python 3 启动卡烧录脚本，无需第三方依赖；自动校验目标为整盘、容量 `> 2 GB` 且 `< 34 GB`，并禁止写入系统盘）
- 一张 **MicroSD (TF) 卡**（建议 4 GB ~ 32 GB）与读卡器
- 对应板型的镜像文件：`tina_t113-mk10_uart3.img` / `tina_t113-mk20_uart3.img` / `tina_t113-sk18_uart3.img`

> **Windows 无法识别内存卡 / 恢复普通 U 盘说明**：TF 卡刷写 Tina Linux 启动卡镜像后，由于采用全志启动分区布局，在 Windows 平台上插读卡器可能会出现不显示盘符或无法识别 U 盘的情况。若需重新识别或恢复为普通存储卡使用，请使用 **DiskGenius** 选中该内存卡，删除原有分区并重新分区格式化即可。

### 制作启动卡步骤

#### 方式一：Windows（PhoenixCard）
1. 将 TF 卡通过读卡器插入电脑，打开 **PhoenixCard**。
2. 点击 **选择镜像（Image）**，选择与设备型号对应的 `tina_t113-<board>_uart3.img`。
3. 烧录模式选择 **启动卡（Startup）**，确认目标盘符正确后点击 **烧卡（Burn）**，等待烧写完成并安全弹出 TF 卡。
4. 将制作好的 TF 启动卡插入设备卡槽，上电即可从 SD 卡直接启动新系统（**正常使用时请保持 TF 卡插在设备内**）。

#### 方式二：Linux（`flash_sd.py`）
1. 插入 TF 卡后先确认整盘设备路径（如 `/dev/sdb`，切勿填分区 `/dev/sdb1`）：
   ```bash
   lsblk
   ```
2. 执行烧录脚本（会自动提示确认并调用 `sudo`）：
   ```bash
   python3 flash_sd.py tina_t113-<board>_uart3.img /dev/sdX
   ```
3. 写入完成后安全弹出 TF 卡，插入设备卡槽并上电启动（**正常使用时请保持 TF 卡插在设备内**）。

---

## 3. 如何更新 QMK 协处理器固件（`syk_<board>_default.bin`）

> 请使用 **QMK Toolbox** 进行更新，并务必选择与设备一致的型号（`mk10` / `mk20` / `sk18`）。刷写过程中**切勿拔线或断电**。

### 升级步骤（QMK Toolbox）
1. 下载并安装 **[QMK Toolbox](https://qmk.fm/toolbox)**（`https://qmk.fm/toolbox`，支持 Windows / macOS）；Windows 首次使用请在顶部菜单点击 **Tools → Install Drivers** 安装驱动。
2. 打开 QMK Toolbox，点击 **Open** 选择对应板型的 `syk_<board>_default.bin`。
3. 让设备进入 Bootloader 模式：**按住左上角第 1 个按键**不放，再将设备 USB 插入电脑（或在已识别状态下触发 Bootloader），等待日志框显示 `STM32duino device connected (1EAF:0003)` 后松开按键。
4. 点击 **Flash** 开始刷写，等待日志提示刷写完成且设备自动重启即可。

---

## 4. SHA-256 文件完整性校验

下载后可对比 `SHA256SUMS.txt` 校验文件完整性：

- **Windows (CMD / PowerShell)**：`certutil -hashfile <文件名> SHA256`
- **macOS**：`shasum -a 256 <文件名>`
- **Linux**：`sha256sum -c SHA256SUMS.txt`
