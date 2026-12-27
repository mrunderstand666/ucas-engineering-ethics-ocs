# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from runpy import run_path
from sysconfig import get_platform

if get_platform() != 'win-amd64':
    raise SystemExit('Use Windows x64 Python to build the Windows x64 executable.')

from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable,
    VarFileInfo, VarStruct, VSVersionInfo,
)

root = Path(SPECPATH)
version = run_path(str(root / 'bank_server.py'))['VERSION']
name = f'OCS-Local-Question-Bank-v{version}-windows-x64'
icon = str(root / 'assets' / 'app.ico')
win_version = tuple(map(int, version.split('.'))) + (0,)
version_info = VSVersionInfo(
    ffi=FixedFileInfo(filevers=win_version, prodvers=win_version),
    kids=[
        StringFileInfo([StringTable('080404B0', [
            StringStruct('FileDescription', '工程伦理（玉泉路）OCS 本地题库'),
            StringStruct('FileVersion', f'{version}.0'),
            StringStruct('OriginalFilename', f'{name}.exe'),
            StringStruct('ProductName', 'OCS 本地题库'),
            StringStruct('ProductVersion', f'{version}.0'),
        ])]),
        VarFileInfo([VarStruct('Translation', [0x0804, 1200])]),
    ],
)

a = Analysis(
    [str(root / 'gui.py')], pathex=[str(root)], binaries=[],
    datas=[
        (str(root / 'seed.json'), '.'),
        (str(root / 'assets' / 'bridge.png'), 'assets'),
        (icon, 'assets'),
    ], hiddenimports=[],
    hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[],
    noarchive=False, optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name=name, icon=icon, version=version_info,
    debug=False, bootloader_ignore_signals=False,
    strip=False, upx=True, upx_exclude=[], runtime_tmpdir=None,
    console=False, disable_windowed_traceback=False,
)
