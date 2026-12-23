from lark import Lark
from lark import Transformer, Token
from pathlib import Path
import inspect
import traceback
import sys
import os

with open(r"D:\Gabriel\traducao\grammars\bof3_grammar.lark", "r") as f:
    grammar = f.read()

parser3 = Lark(grammar, start="start", parser="lalr")

punct_map = {
    "(": 0x3a,
    ")": 0x3b,
    ",": 0x3c,
    "-": 0x3d,
    ".": 0x3e,
    "/": 0x3f,
    "?": 0x5c,
    "!": 0x5d,
    "+": 0x8b,
    "~": 0x8c,
    "&": 0x8d,
    "\'": 0x8e,
    ":": 0x8f,
    "\"": 0x90,
    ";": 0x91,
    "%": 0x93,
}

color_map = {
    "PURPLE": 0x01,
    "RED": 0x02,
    "CYAN": 0x03,
    "YELLOW": 0x04,
    "PINK": 0x05,
    "GREEN": 0x06,
    "BLACK": 0x07,
}

effect_map = {
    "SHK_S": 0x00,
    "SHK_L": 0x01,
    "SHK_P": 0x02,
    "BIG0_S": 0x03,
    "BIG1_S": 0x04,
    "BIG2_S": 0x05,
    "BIG0_L": 0x06,
    "BIG1_L": 0x07,
    "BIG2_L": 0x08,
    "BIG0_P": 0x09,
    "BIG1_P": 0x0a,
    "BIG2_P": 0x0b,
    "SML0_S": 0x0c,
    "SML1_S": 0x0d,
    "SML2_S": 0x0e,
    "SML0_L": 0x0f,
    "SML1_L": 0x10,
    "SML2_L": 0x11,
    "SML0_P": 0x12,
    "SML1_P": 0x13,
    "SML2_P": 0x14,
    "WAV_L": 0x15,
    "WAV_H": 0x16,
    "JMP0": 0x17,
    "JMP1": 0x18,
    "JMP2": 0x19,
}

party_map = {
    "RYU": 0x00,
    "NINA": 0x01,
    "GARR": 0x02,
    "TEEPO": 0x03,
    "REI": 0x04,
    "MOMO": 0x05,
    "PECO": 0x06,
}

selection_map = {
    "OVR": 0x00,
    "NEW": 0x10,
}

textbox_pos_map = {
    "BM": 0x00,
    "MM": 0x01,
    "TM": 0x02,
    "TL": 0x03,
    "TR": 0x04,
    "BL": 0x05,
    "BR": 0x06,
}

textbox_vis_map = {
    "NV": 0x00,
    "SV": 0x40,
    "NI": 0x80,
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
        source_parte = source[posicao:]
        Fim_texto = len(source)
    else:
        source_parte = source[posicao:fim]
        Fim_texto = fim

    source_tree = parser3.parse(source_parte)

    transformer = SyntaxTransformer()
    source_transform = transformer.transform(source_tree)

    ptsize = transformer.ptsize

    byte_string, original_len = Processor(
        ptsize=ptsize
    ).process(source_transform)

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
        source_parte = source[posicao:]
        Fim_texto = len(source)
    else:
        source_parte = source[posicao:fim + 2]
        Fim_texto = fim + 3

    source_tree = parser3.parse(source_parte)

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


    def variable(self, v):
        return (str(v[0]).upper(), v[2])
        

    def int_var(self, v):
        return v[0]
    

    def string_var(self, v):
        return str(v[0])[1:-1]
    

    def space(self, s):
        return 0xff

    
    def punct(self, p):
        p, = p
        return punct_map[p]

    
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


    def string_text(self, s):
        return self.concat(s)


    def string(self, s):
        return s[0]


    def content_string(self, s):
        return [-1] + s[0] + [0x00]

    
    def content(self, c):
        return self.concat(c)


    def inline_formatting(self, f):
        return self.concat(f)

    
    def inline_color(self, c):
        color = int(str(c[1]), 16)

        conteudo = []
        for item in c[2:-1]:
            if isinstance(item, list):
                conteudo.extend(item)
            elif isinstance(item, int):
                conteudo.append(item)

        end = [0x06, 0xFF] if str(c[-1]).endswith(" ") else [0x06]

        return [0x05, color, *conteudo, *end]


    def effect_macro(self, e):
        effect = str(e[-1]).upper()
        content = e[1]

        return [0x0D] + content + [0x0E, 0x0F, effect_map[effect]]

    
    def pause(self, p):
        p0, p1 = p
        return p0 + [0x0b] + p1


    def pointer_chain(self, p):
        result = []

        for item in p:
            if isinstance(item, Token) and item.type == "AT":
                result.append(-1)
            elif isinstance(item, list):
                result.extend(item)

        return result


    def macro_block(self, m):
        return m[0]
    

    def symbol_macro(self, m):
        value = int(str(m[1]), 16)
        return [value]


    def selection_macro(self, m):
        arg1 = int(str(m[1]), 16)
        sel_token = str(m[2]).upper()
        sel = int(sel_token, 16) if sel_token.startswith("0X") else selection_map[sel_token]
        arg2 = int(str(m[3]), 16)

        return [0x14, arg1, 0x0C, sel | arg2]


    def textbox_macro(self, m):

        textbox_pos = str(m[1]).upper()
        textbox_vis = str(m[2]).upper()

        if textbox_pos.startswith("0X"):
            pos = int(textbox_pos, 16)
        else:
            pos = textbox_pos_map[textbox_pos]

        byte = pos | textbox_vis_map[textbox_vis]

        return [0x0C, byte]

    
    def party_macro(self, m):
        member = str(m[1]).upper()

        if member.startswith("0X"):
            member_byte = int(member, 16)
        else:
            member_byte = party_map[member]

        result = [0x04, member_byte]
        return result


    def placeholder_macro(self, m):
        value = int(str(m[1]), 16)
        opcode = 0x07
        return [opcode, value]


    def duration_macro(self, m):
        return [0x16, m[1]]



    def unk_macro(self, m):
        #print("unk_macro:", m)
        value = int(str(m[1]), 16)
        return [value]


    def ptsize_line(self, c):
        self.ptsize = c[0]
        return []


class Processor():
    def __init__(self, as_bytes=True, ptsize=None):
        self.as_bytes = as_bytes
        self.ptsize = ptsize


    def process(self, source_transform):
        byte_array = source_transform

        ret_ptr, ret_str, pos = [], [], 0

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
