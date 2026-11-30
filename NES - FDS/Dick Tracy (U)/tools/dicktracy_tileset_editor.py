## Dick Tracy Tileset Editor
## A simple RLE
import argparse
import sys
import os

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
        print("| Dick Tracy Tileset Editor by koda v0.1")
        print("+----------------------------------------------")
        print("| Usage:")
        print("|   extract      Extract from ROM")
        print("|   insert       Insert to ROM")
        print("|   help         Show this message.")
        print("+----------------------------------------------")
        print("| decompress:")
        print("|  -r <path>     Path to the ROM file")
        print("|  -f <path>     Output file")
        print("|  -o <hex>      Start offset")
        print("|  -s <hex>      Block size")
        print("|")
        print("| compress:")
        print("|  -f <path>     File to compress")
        print("|  -c <path>     Compressed file")
        print("+---------------------------------------------")
        sys.exit(1)

def decompress_rle(data):
    output = bytearray()
    pos = 0

    while pos < len(data):
        control = data[pos]
        pos += 1

        count = control & 0x7F

        if control & 0x80:
            output.extend(data[pos:pos + count])
            pos += count

        else:
            value = data[pos]
            pos += 1
            output.extend([value] * count)

    return output

def compress_rle(data):
    output = bytearray()
    pos = 0

    while pos < len(data):
        run_length = 1

        while (pos + run_length < len(data) and
               data[pos + run_length] == data[pos] and
               run_length < 127):
            run_length += 1

        if run_length >= 3:
            output.append(run_length)
            output.append(data[pos])
            pos += run_length
            continue

        literal_start = pos
        literal_length = 0

        while pos < len(data) and literal_length < 127:
            next_run = 1

            while (pos + next_run < len(data) and
                   data[pos + next_run] == data[pos] and
                   next_run < 3):
                next_run += 1

            if next_run >= 3:
                break

            pos += 1
            literal_length += 1

        output.append(0x80 | literal_length)
        output.extend(data[literal_start:literal_start + literal_length])

    return output

def hexdump(data, label, width=16):
    print(f"\n[{label}] ({len(data)} bytes)")
    for i in range(0, len(data), width):
        chunk = data[i:i + width]
        hex_part = " ".join(f"{b:02X}" for b in chunk)
        print(f"{i:04X}: {hex_part}")
     
def read_rom(rom_file, addr, size):
    with open(rom_file, 'rb') as f:
        f.seek(addr)
        data = f.read(size)
        return data

def export_data(out_file, data):
    with open(out_file, 'wb') as f:
        f.write(data)
        return len(data)

def import_data(file):
    with open(file, "rb") as f:
        data = f.read()
    return data

def main():
    parser = CustomArgumentParser(add_help=False)
    subparsers = parser.add_subparsers(dest='command', required=True)

    # Extract command
    extract_parser = subparsers.add_parser('decompress')
    extract_parser.add_argument('-r', '--rom', required=True)
    extract_parser.add_argument('-f', '--out-file', required=True)
    extract_parser.add_argument('-o', '--start-offset', required=True, type=lambda x: int(x, 16))
    extract_parser.add_argument('-s', '--size', required=True, type=lambda x: int(x, 16))

    # Insert command
    insert_parser = subparsers.add_parser('compress')
    insert_parser.add_argument('-f', '--in-file', required=True)
    insert_parser.add_argument('-c', '--compress-file', required=True)

    help_parser = subparsers.add_parser('help')
    
    args = parser.parse_args()
    
    if args.command == 'decompress':
        if not os.path.exists(args.rom):
            print(f"Error: ROM file '{args.rom}' not found.\n")
            sys.exit(1)
        # Read Data
        data = read_rom(args.rom, args.start_offset, args.size)
        # Decompress
        decompress_nametable = decompress_rle(data)
        # DEBUG
        #hexdump(decompress_nametable, "Tilemap")
        # Export
        nametable_data_length = export_data(args.out_file, decompress_nametable)
        print(f"Extracted {nametable_data_length} bytes from {args.rom}\n")

    elif args.command == 'compress':
        if not os.path.exists(args.in_file):
            print(f"Error: Input file '{args.in_file}' not found.\n")
            sys.exit(1)
        # Read Bin
        data_nametable = import_data(args.in_file)
        decompressed_data_length = len(data_nametable)
        # Compress
        compress_nametable = compress_rle(data_nametable)
        #DEBBUG
        #hexdump(compress_nametable, "Compress Data")
        # Write ROM
        compressed_data_length = export_data(args.compress_file, compress_nametable)
        ratio = compressed_data_length / decompressed_data_length
        print(f"Decompress: {decompressed_data_length} bytes, Compress: {compressed_data_length} bytes, Ratio: {ratio:.8f}\n")
        
    else:
        show_help()
        
if __name__ == "__main__":
    main()
    
