import sys
import subprocess
import os
import glob
import argparse

parser = argparse.ArgumentParser()

parser.add_argument("-p", "--port",
                    type=str,
                    default="",
                    help="Serial port to use.")

parser.add_argument("-f", "--file",
                    type=str,
                    default="",
                    help="Hex file to program.")

parser.add_argument("-m", "--mtc",
                    type=str,
                    default="",
                    help="Path to the MegaTinyCore installation.")

args = parser.parse_args()

if args.port == "" or args.file == "" or args.mtc == "":
    parser.print_help()
    sys.exit(0)

hex_file = args.file
serialPort = args.port

parts = os.path.basename(hex_file).split("_")
if len(parts) < 3 or not os.path.isfile(hex_file):
    parser.error("Expected an existing versioned HEX file")
device = parts[1].lower()

scripts = glob.glob(os.path.join(args.mtc, "**/prog.py"), recursive=True)
if not scripts:
    parser.error("Cannot locate prog.py in megaTinyCore")

subprocess.run(
    [
        sys.executable,
        "-u",
        scripts[0],
        "-t",
        "uart",
        "-u",
        serialPort,
        "-b",
        "57600",
        "-d",
        device,
        "-f",
        hex_file,
        "-a",
        "write",
    ],
    check=True,
)
