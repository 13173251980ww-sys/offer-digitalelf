@echo off
setlocal
set "SCRIPT_DIR=%~dp0"

echo === Generate multi-resolution ICO ===
python -c "from PIL import Image; img = Image.open('%SCRIPT_DIR%src/main/icon.png'); img = img.convert('RGBA') if img.mode != 'RGBA' else img; sizes = [16, 24, 32, 48, 64, 128, 256]; images = [img.resize((s, s), Image.LANCZOS) for s in sizes]; images[0].save('%TEMP%/app_icon.ico', format='ICO', sizes=[(s, s) for s in sizes], append_images=images[1:]); print('ICO done')"

echo === Apply icon to exe ===
copy /Y "%SCRIPT_DIR%dist-electron\win-unpacked\Offer DigitalElf.exe" "%TEMP%\Offer DigitalElf.exe" >nul
"%APPDATA%\npm\node_modules\rcedit\bin\rcedit-x64.exe" "%TEMP%\Offer DigitalElf.exe" --set-icon "%TEMP%/app_icon.ico"
copy /Y "%TEMP%\Offer DigitalElf.exe" "%SCRIPT_DIR%dist-electron\win-unpacked\Offer DigitalElf.exe" >nul

echo === Rebuild NSIS installer ===
npx electron-builder --prepackaged "%SCRIPT_DIR%dist-electron\win-unpacked"

echo === Cleanup ===
del "%TEMP%\app_icon.ico" "%TEMP%\Offer DigitalElf.exe" 2>nul

echo === Done ===
