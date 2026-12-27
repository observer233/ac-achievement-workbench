"""Reproducible Windows release builder; explicit safe source-file allowlist."""
from __future__ import annotations
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
from ac_workbench import VERSION

ROOT=Path(__file__).resolve().parent
SOURCE_FILES=(
    'ac_workbench.py','i18n.py','achievements.json','achievement_localization.py','achievement_translations.json','test_localization.py','test_workbench.py',
    'steam_bridge.py','steam_mode_gui.py','test_steam_bridge.py',
    'README.md','README.zh-CN.md','LICENSE','CHANGELOG.md','CONTRIBUTING.md',
    'requirements-build.txt','build_release.py','package_msi.py','run.cmd',
    '.gitignore','docs/compatibility.md','docs/achievement-localization.md','docs/brand.svg',
    '.github/workflows/release.yml','.github/workflows/release-docs.yml','.github/ISSUE_TEMPLATE/bug_report.yml',
    'docs/generate_tutorials.ps1','docs/generate_steam_tutorials.ps1','docs/generate_localization_tutorials.ps1','docs/prepare_release_notes.py','docs/tutorials/README.md',
)

# Versioned documentation is part of the offline source distribution. Keep the
# allowed locations and file types narrow to avoid packaging private user data.
DOCUMENTATION_FILES = tuple(p.relative_to(ROOT).as_posix() for pattern in (
    'docs/languages/README.*.md', 'docs/releases/*.md', 'docs/tutorials/v*/*.png', 'docs/tutorials/v*/guide.*.md'
) for p in sorted(ROOT.glob(pattern)) if p.is_file() and not p.is_symlink())

def make_zip(target:Path, pairs):
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for file,arc in pairs:z.write(file,arcname=arc)
    with zipfile.ZipFile(target) as z:
        if z.testzip() is not None: raise RuntimeError(f'Zip failed verification: {target}')

def main():
    p=argparse.ArgumentParser();p.add_argument('--source-only',action='store_true');a=p.parse_args()
    dist=ROOT/'dist';dist.mkdir(exist_ok=True)
    label=f'AC-Achievement-Workbench-v{VERSION}'
    source=dist/f'{label}-source.zip'
    make_zip(source,((ROOT/name,f'{label}-source/{name}') for name in (*SOURCE_FILES, *DOCUMENTATION_FILES)))
    artifacts=[source]
    if not a.source_only:
        if os.name!='nt':raise RuntimeError('Windows EXE and MSI must be built on Windows.')
        payload=ROOT/'build_release_payload';payload.mkdir(exist_ok=True)
        build=ROOT/'build_release_work';build.mkdir(exist_ok=True)
        run=[sys.executable,'-m','PyInstaller','--noconfirm','--onefile','--windowed','--name','AC_Achievement_Workbench',
             '--add-data',str(ROOT/'achievements.json')+';.', '--add-data',str(ROOT/'achievement_translations.json')+';.', '--distpath',str(payload),'--workpath',str(build),'--specpath',str(build),str(ROOT/'ac_workbench.py')]
        subprocess.run(run,check=True,cwd=ROOT)
        exe=payload/'AC_Achievement_Workbench.exe'
        subprocess.run([str(exe),'--smoke','--lang','en'],check=True,timeout=60)
        subprocess.run([str(exe),'--smoke','--lang','zh'],check=True,timeout=60)
        for name in ('README.md','README.zh-CN.md','LICENSE'):shutil.copyfile(ROOT/name,payload/name)
        standalone=dist/f'{label}-windows-x64.exe';shutil.copyfile(exe,standalone)
        portable=dist/f'{label}-windows-x64-portable.zip'
        make_zip(portable,((payload/name,f'{label}/{name}') for name in ('AC_Achievement_Workbench.exe','README.md','README.zh-CN.md','LICENSE')))
        installer=dist/f'{label}-windows-x64.msi'
        subprocess.run([sys.executable,str(ROOT/'package_msi.py'),str(payload),str(installer),VERSION],check=True)
        subprocess.run([sys.executable,'-c',
            'import msilib,sys;db=msilib.OpenDatabase(sys.argv[1],msilib.MSIDBOPEN_READONLY);v=db.OpenView("SELECT * FROM File");v.Execute(None);assert v.Fetch() is not None;v.Close();print("MSI reopened successfully")',str(installer)],check=True)
        artifacts.extend((standalone,portable,installer))
    verify=dist/'SHA256SUMS.txt'
    verify.write_text(''.join(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n' for path in artifacts),encoding='utf-8')
    for path in (*artifacts,verify):print(f'{path.name}: {path.stat().st_size:,} bytes')

if __name__=='__main__':main()
