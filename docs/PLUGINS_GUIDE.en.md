[简体中文](PLUGINS_GUIDE.md) | **English** | [Back to Home](../README.en.md)

# SYK AI Deck — How to Load Stream Deck Plugins

**SYK AI Deck** is natively compatible with mainstream **third-party Stream Deck plugins** (`.sdPlugin` folders), supporting keys, rotary dials, and Property Inspectors.

---

## Steps to Load Plugins

### Step 1: Open the Application Data Directory
1. Launch **SYK AI Deck**.
2. Click the settings icon (top-right) and go to **Preferences → General**.
3. Scroll down to **Workstation & Diagnostics → Data Directory**, then click **Open Folder**.

![Open Data Directory in Preferences → General](../assets/prefs-data-dir-en.png)

> **Default `Plugins` paths** (if navigating manually):
> - **Windows**: `%APPDATA%\SYK\SykAiDeck\Plugins` (e.g., `C:\Users\<Username>\AppData\Roaming\SYK\SykAiDeck\Plugins`)
> - **macOS**: `~/Library/Application Support/SYK/SykAiDeck/Plugins`
> - **Linux**: `~/.local/share/SYK/SykAiDeck/Plugins`
>
> *Tip*: When migrating from the official Elgato Stream Deck app, simply copy the `*.sdPlugin` folders from its `Plugins` directory.

### Step 2: Copy Plugins into the `Plugins` Folder
Inside the Data Directory, open the **`Plugins`** folder (create it if it does not exist) and copy the complete **`*.sdPlugin`** folder(s) into it.

Make sure `manifest.json` sits directly inside the `.sdPlugin` folder:

```text
SykAiDeck/
└── Plugins/
    └── com.example.myplugin.sdPlugin/
        ├── manifest.json          ← must be directly at this level
        ├── ...
```

> **Note**: Avoid adding an extra wrapper folder (e.g., `Plugins/MyPlugin/com.example.myplugin.sdPlugin/` will not be detected).

### Step 3: Restart SYK AI Deck Completely
1. **Fully quit** the app (if *Minimize to tray on close* is enabled, right-click the tray icon and choose **Quit**).
2. Relaunch **SYK AI Deck**.
3. All plugins inside `Plugins` are loaded automatically. You will see the new actions in the right-hand sidebar, and you can check status and logs under **Preferences → Plugins**.

![Verify loaded plugins in Preferences → Plugins](../assets/prefs-plugins-en.png)

---

## Troubleshooting

- **New plugin actions do not appear after copying**:
  - Make sure you **fully quit the tray process** before relaunching (clicking `×` to minimize to the tray does not restart the app).
  - Double-check the folder structure: `Plugins/<name>.sdPlugin/manifest.json` with no extra parent folder.
- **Plugin appears in the list, but actions do not work**:
  - Confirm the plugin supports your OS (some plugins only bundle Windows `.exe` binaries without macOS/Linux builds).
  - For Node.js plugins, make sure the required Node.js runtime is available.
  - Open **Preferences → Plugins** and check the **Live Plugin Console** at the bottom for error details (for verbose WebSocket logs, turn on **Plugin Debug Logging** under **Preferences → General**).
