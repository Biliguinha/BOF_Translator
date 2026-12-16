import sys
import shutil
import time
from pathlib import Path
from emi_tools import validate, find_toc, find_toc2, browse_toc_dat, find_toc_pc #type: ignore
import traceback

def editor(source_filename, verbose, new, mode, copy, double_pointer, original_len, byte_string, ciclo=0, original_len_total=0):
    if double_pointer and mode == "4":
        from parser4_double_pointer import parser4 as parser, SyntaxTransformer, Processor
    elif mode == "3":
        from parser3 import parser3 as parser, SyntaxTransformer, Processor
    elif mode == "4":
        from parser4 import parser4 as parser, process_text
    elif mode == "5":
        from parser4 import parser4 as parser, process_text_init
    else:
        raise ValueError(f"Modo {mode} não suportado!")

    # =========================================================================
    # DEFINE OS CAMINHOS ANTES DE TUDO
    # =========================================================================
    txt_path = Path(source_filename)
    if txt_path.suffix.lower() != ".txt":
        txt_path = txt_path.with_suffix(".txt")

    game_path = txt_path.with_suffix('.EMI')
    if not game_path.exists():
        game_path = txt_path.with_suffix('.DAT')

    is_dat = game_path.name.lower().endswith(".dat")
    is_emi = game_path.name.lower().endswith(".emi")

    def inject_emi(toc_pos=0):
        nonlocal byte_string, original_len

        toc = target_file.read(0x800)

        while True:
            toc_addr, start_pos, size = find_toc2(toc)

            if start_pos is None:
                break

            target_file.seek(start_pos)

        # =========================================================================
        # 2. COMPILAÇÃO E VALIDAÇÃO DO TEXTO (ANTES DO R+B - CONFORME SEU ORIGINAL)
        # =========================================================================

            tamanho_texto_original = size
            limite_inferior = (tamanho_texto_original // 2048) * 2048
            limite_superior = limite_inferior + 2048
            print(f"limite_inferior = {limite_inferior}")
            print(f"limite_superior = {limite_superior}")

            tamanho_novo = original_len

            if tamanho_novo <= limite_inferior or tamanho_novo > limite_superior:
                raise ValueError(
                    f"Tamanho inválido: {tamanho_novo} bytes. "
                    f"Faixa permitida: {limite_inferior + 1}–{limite_superior} bytes.")

        # =========================================================================
        # 3. INJEÇÃO DOS BYTES EM MEMÓRIA
        # =========================================================================

            tamanho_para_gravar = original_len
            print(f"Tamanho original para gravar: {original_len} bytes")

            bytes_tamanho = tamanho_para_gravar.to_bytes(4, "little")           
            target_file.seek(0)
            buffer_completo = bytearray(target_file.read())

            # Atualiza o tamanho e a assinatura na TOC
            padding = -size % 2048

            if padding:
                str_remainder = -original_len % 2048
                byte_string += bytes([0x5F]) * str_remainder

            buffer_completo[toc_addr : toc_addr + 4] = bytes_tamanho
            buffer_completo[toc_addr + 8 : toc_addr + 12] = byte_string[:4]
            buffer_completo[start_pos : start_pos + len(byte_string)] = byte_string

            return buffer_completo

    def inject_init():
        nonlocal byte_string, original_len

        # 1. Lê o arquivo completo para o buffer em memória
        target_file.seek(0)
        buffer_completo = bytearray(target_file.read())

        # 2. Localiza a tabela de cabeçalhos interna do init.emi
        toc = bytes(buffer_completo[:0x800])
        toc_entry, toc_addr, inicio_cabecalho_offset, size_original_toc, toc_pos = find_toc(toc)

        if inicio_cabecalho_offset is None:
            raise ValueError("Tabela de cabeçalhos não localizada pelo find_toc!")

        header_size = int.from_bytes(
            buffer_completo[
                inicio_cabecalho_offset:
                inicio_cabecalho_offset + 4
            ],
            "little"
        )

        # =========================================================================
        # 3. IDENTIFICA A POSIÇÃO INICIAL DA SUBSEÇÃO ATUAL (START_POS)
        # =========================================================================

        endereco_cabecalho = inicio_cabecalho_offset + (ciclo * 4)
        valor_cabecalho = int.from_bytes(
            buffer_completo[endereco_cabecalho : endereco_cabecalho + 4], 
            "little"
        )
        
        # A subseção atual começa exatamente aqui (ex: 0x0018 no ciclo 0)
        start_pos = inicio_cabecalho_offset + valor_cabecalho

        # =========================================================================
        # 4. CALCULA O ESPAÇO FÍSICO EXATO QUE A SUBSEÇÃO OCUPAVA NO ORIGINAL
        # =========================================================================
        if ciclo == 5:
            # No último ciclo, o bloco vai até o fim determinado pela TOC principal do EMI
            fim_original_bloco = inicio_cabecalho_offset + size_original_toc
            size_antigo = fim_original_bloco - start_pos
        else:
            # Nos ciclos 0 a 4, o tamanho é rigorosamente a distância até o início da próxima subseção
            endereco_proximo_ponteiro = endereco_cabecalho + 4
            offset_relativo_proximo = int.from_bytes(
                buffer_completo[endereco_proximo_ponteiro : endereco_proximo_ponteiro + 4], 
                "little"
            )
            size_antigo = offset_relativo_proximo - valor_cabecalho

        # =========================================================================
        # 5. INJETA A BYTE_STRING COMPLETA DA SUBSEÇÃO ATUAL NO BUFFER
        # =========================================================================
        novo_buffer = bytearray()
        novo_buffer += buffer_completo[:start_pos]
        novo_buffer += byte_string  # Grava a massa completa gerada pelo seu parser
        novo_buffer += buffer_completo[start_pos + size_antigo:]
        buffer_completo = novo_buffer

        if ciclo == 5:
            tamanho_total_final = original_len_total + header_size

            # =========================================================================
            # VALIDAÇÃO DO TAMANHO TOTAL DO INIT (MESMA REGRA DE SETOR DE 2048 BYTES)
            # =========================================================================
            tamanho_texto_original = size_original_toc
            limite_inferior = (tamanho_texto_original // 2048) * 2048
            limite_superior = limite_inferior + 2048
            print(f"limite_inferior = {limite_inferior}")
            print(f"limite_superior = {limite_superior}")

            tamanho_novo = tamanho_total_final

            # if tamanho_novo <= limite_inferior or tamanho_novo > limite_superior:
                # raise ValueError(
                    # f"Tamanho inválido: {tamanho_novo} bytes. "
                    # f"Faixa permitida: {limite_inferior + 1}–{limite_superior} bytes.\n "
                    # f"ATENÇÃO: Os ciclos anteriores já foram gravados — restaure o backup do INIT.EMI antes de tentar novamente!"
                # )

            fim_dados = inicio_cabecalho_offset + tamanho_total_final

            padding = -tamanho_total_final % 2048

            buffer_completo = (
                buffer_completo[:fim_dados]
                + bytes([0x5F]) * padding
            )

        # =========================================================================
        # 6. ATUALIZA OS PONTEIROS SEGUINTES DO CABEÇALHO GLOBAL
        # =========================================================================
        # O delta real é a diferença de bytes entre o que você está injetando e o que existia antes
        delta_tamanho = len(byte_string) - size_antigo

        # Atualiza o offset de todas as subseções que vêm DEPOIS da atual na tabela global
        indice_proximos = ciclo + 1
        while indice_proximos < 6:
            end_ptr_proximos = inicio_cabecalho_offset + (indice_proximos * 4)
            
            ptr_relativo_atual = int.from_bytes(
                buffer_completo[end_ptr_proximos : end_ptr_proximos + 4], 
                "little"
            )
            
            if ptr_relativo_atual == 0:
                break
                
            # Desloca o ponteiro de 4 bytes para acompanhar a expansão ou contração do arquivo
            novo_ptr_relativo = ptr_relativo_atual + delta_tamanho
            buffer_completo[end_ptr_proximos : end_ptr_proximos + 4] = novo_ptr_relativo.to_bytes(4, "little")

            indice_proximos += 1

        # =========================================================================
        # 7. ATUALIZAÇÃO DO TAMANHO GLOBAL NA TOC PRINCIPAL SE NECESSÁRIO
        # =========================================================================
        if toc_addr > 0:
            tamanho_total_final = original_len_total + header_size

            buffer_completo[toc_addr : toc_addr + 4] = (
                tamanho_total_final.to_bytes(4, "little")
            )

        return buffer_completo

# =========================================================================
# 1. LEITURA DA TOC DO ARQUIVO DO JOGO
# =========================================================================
    def inject_dat():

        toc = target_file.read()
        target_file.seek(0)

        if not validate(toc):
            raise ValueError(f"Target file {game_path.name} is not a valid game file!")

        toc_entries = browse_toc_dat(toc, target_file)
        text_entry = find_toc_pc(toc_entries, target_file)
        if text_entry is None:
            raise ValueError(f"Não foi possível encontrar a seção de texto na TOC do DAT!")
        start_pos = text_entry["start"]
        size = text_entry["size"]
        target_file.seek(start_pos)

        toc_addr = text_entry["toc_addr"]
        text_index = text_entry["index"]
        toc_count = text_entry["count"]
        toc_entry_size = text_entry["entry_size"]

        next_toc_addr = text_entry["next_toc_addr"]
        next_start = text_entry["next_start"]
        next_size = text_entry["next_size"]

        # =========================================================================
        # 3. INJEÇÃO DOS BYTES EM MEMÓRIA
        # =========================================================================

        tamanho_para_gravar = len(byte_string)

        bytes_tamanho = tamanho_para_gravar.to_bytes(4, "little")
        
        target_file.seek(0)
        buffer_completo = bytearray(target_file.read())

        # Atualiza o tamanho e a assinatura na TOC
        # 1. Atualiza o size do bloco de texto na TOC
        buffer_completo[toc_addr + 4:toc_addr + 8] = bytes_tamanho

        # 2. Atualiza os starts de todos os blocos posteriores
        delta = len(byte_string) - size

        for i in range(text_index + 1, toc_count):
            entry_addr = i * toc_entry_size

            old_start = int.from_bytes(
                buffer_completo[entry_addr:entry_addr + 4],
                "little")

            old_size = int.from_bytes(
                buffer_completo[entry_addr:entry_addr + 4 + 4],
                "little")

            if old_start == 0 or old_size == 0:
                continue

            new_start = old_start + delta

            buffer_completo[entry_addr:entry_addr + 4] = (
                new_start.to_bytes(4, "little"))

        # 3. Agora desloca fisicamente os dados
        novo_buffer = bytearray()
        novo_buffer += buffer_completo[:start_pos]
        novo_buffer += byte_string
        novo_buffer += buffer_completo[start_pos + size:]
        buffer_completo = novo_buffer
        return buffer_completo

    with open(game_path, "r+b") as target_file:

        if mode == "5":
            buffer_completo = inject_init()

        elif is_emi:
            buffer_completo = inject_emi()

        elif is_dat:
            buffer_completo = inject_dat()


        # =========================================================================
        # 4. SALVAMENTO DEFINITIVO NO DISCO
        # =========================================================================
        print("target_file.closed antes de salvar =", target_file.closed)
        target_file.seek(0)
        target_file.write(buffer_completo)
        target_file.truncate()