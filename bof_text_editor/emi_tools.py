from collections import namedtuple

def validate(emi):
    return emi[8:16] == b"MATH_TBL"

def browse_toc(emi):
    count = int.from_bytes(emi[:2], byteorder="little")
    section_start = 0x800
    toc_entry = namedtuple("toc_entry", ["toc_addr", "start", "size", "signature"])
    ret = []
    for i in range(count):
        base = 0x10 * (i + 1)
        size = int.from_bytes(emi[base:base+4], byteorder="little")
        signature = emi[base+4:base+8]
        ret.append(toc_entry(base, section_start, size, signature))

        padding = -size % 2048

        # print(
            # f"TOC={i + 1:02d} | "
            # f"START={section_start:06X} | "
            # f"SIZE={size} | "
            # f"PADDING={padding}"
        # )

        section_start += size + padding
    return ret

def find_toc(toc, start_index=0):
    print("FIND_TOC start_index =", start_index)
    toc_entries = browse_toc(toc)

    signatures = (
        b"\x00\xB0\x1E\x80",
        b"\x00\x70\x01\x80",
        b"\x00\x00\x01\x80",
        b"\x00\x18\x02\x80",
        b"\x00\xA0\x01\x80",
        #b"\x00\x0C\x1D\x80"
    )

    for i in range(start_index, len(toc_entries)):
        toc_entry = toc_entries[i]

        for signature in signatures:
            if toc_entry.signature == signature:
                print("FIND_TOC encontrou i =", i, "toc_addr =", toc_entry.toc_addr, "size =", toc_entry.size)

                return toc_entry, toc_entry.toc_addr, toc_entry.start, toc_entry.size, i + 1

    # Se não encontrar nenhuma assinatura correspondente
    return None, None, None, None, None

toc_pos = 0
def find_toc2(emi):
    global toc_pos

    count = int.from_bytes(emi[:2], byteorder="little")
    section_start = 0x800

    signatures = (
        b"\x00\xB0\x1e\x80",
        b"\x00\x70\x01\x80",
        b"\x00\x00\x01\x80",
        b"\x00\x18\x02\x80",
        b"\x00\xA0\x01\x80",
        #b"\x00\x0C\x1D\x80",
    )

    for i in range(count):
        base = 0x10 * (i + 1)

        size = int.from_bytes(
            emi[base:base + 4],
            byteorder="little"
        )

        signature = emi[base + 4:base + 8]

        if i >= toc_pos and signature in signatures:
            start_pos = section_start

            toc_pos = i + 1

            return (
                base,
                start_pos,
                size,
            )

        padding = -size % 2048
        section_start += size + padding

    return None, None, None


def browse_toc_dat(toc, source_file):
    original_file_pos = source_file.tell()
    primeiro_offset = int.from_bytes(toc[0:4], "little")
    count = primeiro_offset // 0x10
    previous_end = None
    toc_entries = []

    for i in range(count):
        base = 0x10 * i
        raw = toc[base:base + 0x10]
        start = int.from_bytes(raw[0:4], "little")
        size = int.from_bytes(raw[4:8], "little")
        #print(f"[{i:03}] base=0x{base:04X} | start=0x{start:08X} ({start}) | size=0x{size:08X} ({size})")
        end = start + size
        continuity = ""

        if previous_end is not None:
            if start == previous_end:
                continuity = " [CONTÍGUO]"
            elif start > previous_end:
                continuity = f" [ESPAÇO +0x{start - previous_end:X}]"
            else:
                continuity = f" [SOBREPOSIÇÃO -0x{previous_end - start:X}]"

        if start == 0 or size == 0:
            continue

        previous_end = end

        if i + 1 < count:
            next_base = 0x10 * (i + 1)
            next_raw = toc[next_base:next_base + 0x10]
            next_start = int.from_bytes(next_raw[0:4], "little")
            next_size = int.from_bytes(next_raw[4:8], "little")
        else:
            next_base = None
            next_start = None
            next_size = None

        toc_entries.append({
            "index": i,
            "start": start,
            "size": size,
            "end": end,
            "toc_addr": base,
            "next_toc_addr": next_base,
            "next_start": next_start,
            "next_size": next_size,
            "entry_size": 0x10,
            "count": count,
            "raw": raw,
        })

    return toc_entries

def find_toc_pc(toc_entries, source_file):

    # Salva a posição atual do ponteiro do arquivo
    original_pos = source_file.tell()

    for toc_entry in toc_entries:
        try:
            start_offset = toc_entry.start
        except AttributeError:
            start_offset = toc_entry.get('start', 0)

        if start_offset == 0:
            continue

        source_file.seek(start_offset)
        bytes_iniciais = source_file.read(4)

        # Todo bloco de texto do jogo começa rigorosamente com os ponteiros:
        if bytes_iniciais in {
            b"\x00\x02\x00\x02",
            b"\x20\x03\x20\x03",
            b"\x08\x00\x00\x00",
        }:
            source_file.seek(original_pos)
            return toc_entry     # Retorna a entrada correta encontrada

    # Restaura o ponteiro se não encontrar nada
    source_file.seek(original_pos)
    return None

def sections(data):
    if len(data) < 0x800 or data[8:16] != b"MATH_TBL":
        raise ValueError("Cabeçalho MATH_TBL ausente")
    count = int.from_bytes(data[:2], "little")
    if 16 * (count + 1) > 0x800:
        raise ValueError("Tabela externa excede o cabeçalho")
    start = 0x800
    for i in range(count):
        entry = 0x10 * (i + 1)
        size = int.from_bytes(data[entry:entry + 4], "little")
        if start + size > len(data):
            raise ValueError(f"Seção {i} fora do arquivo")
        signature = data[entry + 4:entry + 8]
        print(f"Seção {i}: início=0x{start:X} ({start}) | assinatura={signature.hex(' ').upper()}")
        if signature == bytes.fromhex("00 A0 01 80"):
            yield i, start, data[start:start + size]
        padding = -size % 2048
        start += size + padding
