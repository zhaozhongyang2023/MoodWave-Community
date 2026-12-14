import asyncio
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from main import Plugin


class PlayerTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.player = Plugin()
        await self.player._main()
        self.player.folder = Path(tmp.name)
        self.addAsyncCleanup(self.player._unload)

    async def test_invalid_command(self):
        with self.assertRaises(ValueError):
            await self.player.control("../song")

    @patch("main.shutil.which", return_value=None)
    async def test_missing_player(self, _):
        self.assertIn("error", await self.player.control("toggle"))

    async def test_empty_library(self):
        (self.player.folder / "link.mp3").symlink_to(Path(__file__).resolve())
        self.assertIn("请将音乐", (await self.player.control("toggle"))["error"])

    @patch.dict(os.environ, SDL_AUDIODRIVER="dummy")
    async def test_playback(self):
        for name in ["A", "B"]:
            with wave.open(str(self.player.folder / (name + ".wav")), "wb") as out:
                out.setparams((1, 2, 16000, 0, "NONE", ""))
                out.writeframes(bytes(160000))
        call = self.player.control
        self.assertEqual((await call("toggle"))["title"], "A")
        proc = self.player.process
        await asyncio.sleep(0.7)
        self.assertTrue((await call("now"))["playing"])
        self.assertTrue((await call("toggle"))["paused"])
        self.assertTrue((await call("toggle"))["playing"])
        self.assertIs(self.player.process, proc)
        self.assertEqual((await call("next"))["title"], "B")
        self.assertIsNotNone(proc.returncode)
        self.assertEqual((await call("prev"))["title"], "A")
        await call("toggle")
        self.assertFalse((await call("stop"))["playing"])
        self.assertIsNone(self.player.process)
