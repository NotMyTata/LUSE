# LUSE.spec
# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_submodules

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[('prompts', 'prompts')],
    hiddenimports=[
        'pydantic_core._pydantic_core',
    ] + collect_submodules('uvicorn')
      + collect_submodules('server')
      + collect_submodules('ui'),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch',
        'sentence_transformers',
        'bert_score',
        'transformers',
        'scipy',
        'matplotlib',
        'pandas',
        'tkinter',
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='LUSE',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='LUSE',
)