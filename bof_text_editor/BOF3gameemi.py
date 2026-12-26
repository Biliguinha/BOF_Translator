ARQUIVO_EMI = r"D:\Breath of Fire III (Definitive Edition v1.5)\BIN\ETC\GAME.EMI"
ARQUIVO_TXT = r"D:\Gabriel\traducao\game_emi_itens.txt"

# (nome_secao, offset_inicial_do_texto, passo_em_bytes, offset_limite_exclusivo)
SECOES = [
    ("ITENS",               0x33964, 18, 0x33FDC),
    ("ITENS_CHAVE",         0x33FDC, 18, 0x340F4),  # termina antes do bloco de Armas
    ("ARMAS",               0x340F4, 24, 0x348A4),
    ("ARMADURAS_E_ESCUDOS", 0x348A4, 22, 0x34E7C),
    ("ACESSORIOS_E_PESCA",  0x34E7C, 20, 0x35284),
    ("MAGIAS_E_SKILLS", 0x35720, 20, 0x368D4),
]

TAM_TEXTO = 12


def decodificar_nome(bruto: bytes) -> str:
    nulo = bruto.find(b"\x00")
    if nulo != -1:
        bruto = bruto[:nulo]
    # 0xFF = espaço, 0x8E = apóstrofo no jogo
    texto = bruto.replace(b"\xFF", b" ").replace(b"\x8E", b"'")
    return texto.decode("latin-1", errors="replace")


def codificar_nome(texto: str) -> bytes:
    dados = texto.encode("latin-1", errors="replace")
    dados = dados.replace(b" ", b"\xFF").replace(b"'", b"\x8E")
    if len(dados) > TAM_TEXTO:
        print(f"  [AVISO] Texto com mais de {TAM_TEXTO} bytes (truncado): '{texto}'")
        dados = dados[:TAM_TEXTO]
    return dados.ljust(TAM_TEXTO, b"\x00")


def extrair():
    with open(ARQUIVO_EMI, "rb") as f:
        dados = f.read()

    linhas = []
    for nome_sec, inicio, passo, fim in SECOES:
        linhas.append(f"# === {nome_sec} (passo={passo}) ===")
        off = inicio
        while off < fim:
            if off + TAM_TEXTO <= len(dados):
                nome = decodificar_nome(dados[off:off + TAM_TEXTO])
                linhas.append(f"0x{off:05X}|{nome}")
            off += passo
        linhas.append("")

    with open(ARQUIVO_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    print(f"Extração concluída: {ARQUIVO_TXT}")


def injetar():
    with open(ARQUIVO_EMI, "rb") as f:
        dados = bytearray(f.read())

    total = 0
    with open(ARQUIVO_TXT, "r", encoding="utf-8") as f:
        for linha in f:
            linha = linha.rstrip("\r\n")
            if not linha or linha.startswith("#") or "|" not in linha:
                continue
            off_str, texto = linha.split("|", 1)
            off = int(off_str, 16)
            dados[off:off + TAM_TEXTO] = codificar_nome(texto)
            total += 1

    with open(ARQUIVO_EMI, "wb") as f:
        f.write(dados)

    print(f"Reinjeção concluída: {total} nomes gravados em {ARQUIVO_EMI}")


if __name__ == "__main__":
    # Troque para injetar() quando quiser gravar de volta
    extrair()