from lark import Lark
from lark import Transformer, Token
from pathlib import Path
import inspect
import traceback
import sys
import os

with open(r"D:\Gabriel\traducao\grammars\bof4_grammar.lark", "r") as f:
    grammar = f.read()

parser4 = Lark(grammar, start="start", parser="lalr")

_color_map = {
    "GREY": 0x01,
    "RED": 0x02,
    "CYAN": 0x03,
    "GREEN": 0x04,
    "PINK": 0x05,
    "YELLOW": 0x06,
    "MAGENTA": 0x07,
    "WHITE": 0x08,
}

_effect_map = {
    "SHK": 0x00,
    "SHK_H": 0x01,
    "BIG_1": 0x02,
    "BIG_H": 0x03,
    "BBIG": 0x04,
    "BBIG_H": 0x05,
    "SML": 0x06,
    "SML_H": 0x07,
    "WAV": 0x08,
    "JMP": 0x09,
    "BIG_2": 0x0a,
}

_party_map = {
    "RYU": 0x00,
    "NINA": 0x01,
    "CRAY": 0x02,
    "SCIAS": 0x03,
    "URSULA": 0x04,
    "ERSHIN": 0x05,
    "FOULU": 0x06,
}

_selection_map = {
    "OVRB": 0x90,
    "OVRS1": 0x80,
    "RPL": 0x70,
    "OVRS2": 0x00,
}

_textbox_pos_map = {
    "BM": 0x00,
    "MM": 0x01,
    "TM": 0x02,
    "TL": 0x03,
    "TR": 0x04,
    "BL": 0x05,
    "BR": 0x06,
}

_textbox_vis_map = {
    "NV": 0x00,
    "V16": 0x10,
    "DV": 0x20,
    "SV": 0x40,
    "NI": 0x80,
    "ZY": 0x90,
}

_zenny_map = {
    "ZR": 0x00,
    "ZL": 0x01,
    "ZT": 0x02,
    "ZB": 0x03,
}

_portrait_source_map = {
    "AREA": 0x00,
    "DIR": 0x40,
    "DEF": 0x50,
    "AREAM": 0x80,
    "DEFM": 0xd0,
    "RA": 0xc0,  
}

_portrait_pos_map = {
    "L": 0x00,
    "C": 0x10,
    "R": 0x40,
    "D": 0x50,
    "LL": 0x80,
    "RR": 0xc0,
}

_inventory_map = {
    "ITEM": 0x00,
    "WEAPON": 0x01,
    "ARMOR": 0x02,
    "ACC": 0x03,
    "SPELL": 0x04,
    "KEY": 0x05,
}

_typing_map = {
    "TRUE": 0x00,
    "FALSE": 0x01,
}

comando_map = {
    "POR": 0x17,
    "CLEAR": 0xFF,
    "PARTY": 0x04,
    "COLOR": 0x05,
    "/COLOR": 0x06,
    "DUR": 0x16,
    "INV": 0x09,
    "TB": 0x0C,
    "SELECTION": 0x14,
    "PLACEHOLDER": 0x07,
}

def process_text_init(source_filename, posicao=0):
    txt_path = Path(source_filename)

    if txt_path.suffix.lower() != ".txt":
        txt_path = txt_path.with_suffix(".txt")

    with open(txt_path, "r", encoding="utf-8") as f:
        source = f.read()

    if posicao >= len(source):
        return None

    # Encontra o início do próximo bloco pelo %
    fim = source.find("%", posicao + 1)

    if fim == -1:
        # Não existe mais %, então processa o restante
        source_parte = source[posicao:]
        Fim_texto = len(source)
    else:
        # Para antes do %
        source_parte = source[posicao:fim]
        Fim_texto = fim
    print(f"[INIT] primeiros bytes da parte = {source_parte[:30]!r}", flush=True)

    source_tree = parser4.parse(source_parte)

    transformer = SyntaxTransformer()
    source_transform = transformer.transform(source_tree)

    ptsize = transformer.ptsize

    byte_string, original_len = Processor(
        ptsize=ptsize
    ).process(source_transform)
    print(f"[INIT] byte_string len = {len(byte_string)}", flush=True)

    print(f"[INIT] Fim_texto = {Fim_texto}", flush=True)
    return byte_string, original_len, Fim_texto

def process_text(source_filename, posicao=0):
    txt_path = Path(source_filename)

    if txt_path.suffix.lower() != ".txt":
        txt_path = txt_path.with_suffix(".txt")

    with open(txt_path, "r", encoding="utf-8") as f:
        source = f.read()

    if posicao >= len(source):
        return None

    # Encontra o fim do bloco atual
    fim = source.find("$~", posicao)

    if fim == -1:
        # Não existe mais $~, então processa o restante
        source_parte = source[posicao:]
        Fim_texto = len(source)
    else:
        # Inclui o $~ no bloco atual
        source_parte = source[posicao:fim + 2]

        # Próxima leitura começa no primeiro caractere depois do $~
        Fim_texto = fim + 3

    source_tree = parser4.parse(source_parte)

    transformer = SyntaxTransformer()
    source_transform = transformer.transform(source_tree)

    ptsize = transformer.ptsize

    byte_string, original_len = Processor(
        ptsize=ptsize
    ).process(source_transform)

    return byte_string, original_len, Fim_texto


class SyntaxTransformer(Transformer):

    start = list
    #variables = dict
    safe_text = list

    def __init__(self, is_dat=False):
        super().__init__()
        self.is_dat = is_dat
        self.ptsize = None

    def __default__(self, data, children, meta):
        # Isso lida com qualquer regra que o Lark não encontrou explicitamente
        return children[0] if len(children) == 1 else children


    def __getattr__(self, name):
        def wrapper(*args, **kwargs):
            return args[0]
        return wrapper

    def _flatten(self, base):
        if isinstance(base, int):
            base = [base]

        if len(base) == 1 and isinstance(base[0], list):
            base = base[0]
        return base

    def variable(self, v):
        return {str(v[0]).upper(): v[2]}

    def variables(self, items):
        if not items:
            return None

        merged = {}
        for item in items:
            if isinstance(item, dict):
                merged.update(item)

        return merged

    def start(self, items):

        #print("===== START =====")
        #for i, item in enumerate(items):
            #print(i, type(item), repr(item))

        byte_array = []

        for item in items:
            if isinstance(item, list):
                byte_array.extend(item)
            elif item is None:
                pass
            else:
                print("START IGNOROU:", repr(item), type(item))

        return byte_array

    def concat(self, items):
        ret = []

        for item in items:
            if isinstance(item, int):
                ret.append(item)

            elif isinstance(item, (list, tuple)):
                ret.extend(self.concat(item))

            else:
                raise TypeError(
                    f"Tipo inesperado no concat: "
                    f"{type(item).__name__} = {item!r}")

        return ret

    def texto(self, items):
        resultado = []

        for item in items:
            if isinstance(item, int):
                resultado.append(item)
            elif isinstance(item, list):
                resultado.extend(item)
            else:
                resultado.extend(ord(c) for c in str(item))

        return resultado

    def hex_number(self, h):
        h, = h
        return int(h[2:], base=16)


    def number(self, n):
        n, = n
        return int(n)


    def int_var(self, v):
        return v[0]
    
    def string_var(self, v):
        return str(v[0])[1:-1]

    def safe_chars(self, c):
        return ord(c[0])

    def line_break(self, items):
        return [0x01]

    def page_break(self, items):
        return [0x02]

    def string_end(self, items):
        return [0x00]

    def final_string_end(self, items):
        return [0x00, 0x00]

    def inline_string(self, items):
        return items[0]

    def pointer_chain(self, p):
        result = []

        for item in p:
            if isinstance(item, Token) and item.type == "AT":
                result.append(-1)
            elif isinstance(item, list):
                result.extend(item)

        return result

    def inline_color(self, c):
        color = int(str(c[1]), 16)

        conteudo = []
        for item in c[2:-1]:
            if isinstance(item, list):
                conteudo.extend(item)
            elif isinstance(item, int):
                conteudo.append(item)

        end = [0x06, 0x20] if str(c[-1]).endswith(" ") else [0x06]

        return [0x05, color, *conteudo, *end]

    def effect_macro(self, e):
        effect = str(e[-1]).upper()
        content = e[1]

        return [0x0D] + content + [0x0E, 0x0F, _effect_map[effect]]
    
    def pause(self, p):
        p0, p1 = p
        return p0 + [0x0b] + p1


    def halfspace(self, l):
        l0, l1 = l
        return p0 + [0x0e] + p1

    def party_macro(self, m):
        member = str(m[1]).upper()

        if member.startswith("0X"):
            member_byte = int(member, 16)
        else:
            member_byte = _party_map[member]

        result = [0x04, member_byte]
        return result

    def duration_macro(self, m):
        value = int(str(m[1]), 16)
        return [0x16, value]
        
    def macro_block(self, m):
        return m[0]

    def ptsize_line(self, c):
        self.ptsize = c[0]
        return []


    def selection_macro(self, m):
        byte1 = int(str(m[1]), 16)
        byte3 = int(str(m[3]), 16)

        opcode = 0x12 if self.is_dat else 0x14
        valor = str(m[2])

        if valor.startswith("0x"):
            byte2 = int(valor, 16)
        else:
            byte2 = _selection_map[valor]
        return [opcode, byte1, byte2, byte3]

    def zenny_macro(self, m):
        zenny = str(m[1]).upper()

        if zenny.startswith("0X"):
            zenny_byte = int(zenny, 16)
        else:
            zenny_byte = _zenny_map[zenny]

        return [0x1C, zenny_byte]

    def inventory_macro(self, m):

        b1 = int(str(m[0]), 16)
        b2 = int(str(m[1]), 16)

        return [0x09, b1, b2]


    def typing_macro(self, m):
        value = int(str(m[1]), 16)
        return [0x10, value]


    def unk_macro(self, m):
        #print("unk_macro:", m)
        value = int(str(m[1]), 16)
        return [value]

    def unknown_macro(self, m):
        return m[1] % 255

    def textbox_macro(self, m):

        textbox_pos = str(m[1]).upper()
        textbox_vis = str(m[2]).upper()

        if textbox_pos.startswith("0X"):
            pos = int(textbox_pos, 16)
        else:
            pos = _textbox_pos_map[textbox_pos]

        byte = pos | _textbox_vis_map[textbox_vis]

        return [0x0C, byte]

    def symbol_macro(self, m):
        value = int(str(m[1]), 16)
        return [value]

    def symbol2_macro(self, items):
        value = int(str(items[1]), 16)
        return [0x15, value]

    def placeholder_macro(self, m):
        value = int(str(m[1]), 16)
        opcode = 0x07
        return [opcode, value]

    def portrait_macro(self, m):

        source = str(m[1]).upper()
        pidx = int(str(m[2]), 16)
        pos = str(m[3]).upper()
        pal = int(str(m[4]), 16)


        if source.startswith("0X"):
            byte1 = int(source, 16) | pidx
        else:
            byte1 = _portrait_source_map[source] | pidx
        byte2 = _portrait_pos_map[pos] | pal

        opcode = 0x14 if self.is_dat else 0x17
        return [opcode, byte1, byte2]


    def portrait_clear(self, m):
        return [0x17, 0xff, 0xff]


    def ref18_macro(self, items):
        value = int(str(items[0]), 16)
        return [0x18, value]


    def reference_macro(self, m):
        byte1 = int(str(m[1]), 16)
        byte2 = int(str(m[2]), 16)

        return [0x19, byte1, byte2]


    def multiline_formatting(self, f):
        return f[0]


class Processor():
    def __init__(self, as_bytes=True, ptsize=None):
        self.as_bytes = as_bytes
        self.ptsize = ptsize

    def process(self, source_transform):
        byte_array = source_transform

        ret_ptr, ret_str, pos = [], [], 0

        # print("\n========== BYTE_ARRAY COMPLETO ==========")
        # print(byte_array)
        # print("========== FIM BYTE_ARRAY ==========\n")

        for i in byte_array:
            if i >= 0:
                ret_str.append(i)
                pos += 1
            else:
                ponteiro = self.ptsize + pos

                ret_ptr.extend(int.to_bytes(self.ptsize + pos, 2, "little"))

        ptr_remainder = (-len(ret_ptr)) % self.ptsize
        ret_ptr.extend(int.to_bytes(len(ret_str) + self.ptsize - 1, 2, "little") * (ptr_remainder // 2))

        original_len = len(ret_ptr + ret_str)
        print("DEBUG original_len =", original_len)

        return (bytes(ret_ptr + ret_str) if self.as_bytes else ret_ptr + ret_str), original_len