[简体中文](README.md) | **English**

# SYK AI Deck Official Releases

This repository hosts official **SYK AI Deck** desktop installers, T113 Tina Linux system images, QMK coprocessor firmwares, and user guides.

- **Official Store**: [SYK Official Taobao Store](https://shop379444643.taobao.com/category.htm?spm=a21n57.shop_search.0.0.23b775b7kqXF2y)
- **Latest Releases**: https://github.com/CHENXIONGYA/syk-ai-deck-releases/releases/latest
- **App Auto-Update API URL**: `https://api.github.com/repos/CHENXIONGYA/syk-ai-deck-releases/releases/latest`
- **Wi-Fi Setup & XiaoZhi AI Guide**: [View Illustrated Guide (Wi-Fi Setup / Wi-Fi Status Key / XiaoZhi AI)](docs/WIFI_XIAOZHI_GUIDE.en.md)
- **Stream Deck Plugin Guide**: [View Illustrated Guide (Copy Plugins to Plugins Folder)](docs/PLUGINS_GUIDE.en.md)

---

## Key Features & Hardware Capabilities

### Supported Hardware Models
| Model | Display & Controls | Highlights |
| --- | --- | --- |
| **SYK MK10** | 5×2 LCD keys + 240×296 right aux display | Aux display supports plugins, images, GIFs, and hardware-decoded MP4 video |
| **SYK MK20** | 5×4 LCD keys + 428×142 top touch strip + 2 rotary dials | Supports dial adjustments and press-to-cycle **Dial Stack** actions |
| **SYK SK18** | 6×3 large 158×158 LCD keys (720×1280 MIPI display) | Crisp oversized icons and smooth animations |

### Feature Highlights
- **Cross-Platform Desktop App**: Native support for **Windows / macOS / Linux**, driverless plug-and-play over USB.
- **Wi-Fi Wireless Connection & Wireless KVM**: LAN auto-discovery and direct Wi-Fi connectivity (automatically prioritizes USB when plugged in). Built-in **Switch Host** action seamlessly hands off control and profiles between multiple PCs/Macs, protected by a 6-digit pairing PIN.
- **Stream Deck Plugin Ecosystem**: Compatible with mainstream **Stream Deck plugins (`.streamDeckPlugin` / `.sdPlugin`)**, including keys, dials, touch strips, and Property Inspectors. Import packages directly or drop folders into your Plugins directory and rescan.
- **Hardware Offline Mode**: Save key icons, aux display artwork, and QMK shortcuts/macros directly to onboard storage. Continues working as a standalone visual macro deck on hostless setups (Linux servers, tablets, consoles, etc.).
- **Onboard Audio & XiaoZhi AI Voice Assistant**: Built-in speaker and microphone for soundboard/hardware audio playback & recording, USB audio bridge, and **XiaoZhi AI** voice chat with live key status/caption/emotion actions.
- **Built-in Web Console**: Access your device from any browser on your PC or phone to configure Wi-Fi, adjust brightness & volume, preview screens live, push images/videos/text, inspect CPU temp & load, switch USB modes, and manage XiaoZhi AI.
- **Hardware Video Decoding & Screensaver**: Powered by Allwinner VPU hardware decoding for smooth MP4/GIF playback and custom idle screensavers.
- **Rich Built-in Actions**: Hotkeys, text typing, visual macro recorder, app/URL launcher, multimedia controls, clocks, timers, window/screen capture, smart app-aware Profile switching, Multi-Actions/folders/pages, floating virtual keypad, and full backup/migration.

---

## Interface Previews

### Desktop Main Window (Keys, Touch Strip, Dials & Actions)
![SYK AI Deck Desktop Main Window](assets/app-main-en.png)

### Preferences & Device Management
![SYK AI Deck Preferences and Devices](assets/app-settings-en.png)

### Board Web Console (Browser Management & Live Preview)
![SYK AI Deck Web Console](assets/web-console.png)

---

## Release Files

| Category | File Name | Description |
| --- | --- | --- |
| Desktop (Windows) | `SYK-AI-Deck-Setup-6.9.0-x64.exe` | Windows 10/11 (x64) installer |
| Desktop (macOS) | `SYK-AI-Deck-6.9.0-macOS.dmg` | macOS disk image (signed) |
| Desktop (Linux) | `syk-ai-deck_6.9.0_amd64.deb` | Ubuntu / Debian (amd64) package with udev rules |
| Tina Linux Image | `tina_t113-mk10_uart3.img` | **MK10** startup SD card image |
| Tina Linux Image | `tina_t113-mk20_uart3.img` | **MK20** startup SD card image |
| Tina Linux Image | `tina_t113-sk18_uart3.img` | **SK18** startup SD card image |
| QMK Firmware | `syk_mk10_default.bin` | **MK10** coprocessor QMK firmware |
| QMK Firmware | `syk_mk20_default.bin` | **MK20** coprocessor QMK firmware |
| QMK Firmware | `syk_sk18_default.bin` | **SK18** coprocessor QMK firmware |
| Flashing Tool (Windows) | `PhoenixCard.v4.2.4.by.CGR.rar` | Allwinner PhoenixCard v4.2.4 startup card tool (extract before use) |
| Checksums | `SHA256SUMS.txt` | SHA-256 hashes for all 10 files above |

> **Warning**: Always match your exact hardware model (`MK10` / `MK20` / `SK18`). Do NOT mix Tina images or QMK firmwares across models!

---

## 1. Desktop Installation, Stream Deck Plugins & Auto-Update

- **Windows**: Double-click `SYK-AI-Deck-Setup-6.9.0-x64.exe` and follow the setup wizard.
- **macOS**: Open `SYK-AI-Deck-6.9.0-macOS.dmg` and drag `SykAiDeck.app` into **Applications**.
- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo dpkg -i syk-ai-deck_6.9.0_amd64.deb
  sudo apt-get install -f   # install missing dependencies if needed
  ```
- **Stream Deck Plugins**:
  - Open **Preferences → General → Data Directory → Open Folder**, copy `.sdPlugin` folders into `Plugins`, then **fully restart** the app. See the [Stream Deck Plugin Guide](docs/PLUGINS_GUIDE.en.md).
- **Auto-Update**: Open **Preferences → General** and enter this **Update URL**:
  ```
  https://api.github.com/repos/CHENXIONGYA/syk-ai-deck-releases/releases/latest
  ```

---

## 2. Flashing T113 Tina Linux System Image (`.img`)

> Creating a startup card will erase all existing data on the MicroSD (TF) card. Back up your data first and **do NOT remove the card or interrupt** the burn process.

### What You Need
- **Windows**: Allwinner **PhoenixCard** ([Download PhoenixCard v4.2.4](https://github.com/CHENXIONGYA/syk-ai-deck-releases/raw/main/tools/PhoenixCard.v4.2.4.by.CGR.rar), also attached as `PhoenixCard.v4.2.4.by.CGR.rar` in Releases; extract before running)
- **Linux**: [`flash_sd.py`](https://github.com/CHENXIONGYA/syk-ai-deck-releases/raw/main/tools/flash_sd.py) (pure Python 3 startup card flashing script with zero external dependencies; enforces whole-disk target, `> 2 GB` and `< 34 GB` capacity, and OS root disk protection)
- A **MicroSD (TF) card** (4 GB – 32 GB recommended) and card reader
- The matching image: `tina_t113-mk10_uart3.img` / `tina_t113-mk20_uart3.img` / `tina_t113-sk18_uart3.img`

> **Windows Card Reader Not Recognized / Restore Normal USB Storage**: After flashing a Tina Linux startup image, Windows may fail to mount a drive letter or recognize the TF card in a card reader due to the Allwinner boot partition layout. To make it recognizable again or restore it as a regular memory card, open **DiskGenius**, select the memory card, delete the existing partitions, and repartition/format it.

### Steps to Create a Startup Card

#### Option 1: Windows (PhoenixCard)
1. Insert the TF card into your PC and launch **PhoenixCard**.
2. Click **Image** and select the `tina_t113-<board>_uart3.img` matching your model.
3. Choose **Startup** card mode, double-check the target drive letter, and click **Burn**. Wait until burning completes and safely eject the TF card.
4. Insert the startup TF card into your device and power it on. The device boots directly from the SD card (**keep the TF card inserted during normal use**).

#### Option 2: Linux (`flash_sd.py`)
1. Insert the TF card and identify its whole-disk device path (e.g. `/dev/sdb`, NOT a partition like `/dev/sdb1`):
   ```bash
   lsblk
   ```
2. Run the flashing script (prompts for confirmation and invokes `sudo` automatically):
   ```bash
   python3 flash_sd.py tina_t113-<board>_uart3.img /dev/sdX
   ```
3. Safely eject the TF card, insert it into your device, and power on (**keep the TF card inserted during normal use**).

---

## 3. Updating QMK Coprocessor Firmware (`syk_<board>_default.bin`)

> Please use **QMK Toolbox** and verify your exact hardware model (`mk10` / `mk20` / `sk18`). **Do NOT unplug or power off** during flashing.

### Steps (QMK Toolbox)
1. Download and install **[QMK Toolbox](https://qmk.fm/toolbox)** (`https://qmk.fm/toolbox`, Windows / macOS). On Windows, click **Tools → Install Drivers** on first launch.
2. Open QMK Toolbox and click **Open** to select your matching `syk_<board>_default.bin`.
3. Enter Bootloader mode: **hold the top-left key (first key)** while plugging the device into USB (or trigger Bootloader if already connected). Release the key once the log displays `STM32duino device connected (1EAF:0003)`.
4. Click **Flash** and wait until flashing completes and the device automatically reboots.

---

## 4. SHA-256 Verification

Verify downloaded files against `SHA256SUMS.txt`:

- **Windows (CMD / PowerShell)**: `certutil -hashfile <filename> SHA256`
- **macOS**: `shasum -a 256 <filename>`
- **Linux**: `sha256sum -c SHA256SUMS.txt`
