import os
import glob
from main import analisar_codigo

# Especificação precisa do que cada teste DEVE produzir
CRITERIOS_VALIDOS = {
    "01_basico.mini": {
        "raiz_ast": "Programa",
        "min_filhos_ast": 5,
        "simbolos_esperados": ["x", "pi", "ativo", "msg", "dobro", "contador"]
    },
    "02_escopos_funcoes.mini": {
        "raiz_ast": "Programa",
        "min_filhos_ast": 4,
        "simbolos_esperados": ["global_val", "calcular", "a", "b", "parcial", "processar", "local_val", "res"]
    },
    "03_lacos_for.mini": {
        "raiz_ast": "Programa",
        "min_filhos_ast": 3,
        "simbolos_esperados": ["acumulador", "i", "status"]
    },
    "04_programa_av2.mini": {
        "raiz_ast": "Programa",
        "min_filhos_ast": 1,
        "simbolos_esperados": ["main", "x", "y"]
    },
}

CRITERIOS_INVALIDOS = {
    "01_erros_lexicos.mini": {
        "n_lex": 4,
        "n_sin": 3,
        "n_sem": 0,
        "erros_chave": [
            ("LÉXICO", 3, 12, "@"),
            ("LÉXICO", 4, 18, "#"),
            ("LÉXICO", 5, 16, "~"),
            ("LÉXICO", 6, 11, "$"),
        ]
    },
    "02_erros_sintaticos.mini": {
        "n_lex": 0,
        "n_sin": 2,
        "n_sem": 0,
        "erros_chave": [
            ("SINTÁTICO", 3, 1, "if"),
            ("SINTÁTICO", 7, 14, ";"),
        ]
    },
    "03_erros_semanticos.mini": {
        "n_lex": 0,
        "n_sin": 0,
        "n_sem": 9,
        "erros_chave": [
            ("SEMÂNTICO", 3, 1, "não declarada"),
            ("SEMÂNTICO", 7, 5, "já declarado"),
            ("SEMÂNTICO", 10, 5, "Incompatibilidade"),
            ("SEMÂNTICO", 11, 6, "Incompatibilidade"),
            ("SEMÂNTICO", 14, 1, "tipo 'bool'"),
            ("SEMÂNTICO", 22, 7, "escopo_local"),
            ("SEMÂNTICO", 25, 1, "funcaoInexistente"),
            ("SEMÂNTICO", 26, 1, "requer 2 argumento(s)"),
            ("SEMÂNTICO", 27, 1, "tipo incompatível"),
        ]
    }
}

def rodar_bateria_testes():
    print("=" * 80)
    print("      BATERIA DE TESTES AUTOMATIZADOS COM VALIDAÇÃO DE FASE E POSIÇÃO")
    print("=" * 80)

    total = len(CRITERIOS_VALIDOS) + len(CRITERIOS_INVALIDOS)
    acertos = 0

    print("\n--- CASOS VÁLIDOS (Critério: Zero erros, AST gerada e símbolos cadastrados) ---")
    for nome, crit in sorted(CRITERIOS_VALIDOS.items()):
        caminho = os.path.join("testes/validos", nome)
        if not os.path.exists(caminho):
            print(f"  [ ERRO ] Arquivo não encontrado: {caminho}")
            continue
        with open(caminho, 'r', encoding='utf-8') as f:
            code = f.read()
        res = analisar_codigo(code, mostrar_detalhes=False)

        # 1. Checa ausência de erros
        sem_erros = res['aceito'] and len(res['erros']) == 0
        
        # 2. Confirma diretamente a presença da AST e nós filhos
        ast_ok = (res['ast'] is not None and 
                  res['ast'].tipo_no == crit['raiz_ast'] and 
                  len(res['ast'].filhos) >= crit['min_filhos_ast'])

        # 3. Confirma presença de cada símbolo esperado na tabela
        nomes_tabela = {s.nome for s in res['simbolos']}
        simbolos_ok = all(s in nomes_tabela for s in crit['simbolos_esperados'])

        if sem_erros and ast_ok and simbolos_ok:
            acertos += 1
            print(f"  [ PASSOU ] {nome:<28} -> Programa aceito (AST: {len(res['ast'].filhos)} comandos | {len(res['simbolos'])} símbolos conferidos)")
        else:
            motivos = []
            if not sem_erros: motivos.append(f"{len(res['erros'])} erro(s)")
            if not ast_ok: motivos.append("AST incompleta ou ausente")
            if not simbolos_ok:
                faltantes = [s for s in crit['simbolos_esperados'] if s not in nomes_tabela]
                motivos.append(f"símbolos faltantes: {faltantes}")
            print(f"  [ FALHOU ] {nome:<28} -> Falha: {', '.join(motivos)}")

    print("\n--- CASOS INVÁLIDOS (Critério: Contagem precisa por fase e verificação de linha/coluna) ---")
    for nome, crit in sorted(CRITERIOS_INVALIDOS.items()):
        caminho = os.path.join("testes/invalidos", nome)
        if not os.path.exists(caminho):
            print(f"  [ ERRO ] Arquivo não encontrado: {caminho}")
            continue
        with open(caminho, 'r', encoding='utf-8') as f:
            code = f.read()
        res = analisar_codigo(code, mostrar_detalhes=False)

        # 1. Checa contagens de cada fase
        contagem_ok = (
            res['n_lex'] == crit['n_lex'] and
            res['n_sin'] == crit['n_sin'] and
            res['n_sem'] == crit['n_sem']
        )

        # 2. Checa erros específicos de linha, coluna e conteúdo
        erros_detalhados_ok = True
        for fase_esp, lin_esp, col_esp, trecho_msg in crit['erros_chave']:
            encontrado = any(
                e['fase'] == fase_esp and e['linha'] == lin_esp and e['coluna'] == col_esp and trecho_msg in e['mensagem']
                for e in res['erros']
            )
            if not encontrado:
                erros_detalhados_ok = False
                print(f"     -> Falha ao identificar: {fase_esp} na linha {lin_esp}, col {col_esp} contendo '{trecho_msg}'")

        if contagem_ok and erros_detalhados_ok:
            acertos += 1
            print(f"  [ PASSOU ] {nome:<28} -> Rejeitado exatamente como esperado:")
            print(f"             Léxicos: {res['n_lex']}/{crit['n_lex']} | Sintáticos: {res['n_sin']}/{crit['n_sin']} | Semânticos: {res['n_sem']}/{crit['n_sem']} (Posições validadas)")
        else:
            print(f"  [ FALHOU ] {nome:<28} -> Divergência detectada!")
            print(f"             Obtido: Léx={res['n_lex']}, Sint={res['n_sin']}, Sem={res['n_sem']}")
            print(f"             Esperado: Léx={crit['n_lex']}, Sint={crit['n_sin']}, Sem={crit['n_sem']}")

    print("\n" + "=" * 80)
    print(f"  Taxa de Conformidade: {acertos}/{total} ({acertos/total*100:.1f}%)")
    print("=" * 80 + "\n")
    return acertos == total

if __name__ == "__main__":
    sucesso = rodar_bateria_testes()
    exit(0 if sucesso else 1)
