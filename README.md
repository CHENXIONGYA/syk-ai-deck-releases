# SYK AI Deck 官方发行版（Releases）

本仓库仅用于发布 **SYK AI Deck** 官方桌面端安装包、T113 Tina Linux 系统镜像与 QMK 协处理器固件。

- **最新版本下载**：https://github.com/CHENXIONGYA/syk-ai-deck-releases/releases/latest
- **软件自动更新源 API**：`https://api.github.com/repos/CHENXIONGYA/syk-ai-deck-releases/releases/latest`

---

## 发行文件说明

| 类别 | 文件名 | 适用对象 / 说明 |
| --- | --- | --- |
| 桌面端 (Windows) | `SYK-AI-Deck-Setup-6.9.0-x64.exe` | Windows 10/11 (x64) 安装包 |
| 桌面端 (macOS) | `SYK-AI-Deck-6.9.0-macOS.dmg` | macOS 安装镜像（已签名） |
| 桌面端 (Linux) | `syk-ai-deck_6.9.0_amd64.deb` | Ubuntu / Debian (amd64) 安装包，含 udev 规则 |
| Tina 系统镜像 | `tina_t113-mk10_uart3.img` | **MK10**（5×2 按键 + 副屏）全量刷机镜像 |
| Tina 系统镜像 | `tina_t113-mk20_uart3.img` | **MK20**（5×4 按键 + 触控条 + 双旋钮）全量刷机镜像 |
| Tina 系统镜像 | `tina_t113-sk18_uart3.img` | **SK18**（6×3 MIPI 大屏按键）全量刷机镜像 |
| QMK 固件 | `syk_mk10_default.bin` | **MK10** 协处理器应用固件（起始地址 `0x08002000`） |
| QMK 固件 | `syk_mk20_default.bin` | **MK20** 协处理器应用固件（起始地址 `0x08002000`） |
| QMK 固件 | `syk_sk18_default.bin` | **SK18** 协处理器应用固件（起始地址 `0x08002000`） |
| 校验清单 | `SHA256SUMS.txt` | 以上全部 9 个文件的 SHA-256 校验值 |

> **警告**：请务必确认设备型号（`MK10` / `MK20` / `SK18`），切勿跨板型混刷 Tina 镜像或 QMK 固件！

---

## 1. 桌面端安装与自动更新

- **Windows**：双击运行 `SYK-AI-Deck-Setup-6.9.0-x64.exe` 按向导安装。
- **macOS**：打开 `SYK-AI-Deck-6.9.0-macOS.dmg`，将 `SykAiDeck.app` 拖入「应用程序」文件夹。
- **Linux (Ubuntu/Debian)**：
  ```bash
  sudo dpkg -i syk-ai-deck_6.9.0_amd64.deb
  sudo apt-get install -f   # 如缺少依赖时自动补齐
  ```
- **启用软件自动更新**：打开 **偏好设置 → 通用**，在「软件更新源 URL」填入：
  ```
  https://api.github.com/repos/CHENXIONGYA/syk-ai-deck-releases/releases/latest
  ```

---

## 2. 如何刷写 T113 Tina Linux 系统镜像（`.img`）

> 刷写 `.img` 会覆盖板端系统与用户数据，请先备份重要配置（如 Wi-Fi、离线图片）。刷写过程中**切勿拔线或断电**。

### 准备工具
- **Windows**：全志官方 **PhoenixSuit**（及附带的 Allwinner USB FEL 驱动）
- **Linux**：全志官方 **LiveSuit**
- 对应板型的镜像文件：`tina_t113-mk10_uart3.img` / `tina_t113-mk20_uart3.img` / `tina_t113-sk18_uart3.img`

### 进入 FEL 刷机模式（二选一）
1. **硬件按键方式（救砖通用）**：
   - 设备断电并拔掉 USB 线。
   - 按住板载 **FEL** 按键（或短接 FEL 焊盘），再插入 USB 数据线连接电脑。
   - 电脑/PhoenixSuit 识别到 FEL 设备后松开按键。
2. **软件命令方式（系统可启动时）**：
   - 通过 ADB、串口或 Web 控制台（Web Shell）执行：
     ```sh
     reboot efex
     ```

### 刷写步骤（以 PhoenixSuit 为例）
1. 打开 **PhoenixSuit**，切换到 **一键刷机（Firmware）**。
2. 选择对应型号的 `tina_t113-<board>_uart3.img`。
3. 让设备以上述方式进入 **FEL 模式** 并连接电脑。
4. 弹窗询问是否格式化/全盘擦除升级时，选择 **是（Yes）**。
5. 等待进度条到达 **100%** 并提示烧写成功，设备会自动重启完成首次初始化。

---

## 3. 如何更新 QMK 协处理器固件（`syk_<board>_default.bin`）

> `syk_<board>_default.bin` 是链接在 **`0x08002000`** 的 QMK 应用固件（内嵌 32 字节 `SYKMCUID` 防刷错标识），需保留芯片 **`0x08000000`** 处的 8 KB 双模 Bootloader。更新过程中**切勿断电**。

### 方式一（推荐）：T113 板端免拆机更新（UART1）
适合日常升级，无需拆机或接调试器，支持自动校验型号与断电续刷。

1. 将对应板型的固件推送到设备 `/tmp/` 目录（以下以 `mk20` 为例，按需替换为 `mk10` / `sk18`）：
   ```bash
   # 通过 ADB
   adb push syk_mk20_default.bin /tmp/

   # 或通过 Wi-Fi / USB 网卡 SCP（替换为实际设备 IP）
   scp syk_mk20_default.bin root@<设备IP>:/tmp/
   ```
2. 登录板端（ADB Shell / SSH / Web Shell），可选先探测当前 MCU 状态：
   ```sh
   /bin/syk_mcu_flasher --probe
   ```
3. 执行刷写：
   ```sh
   /bin/syk_mcu_flasher /tmp/syk_mk20_default.bin
   ```
   工具会自动暂停 `syk_deck_bridge` 释放串口、校验 `SYKMCUID` 板型与 CRC32、刷写并重启 MCU，最后自动恢复服务。若升级中途意外断电，下次开机时 `/bin/syk_boot.sh` 会自动调用 `/bin/syk_mcu_flasher --resume` 续刷恢复。

### 方式二：USB DFU（`dfu-util` / QMK Toolbox）
当 MCU 已进入 8 KB Bootloader 的 DFU 模式（USB ID `1EAF:0003`）时：

- **命令行（`dfu-util`）**：
  ```bash
  dfu-util -d 1EAF:0003 -a 2 -R -D syk_mk20_default.bin
  ```
- **图形界面（QMK Toolbox）**：选择对应的 `syk_<board>_default.bin`，MCU 选择 `STM32F103`，点击 **Flash**。

### 方式三：SWD 调试器烧录（ST-Link / CMSIS-DAP + OpenOCD，救砖用）
连接到板载 SWD 排针（MK10 / MK20 为 `P1`，SK18 为 `P3`：`GND`、`SWCLK/PA14`、`SWDIO/PA13`）：

```bash
# 注意：起始地址必须是 0x08002000（切勿写成 0x08000000，以免覆盖 Bootloader）
openocd -f interface/stlink.cfg -f target/stm32f1x.cfg \
  -c "program syk_mk20_default.bin 0x08002000 verify reset exit"
```

---

## 4. SHA-256 文件完整性校验

下载后可对比 `SHA256SUMS.txt` 校验文件未被损坏：

- **Linux**：
  ```bash
  sha256sum -c SHA256SUMS.txt
  ```
- **macOS**：
  ```bash
  shasum -a 256 <文件名>
  ```
- **Windows (CMD / PowerShell)**：
  ```powershell
  certutil -hashfile <文件名> SHA256
  ```
