set ROM_ORG="../Dick Tracy (USA).nes"

..\tools\dicktracy_texteditor.py extract -r %ROM_ORG% -f "main_script_eng.txt" -t "main_script_eng.tbl"
..\tools\string_format extract -m "1" -r %ROM_ORG% -f "items_eng.txt" -t "main_script_eng.tbl" -o "186FD" -s "84" -b "00"
pause