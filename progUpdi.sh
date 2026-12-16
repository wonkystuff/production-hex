#!/usr/bin/env bash
set -eu

case $# in
    2)
        port=$1
        image=$2
        if [[ ! -s "$image" || ! "$image" =~ _[Aa][Tt]tiny(202|412|414|814|1616|3217)_v[0-9.]+\.hex$ ]]; then
            echo "Expected an existing versioned ATtiny UPDI HEX file: $image" >&2
            exit 1
        fi
        part="t${BASH_REMATCH[1]}"
        exec avrdude -p "$part" -c serialupdi -P "$port" -U "flash:w:$image:i"
        ;;
    3)
        # Retain the original Arduino packages / port / image invocation.
        core=$(find "$1" -name megaTinyCore -type d -print -quit)
        if [[ -z "$core" ]]; then
            echo "Cannot find megaTinyCore under $1" >&2
            exit 1
        fi
        python=$(find "$core" -name python3 -type f -print -quit)
        exec "${python:-python3}" "$(dirname "$0")/progUpdi.py" -f "$3" -p "$2" -m "$core"
        ;;
    *)
        echo "Usage: $0 [Arduino packages directory] <serial port> <HEX file>" >&2
        exit 1
        ;;
esac
