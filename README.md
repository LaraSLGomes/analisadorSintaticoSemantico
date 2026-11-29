# Analisador Sintático e Semântico (AV3) — MiniLang

Projeto desenvolvido para a disciplina de **Aspectos Teóricos da Computação** da **Universidade de Fortaleza (UNIFOR)**.
- **Aluna:** Lara Stephanny Lima Gomes
- **Matrícula:** 2410494
- **Professor orientador:** Prof. Ronaldo Gonçalves

---

## 📌 Visão Geral
Este projeto é a evolução direta do simulador desenvolvido na **AV2**. Naquela etapa, construímos um analisador léxico manual e um Autômato com Pilha (AP) focado em verificar o equilíbrio de delimitadores aninhados (`()`, `[]` e `{}`).

Na presente etapa (**AV3**), integramos a análise léxica a um analisador sintático ascendente LALR(1) e um analisador semântico completo utilizando **Python 3 com a biblioteca PLY (Python Lex-Yacc)**:
- **Análise Léxica (`src/lexer.py`)**: Geração de tokens via expressões regulares compiladas com `ply.lex`, rastreamento posicional de linha e coluna, descarte de comentários (`//` e `/* */`) e captura contínua de erros léxicos.
- **Análise Sintática (`src/parser.py`)**: Gramática Livre de Contexto em LALR(1) compilada por `ply.yacc`, gerando a Árvore Sintática Abstrata (AST) e recuperando erros em delimitadores com a regra `error ';' | error '}'`.
- **Tabela de Símbolos (`src/symbol_table.py`)**: Pilha de escopos hierárquicos para resolução estática de nomes (escopo global, funções e blocos aninhados).
- **Análise Semântica (`src/semantic.py`)**: Percurso da AST com o padrão Visitor para validação de tipos, detecção de identificadores não declarados, proibição de duplicidade no mesmo escopo, checagem de condições booleanas e aridade de chamadas.

---

## 🚀 Instalação e Execução a partir de um Ambiente Limpo

### 1. Clonar o repositório
```bash
git clone https://github.com/LaraSLGomes/analisadorSintaticoSemantico.git
cd analisadorSintaticoSemantico
```

### 2. Configurar o ambiente virtual e instalar dependências
Recomenda-se o uso de um ambiente virtual Python (versão 3.8 ou superior):
```bash
python3 -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Executar a bateria de testes automatizados
O script de testes verifica não apenas a aprovação dos casos, mas valida a contagem exata de erros por fase e as posições de linha e coluna:
```bash
python3 run_tests.py
```

### 4. Analisar arquivos de teste individualmente
```bash
# Casos válidos
python3 main.py testes/validos/01_basico.mini
python3 main.py testes/validos/02_escopos_funcoes.mini
python3 main.py testes/validos/03_lacos_for.mini
python3 main.py testes/validos/04_programa_av2.mini

# Casos inválidos (léxico, sintático e semântico)
python3 main.py testes/invalidos/01_erros_lexicos.mini
python3 main.py testes/invalidos/02_erros_sintaticos.mini
python3 main.py testes/invalidos/03_erros_semanticos.mini
```

---

## 📁 Estrutura de Arquivos
```text
.
├── src/
│   ├── __init__.py
│   ├── lexer.py           # Especificação léxica com PLY (ply.lex)
│   ├── parser.py          # Especificação sintática LALR(1) (ply.yacc)
│   ├── ast_nodes.py       # Classes dos nós da AST com exibição de coordenadas
│   ├── symbol_table.py    # Pilha de escopos e tabela de símbolos
│   └── semantic.py        # Analisador semântico e checagem de tipos
├── testes/
│   ├── validos/           # Códigos de teste válidos
│   └── invalidos/         # Códigos com erros léxicos, sintáticos e semânticos
├── main.py                # Executável integrado com saída formatada
├── run_tests.py           # Testes automatizados com conferência de linha/coluna
├── requirements.txt       # Dependência do analisador (PLY)
├── Relatorio_AV3_Lara_Stephanny_2410494.pdf # Relatório técnico oficial em PDF
└── README.md
```
