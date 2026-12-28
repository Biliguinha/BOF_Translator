import os
import struct
import sys
from pathlib import Path
from emi_tools import validate, browse_toc_dat, browse_toc, find_toc, find_toc_pc

punct_map3 = {
    0x3a: "(",
    0x3b: ")",
    0x3c: ",",
    0x3d: "-",
    0x3e: ".",
    0x3f: "/",
    0x40: "=",
    0x5b: "‥",
    0x5c: "?",
    0x5d: "!",
    0x8b: "+",
    0x8c: "~",
    0x8d: "&",
    0x8e: "\'",
    0x8f: ":",
    0x90: "\"",
    0x91: ";",
    0x92: "•",
    0x93: "%",
    0xff: " ",
}

symbol_map3 = [
    0x5e,  # ❤
    0x5f,  # ♪
    0x60,  # Ƶ
    0x7b,  # ↑
    0x7c,  # ↓
    0x7d,  # ←
    0x7e,  # →
    0x7f,  # 〜
    0x80,  # ◯
    0x81,  # △
    0x82,  # ×
    0x83,  # □
    0x84,  # ★
    0x85,  # ►
    0x86,  # ↖
    0x87,  # ↘
    0x88,  # ↗
    0x89,  # ↙
    0x8a,  # ©
    0x0b,
]

textbox_vis_map3 = {
    0x00: "NV",
    0x10: "ST",
    0x40: "SV",
    0x80: "NI",
    0xf0: "AB",
}

effect_map3 = [
    "SHK_S",
    "SHK_L",
    "SHK_P",
    "BIG0_S",
    "BIG1_S",
    "BIG2_S",
    "BIG0_L",
    "BIG1_L",
    "BIG2_L",
    "BIG0_P",
    "BIG1_P",
    "BIG2_P",
    "SML0_S",
    "SML1_S",
    "SML2_S",
    "SML0_L",
    "SML1_L",
    "SML2_L",
    "SML0_P",
    "SML1_P",
    "SML2_P",
    "WAV_L",
    "WAV_H",
    "JMP0",
    "JMP1",
    "JMP2",
]

party_map3 = [
    "RYU",
    "NINA",
    "GARR",
    "TEEPO",
    "REI",
    "MOMO",
    "PECO",
]

color_map3 = [
    "PURPLE",
    "RED",
    "CYAN",
    "YELLOW",
    "PINK",
    "GREEN",
    "BLACK",
]

punct_map4 = [
    32,
    33,
    34,
    37,
    38,
    39,
    40,
    41,
    43,
    44,
    45,
    46,
    47,
    58,
    59,
    61,
    63,
]

symbol_map4 = [
    0x03,
    0x0D,
    0x13,
    0x0B,
    0x24,
    0x3c,
    0x3e,
    0x40,
    0x5b,
    0x5C,
    0x5d,
    0x5e,
    0x5f,
    0x60,
    0x7b,
    0x7c,
    0x7d,
    0x7e,
]

color_map4 = {
    0x00: "WHITE",
    0x01: "GREY",
    0x02: "RED",
    0x03: "CYAN",
    0x04: "GREEN",
    0x05: "PINK",
    0x06: "YELLOW",
    0x07: "MAGENTA",
    0x08: "WHITE",
}

portrait_source_map4 = {
    0x00: "AREA",
    0x40: "DIR",
    0x50: "DEF",
    0x80: "AREAM",
    0xd0: "DEFM",
    0xc0: "RA",
}

portrait_pos_map4 = {
    0x00: "L",
    0x10: "C",
    0x40: "R",
    0x50: "D",
    0x80: "LL",
    0xc0: "RR",
}

selection_map4 = {
    0x90: "OVRB",
    0x80: "OVRS1",
    0x70: "RPL",
    0x00: "OVRS2",
}

effect_map4 = {
    0x00: "SHK",
    0x01: "SHK_H",
    0x02: "BIG_1",
    0x03: "BIG_H",
    0x04: "BBIG",
    0x05: "BBIG_H",
    0x06: "SML",
    0x07: "SML_H",
    0x08: "WAV",
    0x09: "JMP",
    0x0a: "BIG_2",
}

textbox_pos_map4 = {
    0x00: "BM",
    0x01: "MM",
    0x02: "TM",
    0x03: "TL",
    0x04: "TR",
    0x05: "BL",
    0x06: "BR",
    0x0b: "SL",
    0x0f: "TV",
}

textbox_vis_map4 = {
    0x00: "NV",
    0x10: "V16",
    0x20: "DV",
    0x40: "SV",
    0x80: "NI",
}

zennymap4 = {
    0x00: "ZR",
    0x01: "ZL",
    0x02: "ZT",
    0x03: "ZB",
}

party_map4 = {
    0x00: "RYU",
    0x01: "NINA",
    0x02: "CRAY",
    0x03: "SCIAS",
    0x04: "URSULA",
    0x05: "ERSHIN",
    0x06: "FOULU",
}

inventory_map4 = {
    0x00: "ITEM",
    0x01: "WEAPON",
    0x02: "ARMOR",
    0x03: "ACC",
    0x04: "SPELL",
    0x05: "KEY",
}

typing_map4 = {
    0x00: "TRUE",
    0x01: "FALSE",
}

def to_int(b):
    return int.from_bytes(b, byteorder="little")


def is_alphanum3(a):
    return (a >= 65 and a <= 90) \
        or (a >= 97 and a <= 122) \
        or (a >= 48 and a <= 57)

def is_safe4(a):
    return is_alphanum3(a) or (a in punct_map4)

def is_punct3(b):
    if b in punct_map3.keys():
        return punct_map3[b]
    else:
        return None


def extractor(source_filename, verbose, mode, toc_idx=None, out_filename=None, double=False):
    source_path = Path(source_filename)
    if out_filename is None:
        out_filename = source_filename + "_extracted.txt"
    out_path = Path(out_filename)
    if not source_path.exists():
        raise FileNotFoundError(f"Source file {source_filename} not found!")

    with open(source_path, "rb") as source_file:
        toc = source_file.read()

        is_dat = source_filename.lower().endswith(".dat")
        if not is_dat and not validate(toc):
            raise ValueError(f"Target file {source_filename} is not a valid EMI file!")

        if is_dat:
            toc_entries = browse_toc_dat(toc, source_file)
            text_entry = find_toc_pc(toc_entries, source_file)

            if text_entry is None:
                print(
                    f"[AVISO] {source_filename}: "
                    "nenhum bloco de texto reconhecido.")
                return


        else:
            toc_pos = 0
            with open(out_path, "w") as out_file:
                while True:
                    text_entry, toc_addr, start, size, toc_pos = find_toc(toc, toc_pos)

                    if text_entry is None:
                        break

                    for ciclo in range(6):
                        endereco_ponteiro = text_entry.start + (ciclo * 4)

                        offset_relativo = int.from_bytes(
                            toc[endereco_ponteiro:endereco_ponteiro + 4],
                            "little"
                        )

                        start_pos = text_entry.start + offset_relativo

                    if is_dat:
                        source_file.seek(text_entry["start"])
                        text_section = source_file.read(text_entry["size"])
                    else:
                        source_file.seek(text_entry.start)
                        text_section = source_file.read(text_entry.size)

                    assinatura_sem_texto = b"\x63\x5F\x89\x20\x72\x69\x21\x00"

                    if assinatura_sem_texto in text_section:
                        print(
                            f"[AVISO] {source_filename}: "
                            "bloco sem texto ignorado."
                        )
                        out_path.unlink(missing_ok=True)
                        return

                    if mode == "3":
                        ptsize = to_int(text_section[:2])
                        out_file.write(f"%PTSIZE=0x{ptsize:04x}\n")
                        loop_3(
                            text_entry,
                            out_file,
                            text_section,
                            source_filename
                        )

                    elif mode == "4":
                        ptsize = to_int(text_section[:2])
                        out_file.write(f"%PTSIZE=0x{ptsize:04x}\n")
                        loop_4(
                            text_entry,
                            out_file,
                            text_section,
                            source_filename,
                            is_dat=is_dat
                        )

                    elif mode == "5":
                        loop_5(
                            text_entry,
                            out_file,
                            text_section,
                            source_filename,
                            is_dat=is_dat
                        )
                    elif mode == "6":
                        loop_6(
                            text_entry,
                            out_file,
                            text_section,
                            source_filename,
                        )


def loop_6(text_entry, out_file, text_section, source_filename):
    print("[MODO 6] loop_6 iniciado")
    text_size = text_entry["size"] if isinstance(text_entry, dict) else text_entry.size
    sec_len = min(len(text_section), text_size)

    # Cabeçalho principal com offsets relativos à seção.
    if sec_len < 4:
        return
    header_limit = to_int(text_section[0:4])
    if header_limit < 4 or header_limit > sec_len or header_limit % 4:
        raise ValueError("Cabeçalho inválido no loop_6")
    section_offsets = []
    for pos in range(0, header_limit, 4):
        section_start = to_int(text_section[pos:pos + 4])
        if section_start == 0 and pos > 0:
            break
        section_offsets.append(section_start)

    for section_index, pointer_start in enumerate(section_offsets):
        section_limit = (
            section_offsets[section_index + 1]
            if section_index + 1 < len(section_offsets) else sec_len
        )
        if not (header_limit <= pointer_start < section_limit <= sec_len):
            raise ValueError("Limites de subseção inválidos no loop_6")
        ptsize = to_int(text_section[pointer_start:pointer_start + 2])
        if ptsize < 2 or ptsize % 2 or pointer_start + ptsize > section_limit:
            raise ValueError("Tabela de ponteiros inválida no loop_6")
        out_file.write(f"%PTSIZE=0x{ptsize:04x}\n")

        ptr_pos = pointer_start
        while ptr_pos < pointer_start + ptsize:
            ponteiro_atual = to_int(text_section[ptr_pos:ptr_pos + 2])
            quantidade = 1
            for p in range(ptr_pos + 2, pointer_start + ptsize, 2):
                if to_int(text_section[p:p + 2]) != ponteiro_atual:
                    break
                quantidade += 1
            proximo_pos = ptr_pos + quantidade * 2
            if proximo_pos >= pointer_start + ptsize:
                pt1 = section_limit
            else:
                pt1 = pointer_start + to_int(text_section[proximo_pos:proximo_pos + 2])
            pt1 = min(pt1, section_limit, sec_len)
            idx = pointer_start + ponteiro_atual
            if idx < pointer_start + ptsize or idx >= pt1:
                ptr_pos = proximo_pos
                continue

            if quantidade == 1:
                out_file.write("^")
            else:
                out_file.write("@" * quantidade)

            while idx < pt1 and idx < sec_len:
                b = text_section[idx]

                if is_alphanum3(b):
                    out_file.write(chr(b))
                    idx += 1
                elif (p := is_punct3(b)) is not None:
                    out_file.write(p)
                    idx += 1
                elif b in symbol_map3:
                    out_file.write(f"[SYMBOL 0x{b:02x}]")
                    idx += 1
                elif b == 0x0c and idx + 1 < sec_len:
                    pos = text_section[idx + 1] & 0x0f
                    vis = text_section[idx + 1] & 0xf0
                    out_file.write(f"[TB {textbox_pos_map4[pos]} {textbox_vis_map3[vis]}]")
                    idx += 2
                elif b == 0x0d:
                    out_file.write("[effect]")
                    idx += 1
                elif b == 0x01:
                    out_file.write("|\n")
                    idx += 1
                elif b == 0x02:
                    out_file.write("&\n")
                    idx += 1
                elif b == 0x0e and idx + 2 < sec_len and text_section[idx + 1] == 0x0f:
                    eff = text_section[idx + 2]
                    out_file.write(f"[/effect={effect_map3[eff]}]")
                    idx += 3
                elif b == 0x04 and idx + 1 < sec_len:
                    pid = text_section[idx + 1]
                    if pid in party_map3:
                        out_file.write(f"[PARTY {party_map3[pid]}]")
                    else:
                        out_file.write(f"[PARTY 0x{pid:02x}]")
                    idx += 2
                elif b == 0x05 and idx + 1 < sec_len:
                    cid = text_section[idx + 1]
                    out_file.write(f"[color=0x{cid:02x}]")
                    idx += 2
                elif b == 0x06:
                    out_file.write("[/color]")
                    idx += 1
                elif b == 0x07 and idx + 1 < sec_len:
                    out_file.write(f"[PLACEHOLDER 0x{text_section[idx + 1]:02x}]")
                    idx += 2
                elif b == 0x14 and idx + 3 < sec_len and text_section[idx + 2] == 0x0c:
                    count = text_section[idx + 3] & 0x0f
                    pos = text_section[idx + 3] & 0xf0
                    position = "OVR" if pos == 0 else "NEW"
                    out_file.write(f"[SELECTION 0x{text_section[idx + 1]:02x} {position} 0x{count:02x}]")
                    idx += 4
                elif b == 0x16 and idx + 1 < sec_len:
                    out_file.write(f"[DUR 0x{text_section[idx + 1]:02x}]")
                    idx += 2
                elif b == 0x00 and idx != pt1 - 1:
                    out_file.write("\\")
                    idx += 1
                elif b == 0x00 and idx == pt1 - 1:
                    out_file.write("$\n")
                    idx += 1
                else:
                    out_file.write(f"[UNK 0x{b:02x}]")
                    idx += 1


            ptr_pos = proximo_pos


def loop_5(text_entry, out_file, text_section, source_filename, is_dat=False):
    print("[MODO 5] loop_5 iniciado")
    if isinstance(text_entry, dict):
        text_size = text_entry["size"]
    else:
        text_size = text_entry.size

    # ============================================================
    # 1. LER O CABEÇALHO PRINCIPAL E GUARDAR OS OFFSETS
    # ============================================================
    header_limit = int.from_bytes(
        text_section[0:4],
        "little"
    )

    section_offsets = []
    pos = 0

    while pos < header_limit:
        section_start = int.from_bytes(
            text_section[pos:pos + 4],
            "little"
        )
        if section_start == 0 and pos > 0:
            break
        section_offsets.append(section_start)
        pos += 4

    # ============================================================
    # 2. PROCESSAR CADA PARTE BASEADO NO CABEÇALHO
    # ============================================================
    section_index = 0

    while section_index < len(section_offsets):
        pointer_start = section_offsets[section_index]

        # O limite da parte atual é o início da próxima parte
        if section_index + 1 < len(section_offsets):
            section_limit = section_offsets[section_index + 1]
        else:
            section_limit = len(text_section)

        # Lê os 2 primeiros bytes da parte atual (PTSIZE)
        ptsize = to_int(
            text_section[pointer_start:pointer_start + 2]
        )

        out_file.write(
            f"%PTSIZE=0x{ptsize:04x}\n"
        )

        # Configuração inicial dos ponteiros de leitura da tabela
        ptr_pos = pointer_start
        idx = pointer_start + ptsize

        # Percorre a tabela de ponteiros desta subseção até o fim dela (pointer_start + ptsize)
        while ptr_pos < (pointer_start + ptsize):
            
            ponteiro_atual = to_int(
                text_section[ptr_pos:ptr_pos + 2]
            )

            quantidade = 1

            for p in range(ptr_pos + 2, pointer_start + ptsize, 2):
                ponteiro = to_int(text_section[p:p + 2])

                if ponteiro != ponteiro_atual:
                    break

                quantidade += 1

            if quantidade == 1:
                out_file.write("^")
            else:
                out_file.write("@" * quantidade)

            # Próximo ponteiro diferente
            proximo_pos = ptr_pos + quantidade * 2

            if proximo_pos >= pointer_start + ptsize:
                pt1 = section_limit
            else:
                pt1 = pointer_start + to_int(
                    text_section[proximo_pos:proximo_pos + 2]
                )

                if pt1 == text_entry.size - 1:
                    pt1 += 1

            # Decodifica os bytes da string atual
            while idx < pt1:
                if idx >= section_limit:
                    break

                byte_atual = text_section[idx]

                if is_safe4(byte_atual):
                    out_file.write(chr(byte_atual))
                    idx += 1
                elif byte_atual in symbol_map4:
                    out_file.write(f"[SYMBOL 0x{byte_atual:02x}]")
                    idx += 1
                elif byte_atual == 0x0c:
                    pos_byte = text_section[idx + 1] & 0x0f
                    vis = text_section[idx + 1] & 0xf0
                    try:
                        pos_val = textbox_pos_map4[pos_byte]
                    except (IndexError, KeyError):
                        pos_val = f"0x{pos_byte:02X}"
                    try:
                        vis_val = textbox_vis_map4[vis]
                    except (IndexError, KeyError):
                        vis_val = f"0x{vis:02X}"
                    out_file.write(f"[TB {pos_val} {vis_val}]")
                    idx += 2
                elif byte_atual == 0x01:
                    out_file.write("|\n")
                    idx += 1
                # elif byte_atual == 0x0b:
                    # out_file.write("#")
                    # idx += 1
                elif byte_atual == 0x02:
                    out_file.write("&\n")
                    idx += 1
                elif (
                    byte_atual == 0x04 and
                    text_section[idx + 1] in party_map4
                ):
                    out_file.write(f"[PARTY {party_map4[text_section[idx + 1]]}]")
                    idx += 2
                elif byte_atual == 0x05:
                    if text_section[idx + 1] <= len(color_map4):
                        out_file.write(f"[color=0x{text_section[idx+1]:02X}]")
                    else:
                        out_file.write(f"[color=0x{text_section[idx + 1]:02x}]")
                    idx += 2
                elif byte_atual == 0x06:
                    out_file.write("[/color]")
                    idx += 1
                elif byte_atual == 0x07:
                    out_file.write(f"[PLACEHOLDER 0x{text_section[idx + 1]:02x}]")
                    idx += 2
                elif byte_atual == 0x16:
                    out_file.write(f"[DUR 0x{text_section[idx + 1]:02x}]")
                    idx += 2

                elif byte_atual == 0x00:
                    out_file.write("$")
                    idx += 1

                    while idx < pt1 and text_section[idx] == 0x00:

                        if idx >= section_limit:
                            break
                            
                        out_file.write("$")
                        idx += 1
                    
                    out_file.write("\n")
                    break


                elif byte_atual == 0x1c:
                    value = text_section[idx + 1]
                    zenny = zennymap4.get(value, f"0x{value:02X}")
                    out_file.write(f"[ZENNY {zenny}]")
                    idx += 2
                elif (
                    idx + 3 < len(text_section)
                    and byte_atual == (0x12 if is_dat else 0x14)
                ):
                    byte1 = text_section[idx + 1]
                    byte2 = text_section[idx + 2]
                    byte3 = text_section[idx + 3]
                    out_file.write(f"[SELECTION 0x{byte1:02x} 0x{byte2:02x} 0x{byte3:02x}]")
                    idx += 4
                elif byte_atual == (0x14 if is_dat else 0x17):
                    if text_section[idx + 1] == 0xff and text_section[idx + 2] == 0xff:
                        out_file.write("[PORCLEAR]")
                        idx += 3
                        continue
                    source = text_section[idx + 1] & 0xf0
                    pidx = text_section[idx + 1] & 0x0f
                    pos_byte = text_section[idx + 2] & 0xf0
                    pal = text_section[idx + 2] & 0x0f
                    out_file.write(
                        f"[POR {portrait_source_map4.get(source, f'0x{source:02x}')} "
                        f"0x{pidx:02x} {portrait_pos_map4.get(pos_byte, f'0x{pos_byte:02x}')} 0x{pal:02x}]"
                    )
                    idx += 3
                elif byte_atual == 0x09:
                    out_file.write(f"[INV 0x{text_section[idx + 1]:02x} 0x{text_section[idx + 2]:02x}]")
                    idx += 3
                elif byte_atual == 0x18:
                    out_file.write(f"[REF18 0x{text_section[idx + 1]:02X}]")
                    idx += 2
                elif byte_atual == 0x19:
                    out_file.write(f"[REF19 0x{text_section[idx + 1]:02x} 0x{text_section[idx + 2]:02x}]")
                    idx += 3
                elif byte_atual == 0x10:
                    out_file.write(f"[TYPE 0x{text_section[idx + 1]:02X}]")
                    idx += 2
                elif byte_atual == 0x15:
                    out_file.write(f"[SYMBOL2 0x{text_section[idx + 1]:02x}]")
                    idx += 2
                else:
                    out_file.write(f"[UNK 0x{byte_atual:02X}]")
                    idx += 1

            ptr_pos += quantidade * 2

        # Sincroniza o idx para o início exato da próxima subseção baseada no cabeçalho
        idx = section_limit
        section_index += 1


def loop_4(text_entry, out_file, text_section, source_filename, is_dat=False):
    text_start = (
        text_entry["start"]
        if isinstance(text_entry, dict)
        else text_entry.start
    )
    print("[MODO 4] loop_4 iniciado")

    text_size = (
        text_entry["size"]
        if isinstance(text_entry, dict)
        else text_entry.size
    )

    section_end = text_start + text_size

    ptsize = to_int(text_section[:2])
    if ptsize < 2 or ptsize > len(text_section):
        raise ValueError(f"PTSIZE inválido: 0x{ptsize:04x}")

    ptr_pos = 0
    idx = ptsize


    while ptr_pos < ptsize:

        # Se o texto já chegou ao limite da seção, encerra.
        if idx >= text_size:
            return

        # Lê o ponteiro atual.
        ponteiro_atual = to_int(
            text_section[ptr_pos:ptr_pos + 2]
        )

        # Conta os ponteiros iguais, limitando o grupo a 16.
        quantidade = 1

        for p in range(ptr_pos + 2, ptsize, 2):
            ponteiro = to_int(text_section[p:p + 2])

            if ponteiro != ponteiro_atual:
                break

            if quantidade >= 30:
                break

            quantidade += 1

        # Calcula o endereço físico usando o ponteiro já lido.
        endereco_ponteiro = text_start + ponteiro_atual

        # Interrompe antes de escrever qualquer marcador.
        if endereco_ponteiro > section_end:
            return

        # Determina a posição do próximo grupo.
        proximo_pos = ptr_pos + quantidade * 2

        if proximo_pos >= ptsize:
            pt1 = len(text_section)
        else:
            pt1 = to_int(
                text_section[proximo_pos:proximo_pos + 2]
            )

            if pt1 == text_size - 1:
                pt1 += 1

        pt1 = min(pt1, text_size, len(text_section))

        # Se chegamos ao possível início da última string,
        # verifica se há conteúdo reconhecido ou padding.
        if ponteiro_atual >= idx:
            idx = ponteiro_atual

        if idx >= text_size:
            return

        if idx >= pt1:
            return


        # Somente agora escreve os marcadores.
        if quantidade == 1:
            out_file.write("^")
        else:
            out_file.write("@" * quantidade)

        # Decodificação original.
        while idx < pt1:
            byte_atual = text_section[idx]

            if byte_atual == 0x00:
                out_file.write("$")
                idx += 1

                extras = 0
                while (
                    idx < pt1
                    and idx < len(text_section)
                    and text_section[idx] == 0x00
                ):
                    extras += 1
                    idx += 1

                if extras > 0:
                    out_file.write("~")

                out_file.write("\n")
                continue

            elif is_safe4(byte_atual):
                out_file.write(chr(byte_atual))
                idx += 1

            elif byte_atual in symbol_map4:
                out_file.write(f"[SYMBOL 0x{byte_atual:02x}]")
                idx += 1

            elif byte_atual == 0x0c and idx + 1 < len(text_section):
                pos = text_section[idx + 1] & 0x0f
                vis = text_section[idx + 1] & 0xf0

                pos_val = textbox_pos_map4.get(
                    pos, f"0x{pos:02X}"
                )
                vis_val = textbox_vis_map4.get(
                    vis, f"0x{vis:02X}"
                )

                out_file.write(f"[TB {pos_val} {vis_val}]")
                idx += 2

            elif byte_atual == 0x01:
                out_file.write("|\n")
                idx += 1

            # elif byte_atual == 0x0b:
                # out_file.write("#")
                # idx += 1

            elif byte_atual == 0x02:
                out_file.write("&\n")
                idx += 1

            elif (
                byte_atual == 0x04
                and idx + 1 < len(text_section)
                and text_section[idx + 1] in party_map4
            ):
                out_file.write(
                    f"[PARTY {party_map4[text_section[idx + 1]]}]"
                )
                idx += 2

            elif byte_atual == 0x05 and idx + 1 < len(text_section):
                out_file.write(
                    f"[color=0x{text_section[idx + 1]:02X}]"
                )
                idx += 2

            elif byte_atual == 0x06:
                out_file.write("[/color]")
                idx += 1

            elif byte_atual == 0x07 and idx + 1 < len(text_section):
                out_file.write(
                    f"[PLACEHOLDER 0x{text_section[idx + 1]:02x}]"
                )
                idx += 2

            elif byte_atual == 0x16 and idx + 1 < len(text_section):
                out_file.write(
                    f"[DUR 0x{text_section[idx + 1]:02x}]"
                )
                idx += 2


            elif byte_atual == 0x1c and idx + 1 < len(text_section):
                value = text_section[idx + 1]
                zenny = zennymap4.get(
                    value, f"0x{value:02X}"
                )
                out_file.write(f"[ZENNY {zenny}]")
                idx += 2

            elif (
                byte_atual == (0x12 if is_dat else 0x14)
                and idx + 3 < len(text_section)
            ):
                byte1, byte2, byte3 = text_section[idx + 1:idx + 4]

                out_file.write(
                    f"[SELECTION 0x{byte1:02x} "
                    f"0x{byte2:02x} 0x{byte3:02x}]"
                )
                idx += 4

            elif (
                byte_atual == (0x14 if is_dat else 0x17)
                and idx + 2 < len(text_section)
            ):
                if (
                    text_section[idx + 1] == 0xff
                    and text_section[idx + 2] == 0xff
                ):
                    out_file.write("[PORCLEAR]")
                    idx += 3
                    continue

                source = text_section[idx + 1] & 0xf0
                pidx = text_section[idx + 1] & 0x0f
                pos_byte = text_section[idx + 2] & 0xf0
                pal = text_section[idx + 2] & 0x0f

                out_file.write(
                    f"[POR "
                    f"{portrait_source_map4.get(source, f'0x{source:02x}')} "
                    f"0x{pidx:02x} "
                    f"{portrait_pos_map4.get(pos_byte, f'0x{pos_byte:02x}')} "
                    f"0x{pal:02x}]"
                )
                idx += 3

            elif byte_atual == 0x09 and idx + 2 < len(text_section):
                out_file.write(
                    f"[INV 0x{text_section[idx + 1]:02x} "
                    f"0x{text_section[idx + 2]:02x}]"
                )
                idx += 3

            elif byte_atual == 0x18 and idx + 1 < len(text_section):
                out_file.write(
                    f"[REF18 0x{text_section[idx + 1]:02X}]"
                )
                idx += 2

            elif byte_atual == 0x19 and idx + 2 < len(text_section):
                out_file.write(
                    f"[REF19 0x{text_section[idx + 1]:02x} "
                    f"0x{text_section[idx + 2]:02x}]"
                )
                idx += 3

            elif byte_atual == 0x10 and idx + 1 < len(text_section):
                out_file.write(
                    f"[TYPE 0x{text_section[idx + 1]:02X}]"
                )
                idx += 2

            elif byte_atual == 0x15 and idx + 1 < len(text_section):
                out_file.write(
                    f"[SYMBOL2 0x{text_section[idx + 1]:02x}]"
                )
                idx += 2

            else:
                out_file.write(f"[UNK 0x{byte_atual:02X}]")
                idx += 1

        ptr_pos += quantidade * 2


def loop_3(text_entry, out_file, text_section, source_filename):
    ptsize = to_int(text_section[0:2])
    text_size = text_entry.size
    sec_len = len(text_section)

    ptr_pos = 0
    idx = ptsize

    while ptr_pos < ptsize:
        if idx >= text_size:
            return

        ponteiro_atual = to_int(text_section[ptr_pos:ptr_pos + 2])

        # Conta todos os ponteiros iguais seguidos
        quantidade = 1
        for p in range(ptr_pos + 2, ptsize, 2):
            if to_int(text_section[p:p + 2]) != ponteiro_atual:
                break
            quantidade += 1

        proximo_pos = ptr_pos + quantidade * 2

        if proximo_pos >= ptsize:
            pt1 = text_size
        else:
            pt1 = to_int(text_section[proximo_pos:proximo_pos + 2])

        pt1 = min(pt1, text_size, sec_len)

        if ponteiro_atual >= idx:
            idx = ponteiro_atual

        if idx >= text_size or idx >= pt1:
            return

        # Escreve os marcadores
        if quantidade == 1:
            out_file.write("^")
        else:
            out_file.write("@" * quantidade)

        while idx < pt1 and idx < sec_len:
            b = text_section[idx]

            if is_alphanum3(b):
                out_file.write(chr(b))
                idx += 1
            elif (p := is_punct3(b)) is not None:
                out_file.write(p)
                idx += 1
            elif b in symbol_map3:
                out_file.write(f"[SYMBOL 0x{b:02x}]")
                idx += 1
            elif b == 0x0c and idx + 1 < sec_len:
                pos = text_section[idx + 1] & 0x0f
                vis = text_section[idx + 1] & 0xf0
                out_file.write(f"[TB {textbox_pos_map4[pos]} {textbox_vis_map3[vis]}]")
                idx += 2
            elif b == 0x0d:
                out_file.write("[effect]")
                idx += 1
            elif b == 0x01:
                out_file.write("|\n")
                idx += 1
            elif b == 0x02:
                out_file.write("&\n")
                idx += 1
            elif b == 0x0e and idx + 2 < sec_len and text_section[idx + 1] == 0x0f:
                eff = text_section[idx + 2]
                out_file.write(f"[/effect={effect_map3[eff]}]")
                idx += 3
            elif b == 0x04 and idx + 1 < sec_len:
                pid = text_section[idx + 1]
                if pid in party_map3:
                    out_file.write(f"[PARTY {party_map3[pid]}]")
                else:
                    out_file.write(f"[PARTY 0x{pid:02x}]")
                idx += 2
            elif b == 0x05 and idx + 1 < sec_len:
                cid = text_section[idx + 1]
                out_file.write(f"[color=0x{cid:02x}]")
                idx += 2
            elif b == 0x06:
                out_file.write("[/color]")
                idx += 1
            elif b == 0x07 and idx + 1 < sec_len:
                out_file.write(f"[PLACEHOLDER 0x{text_section[idx + 1]:02x}]")
                idx += 2
            elif b == 0x14 and idx + 3 < sec_len and text_section[idx + 2] == 0x0c:
                count = text_section[idx + 3] & 0x0f
                pos = text_section[idx + 3] & 0xf0
                position = "OVR" if pos == 0 else "NEW"
                out_file.write(f"[SELECTION 0x{text_section[idx + 1]:02x} {position} 0x{count:02x}]")
                idx += 4
            elif b == 0x16 and idx + 1 < sec_len:
                out_file.write(f"[DUR 0x{text_section[idx + 1]:02x}]")
                idx += 2
            elif b == 0x00 and idx != pt1 - 1:
                out_file.write("\\")
                idx += 1
            elif b == 0x00 and idx == pt1 - 1:
                out_file.write("$\n")
                idx += 1
            else:
                out_file.write(f"[UNK 0x{b:02x}]")
                idx += 1

        ptr_pos = proximo_pos
