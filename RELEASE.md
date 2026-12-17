## Windows x64 下载

只需选择一个完整 ZIP。简体中文选 **Chinese-Simplified-zh-CN**，繁體中文選 **Chinese-Traditional-zh-TW**，English 选 **English**，日本語は **Japanese**。也可以选 **Auto-Language** 跟随浏览器语言。

完整解压到新文件夹，双击 `start_windows.bat`，拖入音频即可。普通音频无需额外安装。GitHub 自动生成的 Source code 不含运行环境。

## AV3A（Audio Vivid）

如果 M4A 报错含 `none (av3a / 0x61337661)`，先运行 `install_av3a.bat`。阅读许可后按 Y，从 GitHub 下载并校验约 70 MB 的工具和源码，在本机编译一次。随后重新启动程序。也可将现有 MOLAN-AV3A 命令行程序放在 `bin/molan-av3a.exe`。解码器单独安装，音乐留在本机。

7.1.4 音轨会混合为立体声 MP3。首次解码失败时尝试可用的备选音轨，未知编码显示更详细的信息。Linux 已验证真实 12 声道 M4A，Windows 安装尚未实机验证。

For AV3A M4A, run `install_av3a.bat` once or set `AV3A_PATH` to the MOLAN-AV3A CLI. 7.1.4 audio is downmixed to stereo. See the localized README for details.
