# Dick Tracy NES text editor v0.1
# 04-08-2026
# ROM require header
import argparse
import sys
import re
import os
from collections import Counter

DICTIONARY = [
    0x20,0x45,0x54,0x4F,0x41,0x49,0x4E,0x52,
    0x53,0x48,0x0A,0x4C,0x59,0x43,0x42,0x55,
    0x44,0x47,0x4D,0x50,0x46,0x27,0x4B,0x2C,
    0x57,0x21,0x26,0x2E,0x56,0x4A,0x3A,0x58,
    0x31,0x2D,0x3F,0x30,0x32,0x35,0x37,0x34,
    0x39,0x36,0x5A,0x24,0x33,0x38,0x2B,0x3D
]

def hex_dump(data, start=0x15C00, width=16):
    for i in range(0, len(data), width):
        chunk = data[i:i+width]
        hex_part = " ".join(f"{b:02X}" for b in chunk)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"{start+i:06X}  {hex_part:<48}  {ascii_part}")

class CustomArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        print(f"\nError: {message}\n")
        self.show_help()
        sys.exit(1)

    def print_help(self):
        self.show_help()

    @staticmethod
    def show_help():
        print("+----------------------------------------------")
        print("| Dick Tracy NES Editor by koda v0.1")
        print("+----------------------------------------------")
        print("| Usage:")
        print("|   extract      Extract from ROM")
        print("|   insert       Insert to ROM")
        print("|   help         Show this message.")
        print("+----------------------------------------------")
        print("| Extract:")
        print("|  -r <path>     Path to the ROM file")
        print("|  -f <path>     Output file")
        print("|  -t <path>     Table file path")
        print("|  --no-comments No comments")
        print("|")
        print("| Insert:")
        print("|  -r <path>     Path to the ROM file")
        print("|  -f <path>     Input file")
        print("|  -t <path>     Table file path")
        print("|  --fill <hex>  Fill free space (default=FF)")
        print("+---------------------------------------------")
        sys.exit(1)
        
class BitReader:
    def __init__(self, data):
        self.data = data
        self.byte_pos = 0
        self.bit_count = 0
        self.shift_reg = 0

    def read_bit(self):
        if self.bit_count == 0:
            if self.byte_pos >= len(self.data):
                raise EOFError("End of bitstream")
            self.shift_reg = self.data[self.byte_pos]
            self.byte_pos += 1
            self.bit_count = 8

        bit = (self.shift_reg & 0x80) >> 7
        self.shift_reg = (self.shift_reg << 1) & 0xFF
        self.bit_count -= 1
        return bit

    def align_to_byte(self):
        self.bit_count = 0
        self.shift_reg = 0

    def read_bits(self, n):
        value = 0
        for _ in range(n):
            value = (value << 1) | self.get_bit()
        return value
    
class BitWriter:
    def __init__(self):
        self.data = bytearray()
        self.bitbuf = 0
        self.bitcount = 0

    def put_bit(self, bit):
        self.bitbuf = (self.bitbuf << 1) | bit
        self.bitcount += 1

        if self.bitcount == 8:
            self.data.append(self.bitbuf & 0xFF)
            self.bitbuf = 0
            self.bitcount = 0
            
    def align_byte(self):
        if self.bitcount > 0:
            self.data.append(self.bitbuf << (8 - self.bitcount))
            self.bitbuf = 0
            self.bitcount = 0

    def write_byte(self, value):
        self.align_byte()
        self.data.append(value & 0xFF)
        
    def flush(self):
        if self.bitcount > 0:
            self.data.append(self.bitbuf << (8 - self.bitcount))
            self.bitbuf = 0
            self.bitcount = 0

class Decompress:
    def __init__(self):
        pass

    def read_tbl(self, tbl_file):
        """
        Parameters:
            tbl_file (str): The path to the .tbl file.

        Returns:
            char_table (dict): A dictionary with the table map.
        """               
        char_table = {}
        
        with open(tbl_file, "r", encoding="UTF-8") as f:
            for line in f:
                if not line or line.startswith(";") or line.startswith("/"):
                    continue  
                if "=" in line:
                    hex_value, chars = line.split("=", 1)
                    try:
                        if len(hex_value.replace(" ", "")) % 2 != 0:
                            print(f"Warning: '{hex_value}' is invalid! Skipped.")
                            continue
                        byte_key = bytes.fromhex(hex_value)
                        char_table[byte_key] = chars.strip("\n")
                    except ValueError:
                        print(f"Warning: '{hex_value}' is invalid! Skipped.")
                        continue
        return char_table

    def read_rom(self, rom_file, start_address, size):
        """
        Parameters:
            rom_file (str): The path to the ROM file.
            start_address (int): The starting position in the file to read from.
            size (int): The number of bytes to read.

        Returns:
            bytes: The data read from the ROM file.
        """
        try:
            with open(rom_file, "rb") as f:
                f.seek(start_address)
                data = f.read(size)
            return data
        except ValueError:
            return

    def read_bits(self, br, n):
        value = 0
        for _ in range(n):
            value = (value << 1) | br.read_bit()
        return value

    def decompress_text(self, data, dictionary, tbl):
        br = BitReader(data)

        lines = []
        output = []

        try:
            while True:
                base = 0
                accum = 0
                x = 3

                if br.read_bit() == 1:
                    base = 0x08
                    if br.read_bit() == 1:
                        base = 0x10
                        x = 5

                while x > 0:
                    accum = (accum << 1) | br.read_bit()
                    x -= 1

                index = base + accum

                byte = dictionary[index]

                if byte == 0x0A:
                    output.append("<END>")
                    lines.append("".join(output))
                    output = []
                    br.align_to_byte()
                    continue

                char = tbl.get(bytes([byte]), f"[{byte:02X}]")
                output.append(char)

        except EOFError:
            if output:
                lines.append("".join(output))

        return lines
    
    def write_output(self, outfile, lines, no_comments=False):
        offset = [0x00000000]
        with open(outfile, 'w', encoding='utf-8') as f:
            for i, line in enumerate(lines):
                f.write(f"@{i+1}\n")
                if not no_comments:
                    f.write(f";{{{line}}}\n")
                f.write(f"{line}\n")
                f.write("|\n")
        
class Compress:
    def __init__(self):
        pass

    def read_script(self, file):
        """
        Parameters:
            file (str): The path to the file to read.

        Returns:
            list: A list of strings, each representing a line of text from the file.
        """
        with open(file, "r", encoding='UTF-8') as f:
            script = []
            for line in f:
                line = line.rstrip('\n')
                if line.startswith(";") or line.startswith("@") or line.startswith("|"):
                    continue
                script.append(line)
        return script

    def read_inverted_tbl(self, tbl_file):
        """
        Parameters:
            tbl_file (str): The path to the .tbl file.
        
        Returns:
            tuple: Contains:
                - char_table (dict): A dictionary where keys are byte characters or sequences.
                - chars_lengths (set): Set array with chain char lengths.
        """
        char_table = {}
        chars_lengths = set()

        with open(tbl_file, "r", encoding="UTF-8") as f:
            for line in f:
                if not line or line.startswith(";") or line.startswith("/"):
                    continue
                if "=" in line:
                    hex_value, chars = line.split("=", 1)
                    chars = chars.strip('\n')
                    try:
                        if len(hex_value) % 2 != 0:
                            print(f"Warning: '{hex_value}' is invalid! Skipped.")
                            continue
                        byte_key = bytes.fromhex(hex_value)
                        char_table[chars] = byte_key
                        chars_lengths.add(len(chars))
                    except ValueError:
                        print(f"Warning: '{hex_value}' is invalid! Skipped.")
                        continue        
        chars_lengths = sorted([l for l in chars_lengths if l > 0], reverse=True)
        return char_table, chars_lengths

    def build_dictionary(self, script, tbl, chars_lengths):
        counter = Counter()
        encoded_lines = []

        for line in script:

            pos = 0
            encoded = []

            while pos < len(line):

                found = False


                for length in chars_lengths:

                    token = line[pos:pos+length]

                    if token in tbl:
                        b = tbl[token][0]
                        encoded.append(b)
                        counter[b] += 1
                        pos += length
                        found = True
                        break

                if found:
                    continue

                raise ValueError(f"Token desconocido: {line[pos:]}")

            encoded_lines.append(encoded)

        sorted_bytes = [b for b, _ in counter.most_common()]

        dictionary = sorted_bytes[:48]
        excluded = sorted_bytes[48:]

        if excluded:
            print(
                f"Error: Too much different characters in script. Max: 48\n"
                f"{len(excluded)} symbol(s) with less aparitions:"
            )

            for b in excluded:
                if b == 0x0A:
                    text = "<END>"
                elif 32 <= b <= 126:
                    text = f"'{chr(b)}'"
                else:
                    text = f"<{b:02X}>"

                print(f"  {b:02X}  {text}")
            sys.exit(1)
        
        while len(dictionary) < 48:
            dictionary.append(0xFF)

        return encoded_lines, dictionary

    def compress_script(self, encoded_lines, dictionary):
        
        dictionary_index = {b: i for i, b in enumerate(dictionary)}

        compressed_data = bytearray()
        line_sizes = []

        for line in encoded_lines:

            bw = BitWriter()

            for byte in line:

                if byte not in dictionary_index:
                    raise ValueError(f"Byte ${byte:02X} not found in dictionary.")

                index = dictionary_index[byte]

                if index < 8:

                    bw.put_bit(0)

                    for i in range(2, -1, -1):
                        bw.put_bit((index >> i) & 1)

                elif index < 16:

                    bw.put_bit(1)
                    bw.put_bit(0)

                    value = index - 8

                    for i in range(2, -1, -1):
                        bw.put_bit((value >> i) & 1)

                else:

                    bw.put_bit(1)
                    bw.put_bit(1)

                    value = index - 16

                    for i in range(4, -1, -1):
                        bw.put_bit((value >> i) & 1)

            bw.align_byte()

            compressed_data.extend(bw.data)
            line_sizes.append(len(bw.data))

        return compressed_data, line_sizes

    def create_pointers(self, line_sizes):
        """
        Parameters:
            line_sizes (list[int]): Tamaño de cada línea comprimida.

        Returns:
            tuple:
                ptr_table (bytearray)
                size (int)
        """

        ptr_table = bytearray()

        for size in line_sizes:
            if size > 0xFF:
                ptr_table.append(0xFF)
            else:
                ptr_table.append(size)

        return ptr_table, len(ptr_table)
        
    def write_rom(self, rom_file, start_offset, original_size, data, fill_free_space, fill_free_space_byte):
        free_space = int(original_size) - len(data)
        if fill_free_space:
            filled_data = data + fill_free_space_byte * free_space
        else:
            filled_data = data    
        with open(rom_file, "r+b") as f: 
            f.seek(start_offset)
            f.write(filled_data)
        return free_space

def main():
    parser = CustomArgumentParser()

    subparsers = parser.add_subparsers(dest="command")

    # --- extract ---
    extract_parser = subparsers.add_parser("extract")
    extract_parser.add_argument("-r", "--rom-file", required=True)
    extract_parser.add_argument("-f", "--out-file", required=True)
    extract_parser.add_argument("-t", "--tbl-file", required=True)
    extract_parser.add_argument("--no-comments", action="store_true", default=False)
    
    # --- insert ---
    insert_parser = subparsers.add_parser("insert")
    insert_parser.add_argument("-r", "--rom-file", required=True)
    insert_parser.add_argument("-f", "--in-file", required=True)
    insert_parser.add_argument("-t", "--tbl-file", required=True)
    insert_parser.add_argument("--fill", nargs='?', type=lambda x: int(x, 16) if x else 0xFF)

    args = parser.parse_args()

    # --- constants ---
    HEADER = 0x10
    CHARMAP_OFFSET = 0x4001 + HEADER
    CHARMAP_END_OFFSET = 0x4030 + HEADER
    CHARMAP_SIZE = CHARMAP_END_OFFSET - CHARMAP_OFFSET + 1
    PTR_TABLE_OFFSET = 0x4031 + HEADER
    PTR_TABLE_END_OFFSET = 0x40D1 + HEADER
    PTR_TABLE_SIZE = PTR_TABLE_END_OFFSET - PTR_TABLE_OFFSET + 1
    TEXT_OFFSET = 0x40D2 + HEADER
    TEXT_END_OFFSET = 0x4E19 + HEADER
    TEXT_SIZE = TEXT_END_OFFSET - TEXT_OFFSET + 1
    BASE = 0x00 + HEADER 
    FIRST_POINTER = 0x00

    if args.command == "extract":
        # Call object
        decompress = Decompress()
        # Read ROM
        rom = decompress.read_rom(args.rom_file, TEXT_OFFSET, TEXT_SIZE)
        # Read TBL
        tbl = decompress.read_tbl(args.tbl_file)
        # Decompress
        decompress_text = decompress.decompress_text(rom, DICTIONARY, tbl)
        # Write out file
        name, ext = os.path.splitext(args.out_file)
        decompress.write_output(name + ext, decompress_text, args.no_comments)
        print(f"Decompressed to file {name + ext}")
    
    elif args.command == "insert":
        # Fill option
        if args.fill is None:
            fill_free_space = False
            fill_free_space_byte = None
        else:
            fill_free_space = True
            fill_free_space_byte = bytes([args.fill])
        # Call class
        compress = Compress()
        # Read script
        name, ext = os.path.splitext(args.in_file)
        file = name + ext
        script = compress.read_script(file)

        # Read TBL
        tbl, chars_lengths = compress.read_inverted_tbl(args.tbl_file)

        # Build encoded text and new dictionary
        encoded_lines, new_dictionary = compress.build_dictionary(script, tbl, chars_lengths)

        # Compress text
        script_compressed, line_sizes = compress.compress_script(encoded_lines, new_dictionary)

        # Create pointer table
        ptr_table_raw, ptr_table_size = compress.create_pointers(line_sizes)

        # Check available space
        if len(script_compressed) > TEXT_SIZE:
            print(
                f"{file} is bigger than the original size "
                f"by {len(script_compressed) - TEXT_SIZE} bytes.\n"
            )
            sys.exit(1)

        if ptr_table_size > PTR_TABLE_SIZE:
            print(
                f"Pointer table is bigger than the original size "
                f"by {ptr_table_size - PTR_TABLE_SIZE} bytes.\n"
            )
            sys.exit(1)

        # Write dictionary (48 bytes)
        compress.write_rom(
            args.rom_file,
            CHARMAP_OFFSET,
            CHARMAP_SIZE,
            bytearray(new_dictionary),
            fill_free_space,
            fill_free_space_byte
        )

        # Write compressed text
        free_space_script = compress.write_rom(
            args.rom_file,
            TEXT_OFFSET,
            TEXT_SIZE,
            script_compressed,
            fill_free_space,
            fill_free_space_byte
        )

        # Write pointer table
        compress.write_rom(
            args.rom_file,
            PTR_TABLE_OFFSET,
            PTR_TABLE_SIZE,
            ptr_table_raw,
            fill_free_space,
            fill_free_space_byte
        )

        print(f"{file} written to {args.rom_file}")
        print(f"Free space: {free_space_script} bytes.\n")
            
if __name__ == "__main__":
    main()
