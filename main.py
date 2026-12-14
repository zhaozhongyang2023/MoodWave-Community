"""Decky adapter for MoodWave's local ffplay transport."""
import asyncio
import os
from pathlib import Path
import signal
import shutil


class Plugin:
    async def _main(self):
        self.folder = Path.home() / "Music" / "MoodWave"
        self.lock = asyncio.Lock()
        self.process = None
        self.track = None
        self.paused = False

    async def _stop(self):
        proc = self.process
        if proc and proc.returncode is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
            await proc.wait()
        self.process = None
        self.paused = False

    async def _unload(self):
        async with self.lock:
            await self._stop()

    async def control(self, action):
        async with self.lock:
            if action not in ("now", "toggle", "prev", "next", "stop"):
                raise ValueError("Unknown player action")
            if action == "stop":
                await self._stop()
            if self.process and self.process.returncode is not None:
                failed = self.process.returncode != 0
                await self._stop()
                if failed and action == "now":
                    return {"error": "播放失败，请检查音频文件和输出设备"}
            if self.process and action == "toggle":
                self.process.send_signal(signal.SIGCONT if self.paused else signal.SIGSTOP)
                self.paused = not self.paused
            elif action in ("toggle", "prev", "next"):
                if os.geteuid() == 0:
                    return {"error": "请以普通用户运行插件"}
                player = shutil.which("ffplay")
                if not player:
                    return {"error": "未找到 ffplay"}
                tracks = sorted(p for p in self.folder.glob("*")
                                if p.suffix.lower() in (".mp3", ".wav", ".flac", ".ogg", ".m4a")
                                and not p.is_symlink() and p.is_file())
                if not tracks:
                    return {"error": "请将音乐放入 ~/Music/MoodWave"}
                index = tracks.index(self.track) if self.track in tracks else 0
                if self.track in tracks:
                    index += {"prev": -1, "next": 1, "toggle": 0}[action]
                await self._stop()
                self.track = tracks[index % len(tracks)]
                self.process = await asyncio.create_subprocess_exec(
                    player, "-nodisp", "-autoexit", "-loglevel", "error",
                    "-protocol_whitelist", "file,pipe", "-i", str(self.track),
                    stdin=asyncio.subprocess.DEVNULL)
            return {"title": self.track.stem if self.track else "",
                    "playing": bool(self.process) and not self.paused,
                    "paused": self.paused}
