**简体中文** | [English](PLUGINS_GUIDE.en.md) | [返回首页](../README.md)

# SYK AI Deck 加载 Stream Deck 插件指南

**SYK AI Deck** 原生兼容主流 **Stream Deck 第三方插件**（`.sdPlugin` 目录），支持按键操作、旋钮交互与属性检查器（Property Inspector）。

---

## 加载插件步骤

### 第 1 步：打开应用程序数据目录
1. 打开 **SYK AI Deck** 桌面软件。
2. 点击右上角设置图标，进入 **偏好设置 → 通用**。
3. 向下滑动到 **工作站与诊断 → 数据目录**，点击右侧的 **打开目录** 按钮。

![在偏好设置 → 通用中打开数据目录](../assets/prefs-data-dir.png)

> **各系统默认 `Plugins` 路径参考**（如果手动定位）：
> - **Windows**：`%APPDATA%\SYK\SykAiDeck\Plugins`（例如 `C:\Users\<用户名>\AppData\Roaming\SYK\SykAiDeck\Plugins`）
> - **macOS**：`~/Library/Application Support/SYK/SykAiDeck/Plugins`
> - **Linux**：`~/.local/share/SYK/SykAiDeck/Plugins`
>
> *小贴士*：从官方 Elgato Stream Deck 迁移时，直接从其 `Plugins` 目录中复制对应的 `*.sdPlugin` 文件夹即可。

### 第 2 步：将插件复制到 `Plugins` 目录
打开刚才的数据目录，进入其中的 **`Plugins`** 文件夹（如果没有则新建一个），将完整的 **`*.sdPlugin`** 插件文件夹复制进去。

请确保目录层级正确，`manifest.json` 必须直接位于 `.sdPlugin` 文件夹第一层：

```text
SykAiDeck/
└── Plugins/
    └── com.example.myplugin.sdPlugin/
        ├── manifest.json          ← 必须直接在这一层
        ├── ...
```

> **注意**：不要多套一层父文件夹（例如 `Plugins/MyPlugin/com.example.myplugin.sdPlugin/` 会导致无法识别）。

### 第 3 步：完全重启 SYK AI Deck
1. **完全退出**软件（如果开启了「关闭时最小化到托盘」，请右键系统托盘图标并选择 **退出**）。
2. 重新启动 **SYK AI Deck**。
3. 软件会自动加载 `Plugins` 目录下的所有插件，你可以在主界面右侧动作栏看到新增的插件分类与动作，也可以进入 **偏好设置 → 插件** 查看运行状态与实时日志。

![在偏好设置 → 插件中查看已加载的插件](../assets/prefs-plugins.png)

---

## 常见问题排查

- **复制后没有看到新插件动作**：
  - 确认已**完全退出托盘进程**后重新启动（仅点右上角 `×` 最小化到托盘不算重启）。
  - 检查 `Plugins/<插件名>.sdPlugin/manifest.json` 路径是否正确，没有多套一层文件夹。
- **插件列表显示已安装，但动作无法正常工作**：
  - 确认插件支持当前操作系统（例如部分插件仅包含 Windows `.exe` 而无 macOS / Linux 可执行文件）。
  - 若是 Node.js 类插件，确认插件所需的 Node.js 运行环境可用。
  - 打开 **偏好设置 → 插件** 查看底部 **实时插件日志** 获取具体报错信息（如需更详细日志，可在 **偏好设置 → 通用** 打开 **插件调试日志**）。
