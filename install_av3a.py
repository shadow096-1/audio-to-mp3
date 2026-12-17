"""Optional local build. Never run by the converter or during normal startup."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
REV = '1564bd332205bb46afee8c643776f833020b94b6'
SOURCE = 'https://codeload.github.com/baiji6/MOLAN-AV3A/zip/' + REV
SOURCE_HASH = 'c18d051491c196e3c3119427075cf79980ade3814eb8d37acd7c93bf3e1f71f9'
TOOLS = 'https://github.com/skeeto/w64devkit/releases/download/v2.12.1/w64devkit-x64-2.12.1.7z.exe'
TOOLS_HASH = '4b83a2d99084cd47a63d7845cfcf6cb21423a2b941ef59f7b17d152d82e3333a'


def download(url, path, limit, expected=None):
    print('Downloading', url, flush=True)
    with urllib.request.urlopen(url, timeout=90) as response, path.open('xb') as output:
        digest = hashlib.sha256()
        while chunk := response.read(1024 * 1024):
            if output.tell() + len(chunk) > limit:
                raise ValueError('Download too large')
            digest.update(chunk)
            output.write(chunk)
    if expected and digest.hexdigest() != expected:
        raise ValueError('Toolchain checksum mismatch')


def unpack(archive, root):
    # Verify all compilation inputs independently of GitHub ZIP timestamps.
    with zipfile.ZipFile(archive) as z:
        files = {}
        for item in z.infolist():
            name = item.filename.partition('/')[2]
            if name not in ('LICENSE', 'NOTICE', 'CMakeLists.txt') and not name.endswith(('.c', '.h')):
                continue
            if (not re.fullmatch(r'[A-Za-z0-9_./-]+', name) or '..' in name or
                    name.startswith('/') or item.file_size > 1000000 or len(files) >= 100):
                raise ValueError('Unexpected source path or size')
            files[name] = z.read(item)
    h = hashlib.sha256()
    for name, data in sorted(files.items()):
        h.update(name.encode() + b'\0' + hashlib.sha256(data).digest())
    if h.hexdigest() != SOURCE_HASH:
        raise ValueError('AV3A source checksum mismatch')
    for name, data in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def build(root, gcc, target):
    units = re.findall(r'^    (src/.*?\.c)\s*$', (root / 'CMakeLists.txt').read_text('utf8'), re.M)
    flags = [str(gcc), '-O2', '-DNDEBUG', '-fsigned-char', '-Iinclude']
    subprocess.run(flags + ['-DAVS3_NO_MAIN=1', '-Isrc/avs3Decoder/include',
                   '-Isrc/libavs3_common', '-Isrc/libavs3_debug', '-include',
                   'src/api/molan_av3a_quiet.h', '-c', *units], check=True, cwd=root)
    objs = [Path(unit).stem + '.o' for unit in units]
    subprocess.run(flags + ['cli/main.c', 'cli/mp4_extract.c', 'cli/wav_writer.c',
                   *objs, '-lm', '-o', target], check=True, cwd=root)


def main():
    if os.name != 'nt':
        raise SystemExit('Windows x64 only. On other systems set AV3A_PATH to the MOLAN-AV3A CLI.')
    target = ROOT / 'bin' / 'molan-av3a.exe'
    if target.exists():
        raise SystemExit('Already installed: ' + str(target))
    print('Optional Audio Vivid decoder. Downloads MOLAN-AV3A and w64devkit (~70 MB).')
    print('Review terms: https://github.com/baiji6/MOLAN-AV3A/blob/' + REV + '/LICENSE')
    if input('Build locally? [y/N] ').strip().lower() != 'y':
        return
    with tempfile.TemporaryDirectory(prefix='av3a-') as folder:
        root = Path(folder)
        download(SOURCE, root / 'src.zip', 4000000)
        unpack(root / 'src.zip', root)
        tools = root / 'tools.exe'
        download(TOOLS, tools, 72000000, TOOLS_HASH)
        subprocess.run([str(tools), '-y'], cwd=root, check=True)
        gcc = root / 'w64devkit' / 'bin' / 'gcc.exe'
        build(root, gcc, 'molan-av3a.exe')
        target.parent.mkdir(exist_ok=True)
        for name in ('NOTICE', 'LICENSE'):
            shutil.copyfile(root / name, target.with_name('MOLAN-AV3A-' + name + '.txt'))
        with (root / target.name).open('rb') as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst)
    print('Installed. Restart AudioToMP3 and retry the original M4A.')


if __name__ == '__main__':
    main()
