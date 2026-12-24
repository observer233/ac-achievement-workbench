@echo off
cd /d "%~dp0"
py -3.12 ac_workbench.py %*
if errorlevel 1 pause
