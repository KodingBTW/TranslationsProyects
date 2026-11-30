::=====================================================
:: Dick Tracy (U) Spanish Patch Builder
::=====================================================
@echo off
title Dick Tracy (U) NES Spanish Patch Builder
color 0A
echo =====================================================
echo   Dick Tracy (U) NES Spanish Patch Builder
echo =====================================================
echo.
:: -----------
:: FILE PATHS
:: -----------
set ROM_ORG="Dick Tracy (USA).nes"
set ROM_ESP="Dick Tracy (ESP).nes"
set IPS_PATCH="Dick Tracy (ESP).ips"
set BPS_PATCH="Dick Tracy (ESP).bps"
:: --------------------
:: CREATE WORKING COPY
:: --------------------
if not exist %ROM_ORG% (
    echo ERROR: File %ROM_ORG% not found.
    echo Window will close...
	pause
    exit
)

echo [OK] Base ROM found
echo.

echo Creating working ROM...
copy /Y %ROM_ORG% %ROM_ESP% >nul
echo [OK] ROM copied
echo.
::=========
:: GFX
::=========
echo ================== GFX ============================
tools\bin_manager insert -r %ROM_ESP% -f "assets/main_fonts.bin" -o "91AF" -s "180"

tools\dicktracy_tileset_editor.py compress -f "assets/signs.bin" -c "build/signs_c.bin"
tools\bin_manager insert -r %ROM_ESP% -f "build/signs_c.bin" -o "C015" -s "DAD"

tools\dicktracy_tileset_editor.py compress -f "assets/signs_map.bin" -c "build/signs_map_c.bin"
tools\bin_manager insert -r %ROM_ESP% -f "build/signs_map_c.bin" -o "ACAD" -s "C8F"

echo [OK] All GFX inserted
echo.
::=========
:: Scripts
::=========
echo ================= SCRIPTS =========================
tools\dicktracy_texteditor.py insert -r %ROM_ESP% -f "script/main_script_esp.txt" -t "script/main_script_esp.tbl"
If errorlevel 1 pause
tools\string_format insert -m "2" -r %ROM_ESP% -f "script/items_esp.txt" -t "script/main_script_esp.tbl" -o "186FD" -s "84" -l "22"
If errorlevel 1 pause
echo [OK] All text scripts inserted
echo.

::=========
:: ASM
::=========
echo ================== ASM ============================
echo.
tools\asm6 asm/game_over_position.asm build/game_over_position.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/game_over_position.bin" -o "1EEBE" -q

tools\asm6 asm/main_menu_position.asm build/main_menu_position.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/main_menu_position.bin" -o "1F6EF" -q

tools\asm6 asm/main_menu_arrow_position.asm build/main_menu_arrow_position.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/main_menu_arrow_position.bin" -o "1F719" -q

tools\asm6 asm/items_counter_space.asm build/items_counter_space.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/items_counter_space.bin" -o "186EB" -q

tools\asm6 asm/door_map.asm build/door_map.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/door_map.bin" -o "955A" -q

tools\asm6 asm/pause_map.asm build/pause_map.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/pause_map.bin" -o "959F" -q

tools\asm6 asm/copyright.asm build/copyright.bin
tools\bin_manager insert -r %ROM_ESP% -f "build/copyright.bin" -o "1FFC1" -q
echo.
::=============
:: Create Patch
::=============
echo ================= PATCH ===========================
@echo on
tools\flips --create --ips %ROM_ORG% %ROM_ESP% %IPS_PATCH%
tools\flips --create --bps-linear %ROM_ORG% %ROM_ESP% %BPS_PATCH%
@echo off
echo.
echo ====================================================
echo   BUILD COMPLETED SUCCESSFULLY
echo ====================================================
echo.
pause