@echo off
echo ========================================
echo       Mohsen Studio - Build EXE
echo ========================================

echo.
echo [1/3] تثبيت المكتبات...
pip install customtkinter pyinstaller

echo.
echo [2/3] بناء الـ EXE...
pyinstaller ^
    --onefile ^
    --windowed ^
    --name "MohsenStudio" ^
    --add-data "mohsen_studio.db;." ^
    main.py

echo.
echo [3/3] اكتمل البناء!
echo الملف موجود في مجلد: dist\MohsenStudio.exe
echo.
pause
