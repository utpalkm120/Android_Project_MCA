import re
import sys
import zlib
from pathlib import Path


def pdf_string_to_text(value: str) -> str:
    out = []
    i = 0
    while i < len(value):
        ch = value[i]
        if ch != "\\":
            out.append(ch)
            i += 1
            continue

        i += 1
        if i >= len(value):
            break
        esc = value[i]
        table = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "\\": "\\", "(": "(", ")": ")"}
        if esc in table:
            out.append(table[esc])
            i += 1
        elif esc in "01234567":
            octal = esc
            i += 1
            for _ in range(2):
                if i < len(value) and value[i] in "01234567":
                    octal += value[i]
                    i += 1
                else:
                    break
            out.append(chr(int(octal, 8)))
        else:
            out.append(esc)
            i += 1
    return "".join(out)


def extract_text_from_stream(stream: bytes) -> str:
    try:
        text = stream.decode("latin-1", errors="ignore")
    except Exception:
        return ""

    chunks = []
    for match in re.finditer(r"\((?:\\.|[^\\()])*\)\s*Tj", text, flags=re.S):
        chunks.append(pdf_string_to_text(match.group(0)[1 : match.group(0).rfind(")")]))

    for match in re.finditer(r"\[(.*?)\]\s*TJ", text, flags=re.S):
        array_text = match.group(1)
        strings = re.findall(r"\((?:\\.|[^\\()])*\)", array_text, flags=re.S)
        if strings:
            chunks.append("".join(pdf_string_to_text(item[1:-1]) for item in strings))

    for match in re.finditer(r"<([0-9A-Fa-f\s]+)>\s*Tj", text, flags=re.S):
        hex_data = re.sub(r"\s+", "", match.group(1))
        try:
            raw = bytes.fromhex(hex_data)
            chunks.append(raw.decode("utf-16-be", errors="ignore") or raw.decode("latin-1", errors="ignore"))
        except Exception:
            pass

    return "\n".join(chunk.strip() for chunk in chunks if chunk.strip())


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: extract_pdf_text.py <pdf-path>", file=sys.stderr)
        return 2

    data = Path(sys.argv[1]).read_bytes()
    parts = []
    for match in re.finditer(rb"<<(.*?)>>\s*stream\r?\n(.*?)\r?\nendstream", data, flags=re.S):
        dictionary, stream = match.groups()
        if b"/FlateDecode" in dictionary:
            try:
                stream = zlib.decompress(stream)
            except Exception:
                continue
        parts.append(extract_text_from_stream(stream))

    print("\n".join(part for part in parts if part.strip()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
