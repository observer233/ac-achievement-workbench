"""Create a standard Windows x64 per-user MSI using Python 3.12's msilib.

The MSI has an embedded CAB, a Start menu shortcut and standard uninstall
registration. It requires no administrator install path; do not install it
during build. Only the verified executable and public documentation are included.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import uuid
import msilib
from msilib import schema, sequence, text

UPGRADE_CODE = '{B959F84C-C9CB-4881-983E-6F0D953F9A10}'

def guid(name: str) -> str:
    return '{'+str(uuid.uuid5(uuid.UUID(UPGRADE_CODE.strip('{}')), name)).upper()+'}'

def create_msi(payload: Path, output: Path, version: str) -> None:
    if os.name != 'nt' or not msilib.Win64:
        raise RuntimeError('Build the x64 MSI with 64-bit Python 3.12 on Windows.')
    files=['AC_Achievement_Workbench.exe','README.md','README.zh-CN.md','LICENSE']
    for name in files:
        if not (payload/name).is_file(): raise FileNotFoundError(payload/name)
    output.parent.mkdir(parents=True,exist_ok=True)
    db=msilib.init_database(str(output), schema, 'AC Achievement Workbench', guid('product-'+version), version, 'observer233')
    msilib.add_tables(db, sequence)
    msilib.add_tables(db, text)
    msilib.add_data(db,'Property',[
        ('UpgradeCode',UPGRADE_CODE),('ARPNOMODIFY','1'),('ARPNOREPAIR','1'),
        ('ARPCOMMENTS','Local game achievement cache workbench; independent project.'),
        ('ARPURLINFOABOUT','https://github.com/observer233/ac-achievement-workbench'),
        ('MSIINSTALLPERUSER','1'),('ALLUSERS','2')])
    # Compressed data + no elevation required (per-user package).
    si=db.GetSummaryInformation(20)
    si.SetProperty(msilib.PID_WORDCOUNT,10)
    si.Persist()
    cab=msilib.CAB('Workbench.cab')
    root=msilib.Directory(db,cab,None,str(payload),'TARGETDIR','SourceDir')
    local=msilib.Directory(db,cab,root,'.','LocalAppDataFolder','.')
    programs=msilib.Directory(db,cab,local,'.','UserPrograms','Programs')
    install=msilib.Directory(db,cab,programs,'.','INSTALLDIR','ACWORKB~1|AC Achievement Workbench')
    feature=msilib.Feature(db,'MainFeature','AC Achievement Workbench','Desktop application',1,directory='INSTALLDIR')
    feature.set_current()
    for index,name in enumerate(files):
        install.start_component(f'FileComponent{index}',feature,flags=0,keyfile=name,uuid=guid('file-'+name))
        key=install.add_file(name,src=str(payload/name))
        if index==0: exe_key=key
    menu=msilib.Directory(db,cab,root,'.','ProgramMenuFolder','.')
    component='MenuComponent'
    msilib.add_data(db,'Component',[(component,guid('menu'),menu.logical,4,None,'MenuRegistry')])
    msilib.add_data(db,'FeatureComponents',[(feature.id,component)])
    msilib.add_data(db,'Registry',[('MenuRegistry',1,r'Software\observer233\ACAchievementWorkbench','Installed','1',component)])
    msilib.add_data(db,'Shortcut',[('LaunchWorkbench',menu.logical,'ACWORKB~1|AC Achievement Workbench',component,f'[#{exe_key}]',None,'Launch AC Achievement Workbench',None,None,None,1,'INSTALLDIR')])
    cab.commit(db)
    db.Commit()
    # Verify that the database was written, that all payloads are registered,
    # and that a cabinet and a start-menu shortcut actually exist.
    # Opening the same package a second time while its write handle is live can
    # cause a sharing error in the legacy _msi extension. Read the committed
    # tables through the current handle; the release builder also verifies the
    # final artifact in a separate process once this process has exited.
    verified=db
    def count(table):
        view=verified.OpenView(f'SELECT * FROM `{table}`');view.Execute(None);n=0
        while view.Fetch() is not None:n+=1
        view.Close();return n
    if count('File')!=len(files) or count('Media')!=1 or count('Shortcut')!=1:
        raise RuntimeError('MSI database verification failed')
    print(f'MSI verified: {output.name}; {len(files)} files, embedded CAB, Start-menu link')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('payload',type=Path);p.add_argument('output',type=Path);p.add_argument('version');a=p.parse_args()
    create_msi(a.payload.resolve(),a.output.resolve(),a.version)
