"""
Some sample files contain ARC, CCD, CTX and MTE batches. Support for these is left to the reader, so only
PPD and IAT batches can be parsed today. Tests that are about something else parse a temporary copy of the
file with those batches labelled as PPD. Once the other types are supported, use the parser directly.
"""

import os
import tempfile

from final.v1.AchParser.ach_processor.ach_file_processor import AchFileProcessor

UNSUPPORTED_SEC_CODES = (b"ARC", b"CCD", b"CTX", b"MTE")


def parse_as_ppd(parser: AchFileProcessor, ach_file_id, file_path):
    with open(file_path, "rb") as file:
        lines = file.read().split(b"\n")

    # The standard entry class code is in columns 51-53 of a batch header record
    lines = [
        line[:50] + b"PPD" + line[53:]
        if line[:1] == b"5" and line[50:53] in UNSUPPORTED_SEC_CODES
        else line
        for line in lines
    ]

    with tempfile.TemporaryDirectory() as directory:
        copy_path = os.path.join(directory, os.path.basename(file_path))
        with open(copy_path, "wb") as copy:
            copy.write(b"\n".join(lines))
        return parser.parse(ach_file_id, copy_path)
