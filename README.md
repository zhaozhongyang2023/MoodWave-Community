# MoodWave Community

A standalone Steam Deck music player for Decky Loader. Start a local track from the Quick Access menu, close the panel to return to your game, and reopen it to pause, resume or change tracks. No account, cloud backend or music subscription required.

这是 MoodWave 的独立社区版。它沿用 Decky 面板和 ffplay 播放思路，重新实现了本地播放控制。没有接入商业版的账号、场景识别、推荐或语音服务。界面为中文。

**0.1.0 实验版** · 已在 macOS 上构建并用静音音频测试播放器，Steam Deck 游戏模式和音频输出待实机验证。

## 安装

1. Steam Deck 上需已有 Decky Loader，普通用户在插件运行环境中可通过 PATH 调用 ffplay。桌面模式可用 `ffplay -version` 初步检查。只安装了 ffmpeg 不一定有 ffplay。
2. 在开发机准备 Node.js 22、npm、Python 3.10+、ffplay、Bash 和 zip。在仓库根目录运行以下命令。

```sh
npm ci --ignore-scripts
npm test
bash package-plugin.sh
```

3. 将生成的 `moodwave-community.zip` 复制到 Deck。通过 Decky 的开发者选项从 ZIP 安装，插件名为 MoodWave Community。独立目录不会覆盖 MoodWave Deck Companion。
4. 将有权播放的本地音乐放入当前用户的 `~/Music/MoodWave`。支持 MP3、WAV、FLAC、OGG、M4A，实际解码取决于 ffplay。只读取顶层普通文件，忽略符号链接。
5. 按「…」打开 Decky，进入 MoodWave Community，选择「播放」。按文件名排序，上一首和下一首循环选曲。单曲结束后停止。卸载前可先点「停止」，卸载不会删除音乐。

## 开发与反馈

- `src/index.tsx` 调用 Decky RPC，每 5 秒刷新播放状态，回到面板时立即刷新。
- `main.py` 在用户会话内管理一个 ffplay 进程。播放器只接受 now、toggle、prev、next、stop 五种操作，不接收外部路径或命令。
- `npm run typecheck` 检查类型，`npm run build` 生成插件前端。测试使用临时 WAV 文件和 SDL 虚拟音频驱动，请用普通用户运行。
- 若桌面终端能播放而插件提示找不到 ffplay，请检查 Decky 服务的 PATH。反馈问题请附 SteamOS、Decky 和 ffplay 版本及复现步骤，去掉个人路径和账号信息。

## License

Project code is MIT licensed. The build includes @decky/api under its own LGPL license, with its source and license in the ZIP. FFmpeg/ffplay and Decky Loader are external prerequisites. No music or brand artwork is distributed here.
