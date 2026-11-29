import sys
import os
import argparse

import src.lexer as lexer_module
from src.parser import criar_parser, parser_errors
import src.parser as parser_module
from src.semantic import AnalisadorSemantico

def formatar_tabela_simbolos(simbolos):
    linhas = []
    linhas.append("┌─────┬──────────────┬───────────┬──────────────────────┬─────────────┬───────┬─────────┐")
    linhas.append("│ #   │ Nome         │ Categoria │ Tipo / Assinatura    │ Escopo      │ Nível │ Posição │")
    linhas.append("├─────┼──────────────┼───────────┼──────────────────────┼─────────────┼───────┼─────────┤")
    for i, s in enumerate(simbolos, 1):
        if s.categoria == 'funcao':
            params_str = f"({', '.join(s.params)}) -> {s.tipo}"
        else:
            params_str = s.tipo
        pos = f"{s.linha}:{s.coluna}" if s.linha > 0 else "pré-definida"
        linhas.append(f"│ {i:<3} │ {s.nome:<12} │ {s.categoria:<9} │ {params_str:<20} │ {s.escopo:<11} │ {s.nivel:<5} │ {pos:<7} │")
    linhas.append("└─────┴──────────────┴───────────┴──────────────────────┴─────────────┴───────┴─────────┘")
    return "\n".join(linhas)

def analisar_codigo(codigo, mostrar_detalhes=True):
    # Fase 1: Análise Léxica
    lexer = lexer_module.criar_lexer()
    parser_module.current_input_text = codigo
    parser_module.parser_errors.clear()

    # Fase 2: Análise Sintática
    parser = criar_parser()
    ast = parser.parse(codigo, lexer=lexer)

    # Fase 3: Análise Semântica
    semantico = AnalisadorSemantico()
    if ast:
        semantico.analisar(ast)

    todos_erros = lexer_module.lexer_errors + parser_module.parser_errors + semantico.erros
    todos_erros.sort(key=lambda e: (e['linha'], e['coluna']))

    if mostrar_detalhes:
        print("\n" + "="*70)
        print("ÁRVORE SINTÁTICA (AST)")
        print("="*70)
        if ast:
            for l in ast.exibir():
                print(l)
        else:
            print("  (Árvore não gerada devido a erros sintáticos)")

        print("\n" + "="*70)
        print("TABELA DE SÍMBOLOS")
        print("="*70)
        print(formatar_tabela_simbolos(semantico.tabela.historico_simbolos))

        print("\n" + "="*70)
        print("ERROS ENCONTRADOS")
        print("="*70)
        if not todos_erros:
            print("  Nenhum erro encontrado.")
        else:
            for err in todos_erros:
                print(f"  [{err['fase']}] Linha {err['linha']}, Coluna {err['coluna']}: {err['mensagem']}")

        print("\n" + "="*70)
        status = "PROGRAMA ACEITO" if len(todos_erros) == 0 else "PROGRAMA REJEITADO"
        n_lex = len(lexer_module.lexer_errors)
        n_sin = len(parser_module.parser_errors)
        n_sem = len(semantico.erros)
        print(f"  Resultado: {status} (Léxicos: {n_lex} | Sintáticos: {n_sin} | Semânticos: {n_sem})")
        print("="*70 + "\n")

    return {
        'ast': ast,
        'simbolos': semantico.tabela.historico_simbolos,
        'erros': todos_erros,
        'n_lex': len(lexer_module.lexer_errors),
        'n_sin': len(parser_module.parser_errors),
        'n_sem': len(semantico.erros),
        'aceito': len(todos_erros) == 0
    }

def main():
    p = argparse.ArgumentParser(description="Analisador Léxico, Sintático e Semântico - MiniLang")
    p.add_argument("arquivo", nargs="?", help="Caminho do arquivo de código-fonte (.mini)")
    args = p.parse_args()

    if args.arquivo:
        if not os.path.exists(args.arquivo):
            print(f"Erro: Arquivo '{args.arquivo}' não encontrado.")
            sys.exit(1)
        with open(args.arquivo, 'r', encoding='utf-8') as f:
            codigo = f.read()
    else:
        print("Insira o código-fonte (Ctrl+D para finalizar no Linux):")
        codigo = sys.stdin.read()

    analisar_codigo(codigo)

if __name__ == "__main__":
    main()
