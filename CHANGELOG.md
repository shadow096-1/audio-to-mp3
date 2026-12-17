# Changelog

## v1.1.1 — 2026-12-17

- 修复第一条音轨编码为 none 时的转换失败。扩大探测范围，存在唯一可用备选音轨时自动重试。
- 新增可选 MOLAN-AV3A 解码器接口和 Windows x64 本地安装脚本。AV3A M4A 的 7.1.4 音频混合为立体声 MP3，保留常用文字标签。
- 无法识别的输入显示音轨信息。增加四种语言提示及音轨选择、缺少解码器、声道混合、未知 WAV 的回归测试。
- Linux 已验证真实 44.1 kHz、832 kbps、12 声道 AV3A 样本。Windows 安装脚本尚未实机验证。

## v1.1.0 — 2026-10-20

- 新增简体中文、繁体中文、英语、日语，包含界面、转换状态、提示及应用报错。
- 首次按浏览器语言选择，提供即时切换；重启后保留语言偏好。
- 切换语言时保留转换任务、码率和输入中的 ekey。
- 命令行新增 `--lang`、`AUDIO_TO_MP3_LANG` 与 `--version`。
- 补充四种语言的使用说明和多语言自动检查。
- 完整 Windows x64 懒人包继续内置 Python、FFmpeg、Xiph FLAC 及第三方许可。

Validation: 40 Python tests plus offline JavaScript UI behavior checks on Linux. Native Windows / QQ Music session access and real-browser layout have not been verified. MP3 is lossy; format and platform compatibility limitations still apply.
