[简体中文](WIFI_XIAOZHI_GUIDE.md) | **English** | [Back to Home](../README.en.md)

# SYK AI Deck Wi-Fi Setup, Wi-Fi Status Key & XiaoZhi AI Guide

This guide explains how to connect your **SYK AI Deck (MK10 / MK20 / SK18)** to Wi-Fi, link it wirelessly to the desktop app, add a live **Wi-Fi Status** Action key, and activate/manage the built-in **XiaoZhi AI** voice assistant.

> **Band Note**: The onboard Wi-Fi adapter supports **2.4 GHz Wi-Fi only** (pure 5 GHz networks are not supported). If your router uses combined 2.4/5 GHz bands, enable 2.4 GHz compatibility or create a dedicated 2.4 GHz SSID.

---

## 1. Device Wi-Fi Setup

You can configure Wi-Fi via the **Desktop App** or the **Board Web Console**. Once connected, credentials are saved automatically and the device **auto-reconnects on every boot**.

### Method 1: Desktop App (Recommended)
1. Connect your device over USB and launch **SYK AI Deck**.
2. Click the settings icon (top-right) and go to **Preferences → Devices**. Select your physical hardware in the connected devices list.
3. Click **Wi-Fi Setup...** to open the provisioning dialog (it queries current status automatically):
   - Click **Scan Wi-Fi** to list nearby networks with **SSID**, **Signal (dBm)**, and **Band**.
   - Click a network row (or type an SSID manually).
   - Enter the password (toggle **Show** to verify; leave blank for open networks).
   - Click **Connect** and wait for **"Wi-Fi connected and saved."** The top status line will display the connected SSID and assigned **IP address**.
4. Use **Refresh** anytime to re-check status, or **Disconnect** to leave the current network.

![Desktop App Wi-Fi Setup Dialog](../assets/wifi-setup-dialog.png)

### Method 2: Board Web Console
1. When connected via a USB networking (RNDIS) mode, open `http://192.168.7.2` in your browser (or `http://<Device-IP>` / `:8080` if already on your LAN).
2. Switch to the **Wi-Fi** tab under the device management card.
3. Click **Scan Wi-Fi** to choose a network (or type the SSID), enter the password, and click **Connect Wi-Fi**. You can also **Refresh** or **Disconnect** here.

![Board Web Console Wi-Fi Tab](../assets/web-wifi.png)

---

## 2. Wireless Connection & LAN Security

Once provisioned, unplug the USB cable (keep the device powered) and keep both the device and your computer on the **same LAN**:

1. **Connect Wirelessly**: The desktop app automatically discovers LAN devices. Open **Preferences → Devices**, select your device in the Wi-Fi dropdown, and click **Connect Wi-Fi**.
2. **LAN Access Protection (6-digit PIN)**:
   - Enabled by default to prevent unauthorized control from other machines on the same network.
   - On your first wireless connection, enter the **6-digit pairing PIN shown on the device screen**. Your PC saves the trust token so you won't be prompted again.
   - While connected over USB, you can toggle **Trust This Host**, **Refresh PIN**, set a **Custom PIN**, or switch **LAN Access Protection** on/off under **Preferences → Devices**.
3. **Automatic USB Priority**: When both USB and Wi-Fi are available for the same device, USB is automatically prioritized for lowest latency.
4. **Multi-Host Guard & Wireless KVM**: If another computer is already using the device, the list shows `[In Use: <Hostname>]` to prevent conflicts. Pair with the built-in **Switch Host** action to jump seamlessly between PCs/Macs.
5. **Live Link Quality**: When connected over Wi-Fi, a quality badge appears in the top-right corner of the main window. Hover to see RTT latency, RSSI (dBm), and throughput budget.

---

## 3. Showing Wi-Fi Status on a Key (`Wi-Fi Status` Action)

Place a **Wi-Fi Status** key on your deck to glance at the current SSID and LAN IP anytime without opening Settings.

### How to Add It
1. In the **SYK AI Deck** main window, expand **Stream Deck** in the right-hand actions sidebar (or search for `Wi-Fi`).
2. Drag **Wi-Fi Status** onto any empty key slot.
3. It works automatically with **no configuration required** (physical hardware only; virtual devices do not have a Wi-Fi adapter).

![Adding Wi-Fi Status Action in Main Window](../assets/wifi-action-main.png)

### Key States
A colored dot sits at the top of the key above two live text lines:

![Four States of Wi-Fi Status Key](../assets/wifi-status-states.png)

| Dot | Line 1 | Line 2 | Meaning |
| --- | --- | --- | --- |
| 🟢 Green | Connected **SSID** | Device **IP Address** (e.g., `192.168.1.100`) | Connected — use this IP to open the Web Console |
| 🟠 Amber | `Offline` | — | Wi-Fi adapter present, currently disconnected |
| 🔴 Red | `No Wi-Fi` | — | `wlan0` wireless adapter not detected |
| ⚪ Gray | `Wi-Fi` | `...` | Waiting for initial status response |

### Refresh Behavior
- **Automatic Polling**: Refreshes every **10 seconds** while the key is on the active page.
- **Instant Sync**: Updates immediately whenever you connect or disconnect in **Wi-Fi Setup...**.
- **Press to Refresh**: Press the physical key anytime to query the latest SSID and IP right away.

> **Tip**: Keep a **Wi-Fi Status** key in your Tools folder so you can always read the device IP directly off the deck when opening the Web Console.

---

## 4. XiaoZhi AI Voice Assistant Guide

The device includes a lightweight **XiaoZhi AI** voice client using the onboard speaker and microphone (auto-started on boot). Once connected to Wi-Fi, you can talk right away.

### 4.1 Prerequisites
- Device connected to a **2.4 GHz Wi-Fi network with internet access** (Section 1).
- Onboard speaker and mic working (adjust **Volume** and click the test tone button in the Web Console to verify).

### 4.2 First-Time Activation & Binding
1. Drag both **Xiaozhi AI** and **Xiaozhi Info** from the **Stream Deck** category onto keys (or click **Check Activation** in the Web Console **XiaoZhi AI** tab).
2. Unbound devices display a **6-digit activation code** (`Xiaozhi Info` shows it in large text with `xiaozhi.me`).
3. Open **`https://xiaozhi.me`** in your browser, sign in, add a device, and enter the 6-digit code.
4. Once bound, the WebSocket status turns connected and voice chat is ready.

### 4.3 Built-in XiaoZhi AI Actions
Expand **Stream Deck** in the right sidebar to drag any of these 4 actions onto keys:

![XiaoZhi AI Action Keys](../assets/xiaozhi-keys.png)

| Action | Description & Interaction |
| --- | --- |
| **Xiaozhi AI** | Primary voice trigger showing live state (`Tap to Talk` / `Listening...` / `Speaking...` / `Connecting` / `Error`). Hold to talk and release to send in **PTT** mode; press to toggle in other modes. |
| **Xiaozhi Info** | Displays the **6-digit activation code** before binding (press to re-check activation), and live speech-to-text / **assistant reply captions** during chat (press to refresh). |
| **Xiaozhi Mode** | Cycles through talk modes on each press:<br>• **Manual (`manual`)**: press to start, press again to stop<br>• **Auto VAD (`auto`)**: detects end-of-speech automatically<br>• **Push-to-Talk (`ptt`)**: hold while speaking, release to send |
| **Xiaozhi Emotion** | Pick a local folder of images (`png` / `jpg` / `jpeg` / `webp` / `bmp` / `gif` / `svg`). Icons switch dynamically by matching filenames in priority order: **`emotion → state → idle / neutral / default`** (e.g., `happy.png`, `thinking.gif`). |

### 4.4 Web Console Remote Control & Custom Server
Open the Board Web Console (`http://<Device-IP>` or `http://192.168.7.2` via USB) and select the **XiaoZhi AI** tab to:

- **Control Remotely**: Start, stop, interrupt, switch talk mode, check activation, and view process status, WS state, device ID, and latest transcript.
- **Configure Server & Mode**:
  - **OTA / Activation URL (`ota_url`)**: Defaults to `https://api.tenclass.net/xiaozhi/ota/` (replace if using a self-hosted backend).
  - **Custom WebSocket URL (`ws_url`)**: Optional; leave blank to auto-resolve from `ota_url`.
  - **Listen Mode (`listen_mode`)**: `manual` / `auto` / `ptt`.
  - **Token**: Optional; leave blank to keep the existing token unchanged.
  - Click **Save & Restart XiaoZhi** to apply immediately.

![Board Web Console XiaoZhi AI Tab](../assets/web-xiaozhi.png)

---

## 5. Troubleshooting FAQ

- **No Wi-Fi networks found**: Ensure your router has **2.4 GHz** enabled. For hidden SSIDs, type the exact network name manually and click **Connect**.
- **"No Wi-Fi adapter detected (wlan0)"**: Verify firmware integrity and stable power, reboot the device, and click **Refresh**.
- **Connected to Wi-Fi, but the desktop app can't discover/connect**:
  - Confirm both devices are on the same LAN subnet and disable **AP Isolation / Guest Network** on your router.
  - **macOS**: Check **System Settings → Privacy & Security → Local Network** and allow **SYK AI Deck**.
  - **Windows**: Allow **SYK AI Deck** through Windows Firewall for Private networks.
  - Verify you entered the correct **6-digit PIN** (or enable **Trust This Host** over USB).
- **Wi-Fi Status key stays on `Wi-Fi ...`**: Make sure a **physical device** (not a virtual device) is selected; press the key to force an immediate refresh.
- **XiaoZhi AI shows `Error` or WS disconnected**: Confirm internet access over Wi-Fi and valid system time, check `ota_url` reachability in the Web Console, and click **Check Activation**.
- **No audio or voice not picked up**: Raise **Volume** in the Web Console and test the speaker tone. Speak closer to the onboard mic and verify the active talk mode (`manual` or `auto` recommended first).
- **XiaoZhi Emotion shows `No Icon`**: Ensure the selected folder contains image files matching emotion/state names (include at least `idle.png` or `default.png` as a fallback).
