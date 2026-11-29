import ply.yacc as yacc
from src.lexer import tokens, find_column
from src.ast_nodes import NoAST

# Precedência e associatividade de operadores
precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('left', 'EQ', 'NEQ'),
    ('left', 'LT', 'LE', 'GT', 'GE'),
    ('left', 'MAIS', 'MENOS'),
    ('left', 'MULT', 'DIV', 'MOD'),
    ('right', 'UNARY_NOT', 'UNARY_MINUS'),
)

parser_errors = []
current_input_text = ""

def get_coords(p, index=1):
    linha = p.lineno(index) if index <= len(p) - 1 else 1
    # cálculo de coluna usando lexpos se disponível
    try:
        lexpos = p.lexpos(index)
        line_start = current_input_text.rfind('\n', 0, lexpos)
        coluna = (lexpos - line_start) if line_start >= 0 else (lexpos + 1)
    except Exception:
        coluna = 1
    return linha, coluna

# Regras gramaticais

def p_programa(p):
    '''programa : lista_declaracoes'''
    linha, col = get_coords(p, 1) if p[1] else (1, 1)
    p[0] = NoAST("Programa", filhos=p[1], linha=linha, coluna=col)

def p_lista_declaracoes(p):
    '''lista_declaracoes : lista_declaracoes declaracao
                         | empty'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = []

def p_declaracao(p):
    '''declaracao : declaracao_var
                  | declaracao_func
                  | comando'''
    p[0] = p[1]

# Declaração de variável: tipo ID [= expr] ;
def p_declaracao_var(p):
    '''declaracao_var : tipo ID SEMICOLON
                      | tipo ID ATRIB expr SEMICOLON'''
    linha, col = get_coords(p, 2)
    filhos = [p[1]]  # NoAST do tipo
    if len(p) == 6:
        filhos.append(p[4])  # expressão de inicialização
    p[0] = NoAST("DeclVar", valor=p[2], filhos=filhos, linha=linha, coluna=col)

# Declaração de função: tipo ID ( parametros ) bloco
def p_declaracao_func(p):
    '''declaracao_func : tipo ID LPAREN lista_params_opt RPAREN bloco'''
    linha, col = get_coords(p, 2)
    tipo_retorno = p[1]
    params = p[4]
    corpo = p[6]
    no_params = NoAST("Parametros", filhos=params, linha=linha, coluna=col)
    p[0] = NoAST("DeclFunc", valor=p[2], filhos=[tipo_retorno, no_params, corpo], linha=linha, coluna=col)

def p_lista_params_opt(p):
    '''lista_params_opt : lista_params
                        | empty'''
    p[0] = p[1] if p[1] is not None else []

def p_lista_params(p):
    '''lista_params : lista_params COMMA param
                    | param'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_param(p):
    '''param : tipo ID'''
    linha, col = get_coords(p, 2)
    p[0] = NoAST("Param", valor=p[2], filhos=[p[1]], linha=linha, coluna=col)

# Tipos
def p_tipo(p):
    '''tipo : TYPE_INT
            | TYPE_FLOAT
            | TYPE_STRING
            | TYPE_BOOL
            | TYPE_VOID'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("Tipo", valor=p[1], linha=linha, coluna=col)

# Bloco de comandos: { lista_comandos }
def p_bloco(p):
    '''bloco : LBRACE lista_comandos RBRACE'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("Bloco", filhos=p[2], linha=linha, coluna=col)

def p_lista_comandos(p):
    '''lista_comandos : lista_comandos comando
                      | empty'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = []

# Comandos
def p_comando(p):
    '''comando : declaracao_var
               | comando_atrib
               | comando_if
               | comando_while
               | comando_for
               | comando_return
               | comando_print
               | comando_chamada
               | bloco
               | comando_erro'''
    p[0] = p[1]

def p_comando_erro(p):
    '''comando_erro : error SEMICOLON
                    | error RBRACE'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("ErroSintatico", linha=linha, coluna=col)

# Atribuição: ID = expr ;
def p_comando_atrib(p):
    '''comando_atrib : ID ATRIB expr SEMICOLON'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("Atribuicao", valor=p[1], filhos=[p[3]], linha=linha, coluna=col)

# Condicional: if ( expr ) bloco [else bloco]
def p_comando_if(p):
    '''comando_if : IF LPAREN expr RPAREN bloco
                  | IF LPAREN expr RPAREN bloco ELSE bloco'''
    linha, col = get_coords(p, 1)
    if len(p) == 6:
        p[0] = NoAST("If", filhos=[p[3], p[5]], linha=linha, coluna=col)
    else:
        p[0] = NoAST("IfElse", filhos=[p[3], p[5], p[7]], linha=linha, coluna=col)

# Repetição: while ( expr ) bloco
def p_comando_while(p):
    '''comando_while : WHILE LPAREN expr RPAREN bloco'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("While", filhos=[p[3], p[5]], linha=linha, coluna=col)

# Repetição: for ( init ; cond ; inc ) bloco
def p_comando_for(p):
    '''comando_for : FOR LPAREN for_init SEMICOLON expr SEMICOLON for_inc RPAREN bloco'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("For", filhos=[p[3], p[5], p[7], p[9]], linha=linha, coluna=col)

def p_for_init(p):
    '''for_init : declaracao_var_sem_ponto_virgula
                | ID ATRIB expr
                | empty'''
    if len(p) == 2 and p[1] is None:
        p[0] = NoAST("Vazio")
    elif len(p) == 2:
        p[0] = p[1]
    else:
        linha, col = get_coords(p, 1)
        p[0] = NoAST("Atribuicao", valor=p[1], filhos=[p[3]], linha=linha, coluna=col)

def p_declaracao_var_sem_ponto_virgula(p):
    '''declaracao_var_sem_ponto_virgula : tipo ID
                                       | tipo ID ATRIB expr'''
    linha, col = get_coords(p, 2)
    filhos = [p[1]]
    if len(p) == 5:
        filhos.append(p[4])
    p[0] = NoAST("DeclVar", valor=p[2], filhos=filhos, linha=linha, coluna=col)

def p_for_inc(p):
    '''for_inc : ID ATRIB expr
               | empty'''
    if len(p) == 2:
        p[0] = NoAST("Vazio")
    else:
        linha, col = get_coords(p, 1)
        p[0] = NoAST("Atribuicao", valor=p[1], filhos=[p[3]], linha=linha, coluna=col)

# Retorno: return expr ; | return ;
def p_comando_return(p):
    '''comando_return : RETURN expr SEMICOLON
                      | RETURN SEMICOLON'''
    linha, col = get_coords(p, 1)
    filhos = [p[2]] if len(p) == 4 else []
    p[0] = NoAST("Return", filhos=filhos, linha=linha, coluna=col)

# Impressão: print ( expr ) ;
def p_comando_print(p):
    '''comando_print : PRINT LPAREN expr RPAREN SEMICOLON'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("Print", filhos=[p[3]], linha=linha, coluna=col)

# Chamada como comando: ID ( args ) ;
def p_comando_chamada(p):
    '''comando_chamada : chamada_funcao SEMICOLON'''
    p[0] = p[1]

# Expressões
def p_expr_binaria(p):
    '''expr : expr MAIS expr
            | expr MENOS expr
            | expr MULT expr
            | expr DIV expr
            | expr MOD expr
            | expr EQ expr
            | expr NEQ expr
            | expr LT expr
            | expr LE expr
            | expr GT expr
            | expr GE expr
            | expr AND expr
            | expr OR expr'''
    linha, col = get_coords(p, 2)
    p[0] = NoAST("OpBinario", valor=p[2], filhos=[p[1], p[3]], linha=linha, coluna=col)

def p_expr_unaria(p):
    '''expr : MENOS expr %prec UNARY_MINUS
            | NOT expr %prec UNARY_NOT'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("OpUnario", valor=p[1], filhos=[p[2]], linha=linha, coluna=col)

def p_expr_parenteses(p):
    '''expr : LPAREN expr RPAREN'''
    p[0] = p[2]

def p_expr_chamada(p):
    '''expr : chamada_funcao'''
    p[0] = p[1]

def p_chamada_funcao(p):
    '''chamada_funcao : ID LPAREN lista_args_opt RPAREN'''
    linha, col = get_coords(p, 1)
    no_args = NoAST("Argumentos", filhos=p[3], linha=linha, coluna=col)
    p[0] = NoAST("ChamadaFuncao", valor=p[1], filhos=[no_args], linha=linha, coluna=col)

def p_lista_args_opt(p):
    '''lista_args_opt : lista_args
                      | empty'''
    p[0] = p[1] if p[1] is not None else []

def p_lista_args(p):
    '''lista_args : lista_args COMMA expr
                  | expr'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_expr_id(p):
    '''expr : ID'''
    linha, col = get_coords(p, 1)
    p[0] = NoAST("Variavel", valor=p[1], linha=linha, coluna=col)

def p_expr_literais(p):
    '''expr : NUM_INT
            | NUM_REAL
            | STR_LITERAL
            | TRUE
            | FALSE'''
    linha, col = get_coords(p, 1)
    if isinstance(p[1], bool) or p[1] in ('true', 'false'):
        val = True if str(p[1]).lower() == 'true' else False
        p[0] = NoAST("LiteralBool", valor=val, linha=linha, coluna=col)
    elif isinstance(p[1], int):
        p[0] = NoAST("LiteralInt", valor=p[1], linha=linha, coluna=col)
    elif isinstance(p[1], float):
        p[0] = NoAST("LiteralFloat", valor=p[1], linha=linha, coluna=col)
    else:
        p[0] = NoAST("LiteralString", valor=p[1], linha=linha, coluna=col)

def p_empty(p):
    '''empty :'''
    p[0] = None

# Tratamento de erro sintático
def p_error(p):
    if p:
        line_start = current_input_text.rfind('\n', 0, p.lexpos)
        coluna = (p.lexpos - line_start) if line_start >= 0 else (p.lexpos + 1)
        msg = f"Erro de sintaxe próximo ao símbolo '{p.value}' (token {p.type})"
        parser_errors.append({
            'linha': p.lineno,
            'coluna': coluna,
            'mensagem': msg,
            'fase': 'SINTÁTICO'
        })
    else:
        # Fim inesperado da entrada
        total_linhas = current_input_text.count('\n') + 1
        parser_errors.append({
            'linha': total_linhas,
            'coluna': 1,
            'mensagem': "Erro de sintaxe: fim inesperado do arquivo (EOF)",
            'fase': 'SINTÁTICO'
        })

def criar_parser():
    global parser_errors
    parser_errors = []
    return yacc.yacc(debug=False, write_tables=False)
