@echo off
echo ============================================
echo   Building SpamSmsTool.exe with PyInstaller
echo ============================================

REM Clean previous build
if exist dist\SpamSmsTool.exe del /f dist\SpamSmsTool.exe
if exist build rmdir /s /q build

REM Build EXE
pyinstaller ^
  --onefile ^
  --noconsole ^
  --name SpamSmsTool ^
  --add-data "src;src" ^
  --add-data "config.json;." ^
  --add-data "proxies.txt;." ^
  --hidden-import customtkinter ^
  --hidden-import darkdetect ^
  --hidden-import loguru ^
  --hidden-import httpx ^
  --hidden-import playwright ^
  --hidden-import src.vn ^
  --hidden-import src.vn.longchau ^
  --hidden-import src.vn.bhx ^
  --hidden-import src.vn.pharmacity ^
  --hidden-import src.vn.tgdd ^
  --hidden-import src.vn.dienmayxanh ^
  --collect-all customtkinter ^
  gui.py

if exist dist\SpamSmsTool.exe (
  echo.
  echo ✅ BUILD THANH CONG!
  echo    File: dist\SpamSmsTool.exe
  for %%A in (dist\SpamSmsTool.exe) do echo    Size: %%~zA bytes
) else (
  echo.
  echo ❌ BUILD THAT BAI - xem log tren
)

pause
