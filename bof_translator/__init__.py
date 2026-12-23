import sys
import os
import argparse
from pathlib import Path

#PROJECT_DIR = str(Path(__file__).resolve().parent)

# def trace_calls(frame, event, arg):
    # filename = frame.f_code.co_filename
    # nome = frame.f_code.co_name

    # if nome in ("<genexpr>", "wrapper", "__getattr__"):
        # return trace_calls

    # if filename.startswith(PROJECT_DIR):

        # depth = 0
        # f = frame.f_back

        # while f:
            # if f.f_code.co_filename.startswith(PROJECT_DIR):
                # depth += 1
            # f = f.f_back

        # if event == "call":
            # print(
                # "  " * depth
                # + f"[CALL] {Path(filename).name}::{nome}()"
            # )

        # elif event == "return":
            # print(
                # "  " * depth
                # + f"[RETURN] {Path(filename).name}::{nome}()"
            # )

    # return trace_calls

#sys.settrace(trace_calls)

cli_parser = argparse.ArgumentParser()
cli_parser.add_argument('operation', choices=['extract', 'extractdat', 'edit', 'edit2'])
cli_parser.add_argument('filename')
cli_parser.add_argument(
    '-v', 
    '--verbose', 
    action='store_true',
    help='toggle verbose mode')
cli_parser.add_argument(
    '-n', 
    '--new', 
    action='store_true',
    help='overwrite ou create a new file instead of patching the original file')
cli_parser.add_argument(
    '-c', 
    '--copy', 
    action='store_true',
    help='copy the file before applying the patch')
cli_parser.add_argument(
    '-o', 
    '--out', 
    default=None,
    help='set the name of the output file')
cli_parser.add_argument(
    '-m',
    '--mode',
    choices=['3', '4', '5'],
    help='set the mode (3, 4 or 5)')
cli_parser.add_argument(
    '-t', 
    '--toc',
    default=None,
    help='force extraction from the nth TOC entry')
cli_parser.add_argument(
    '-d', 
    '--double',
    action='store_true',
    help='use the double pointer extraction mode')

def main():
    args = cli_parser.parse_args()
    if args.operation.lower() == "edit":
        if args.mode == "3":
            from parser3 import process_text
        elif args.mode == "4":
            from parser4 import process_text
        else:
            raise ValueError(f"Modo inválido para edit: {args.mode}")

        txt_pos = 0
        toc_pos = 0
        resultado = process_text(args.filename, txt_pos)
        txt_pos = resultado[2]

        from editor import editor
        toc_pos = editor(
            args.filename,
            args.verbose,
            args.new,
            args.mode,
            args.copy,
            resultado[1],
            resultado[0],
        )

        resultado2 = process_text(args.filename, resultado[2])

        if not resultado2:
            # acabou o texto
            return

        toc_pos = editor(
            args.filename,
            args.verbose,
            args.new,
            args.mode,
            args.copy,
            resultado2[1],
            resultado2[0],
        )

    elif args.operation.lower() == "edit2":
        from parser4 import process_text_init
        from editor import editor

        txt_pos = 0
        original_len_total = 0

        for ciclo in range(6):
            # process_text_init retorna: (byte_string, original_len, Fim_texto)
            resultado = process_text_init(args.filename, txt_pos)

            original_len_total += resultado[1]

            if not resultado:
                return
            print(f"\n[INIT] original_len_total = {original_len_total}")


            # Segue a mesma ordem de parâmetros que você usa no modo comum:
            # resultado[1] é o original_len, resultado[0] é a byte_string
            editor(
                args.filename,
                args.verbose,
                args.new,
                args.mode,
                args.copy,
                args.double,
                resultado[1],  # original_len
                resultado[0],  # byte_string
                ciclo=ciclo,   # Passamos o ciclo atual para indexar os cabeçalhos internos do INIT
                original_len_total=original_len_total
            )

            # Atualiza a posição de leitura do texto para o próximo ciclo
            txt_pos = resultado[2]


    elif args.operation.lower() == "editdat":
        from editor import editor
        editor(args.filename, args.verbose, args.new, args.mode, args.copy, args.double)
    elif args.operation.lower() == "extract":
        from extractor import extractor
        extractor(args.filename, args.verbose, args.mode, args.toc, args.out, args.double)
    elif args.operation.lower() == "extractdat":
        from extractor import extractor
        extractor(args.filename, args.verbose, args.mode, args.toc, args.out, args.double)

if __name__ == "__main__":
    main()