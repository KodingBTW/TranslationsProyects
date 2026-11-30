set ROM_ORG="../Dick Tracy (USA).nes"

..\tools\bin_manager extract -r %ROM_ORG% -f "main_fonts.bin" -o "91AF" -s "180"
..\tools\dicktracy_tileset_editor.py decompress -r %ROM_ORG% -f "signs.bin" -o "C015" -s "DAD"
..\tools\dicktracy_tileset_editor.py decompress -r %ROM_ORG% -f "signs_map.bin" -o "ACAD" -s "C8F"


pause