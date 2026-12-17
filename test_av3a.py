"""Synthetic inputs only. No private music is required by the test suite."""
import os
from pathlib import Path
import shutil
import subprocess
import unittest
from unittest.mock import patch
import tempfile
import json
import struct

import converter


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg required')
class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / '输出'
        self.source = self.root / '测试.m4a'

    def make_m4a(self, tracks=1):
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'sine=d=1',
                        *(['-map', '0:a'] * tracks), '-c:a', 'aac', str(self.source)], check=True)
        data = self.source.read_bytes().replace(b'mp4a', b'av3a', 1).replace(b'esds', b'free', 1)
        self.source.write_bytes(data)

    def check_output(self):
        target = converter.convert_one(self.source, self.out)
        info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                                   '-of', 'json', str(target)]))['streams'][0]
        self.assertEqual(info['codec_name'], 'mp3')
        self.assertGreater(float(info['duration']), 0.95)
        return info

    def test_alternate_track(self):
        self.make_m4a(2)
        self.check_output()

    def test_unknown_wave(self):
        self.source = self.root / 'bad.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'sine=d=1', str(self.source)], check=True)
        data = bytearray(self.source.read_bytes())
        struct.pack_into('<H', data, 20, 0xdead)
        self.source.write_bytes(data)
        with self.assertRaisesRegex(converter.ConversionError, '(?i)0xdead'):
            converter.convert_one(self.source, self.out)
        self.assertFalse(list(self.out.iterdir()))

    def test_missing_decoder(self):
        self.make_m4a()
        with patch.dict(os.environ, AV3A_PATH=str(self.root / 'missing.exe')):
            with self.assertRaisesRegex(converter.ConversionError, 'install_av3a.bat'):
                converter.convert_one(self.source, self.out)
        self.assertFalse(list(self.out.iterdir()))

    def test_12_channel_downmix(self):
        self.make_m4a()
        original = self.source.read_bytes()
        run = converter.run_checked_audio_command

        def mock_decoder(cmd, *args, **kwargs):
            if cmd[1] == 'decode':
                self.assertEqual(cmd[2:], ['input.m4a', 'av3a.wav'])
                subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                                'sine=d=1', '-af', 'pan=0xfff|c10=c0|c11=c0', '-bitexact', cmd[-1]],
                               cwd=kwargs['cwd'], check=True)
                return
            return run(cmd, *args, **kwargs)

        with patch.dict(os.environ, AV3A_PATH=__file__), patch.object(
                converter, 'run_checked_audio_command', mock_decoder):
            self.assertEqual(self.check_output()['channels'], 2)
        self.assertEqual(original, self.source.read_bytes())
        audio = subprocess.check_output(['ffmpeg', '-v', 'error', '-i',
                                         str(next(self.out.glob('*.mp3'))), '-f', 's16le', '-'])
        self.assertTrue(any(audio))


if __name__ == '__main__':
    unittest.main()
