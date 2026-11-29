import ply.lex as lex

# Palavras reservadas herdadas e estendidas da AV2
reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'for': 'FOR',
    'return': 'RETURN',
    'print': 'PRINT',
    'int': 'TYPE_INT',
    'float': 'TYPE_FLOAT',
    'string': 'TYPE_STRING',
    'bool': 'TYPE_BOOL',
    'void': 'TYPE_VOID',
    'true': 'TRUE',
    'false': 'FALSE',
}

# Lista de tokens
tokens = [
    'ID',
    'NUM_INT',
    'NUM_REAL',
    'STR_LITERAL',
    
    # Atribuição
    'ATRIB',        # =
    
    # Operadores aritméticos
    'MAIS',         # +
    'MENOS',        # -
    'MULT',         # *
    'DIV',          # /
    'MOD',          # %
    
    # Operadores relacionais
    'EQ',           # ==
    'NEQ',          # !=
    'LE',           # <=
    'GE',           # >=
    'LT',           # <
    'GT',           # >
    
    # Operadores lógicos
    'AND',          # &&
    'OR',           # ||
    'NOT',          # !
    
    # Delimitadores e pontuação
    'LPAREN',       # (
    'RPAREN',       # )
    'LBRACE',       # {
    'RBRACE',       # }
    'SEMICOLON',    # ;
    'COMMA',        # ,
] + list(reserved.values())

# Regras simples de regex para operadores e delimitadores
t_EQ        = r'=='
t_NEQ       = r'!='
t_LE        = r'<='
t_GE        = r'>='
t_LT        = r'<'
t_GT        = r'>'
t_AND       = r'&&'
t_OR        = r'\|\|'
t_NOT       = r'!'

t_ATRIB     = r'='
t_MAIS      = r'\+'
t_MENOS     = r'-'
t_MULT      = r'\*'
t_DIV       = r'/'
t_MOD       = r'%'

t_LPAREN    = r'\('
t_RPAREN    = r'\)'
t_LBRACE    = r'\{'
t_RBRACE    = r'\}'
t_SEMICOLON = r';'
t_COMMA     = r','

# Literais numéricos e strings
def t_NUM_REAL(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_NUM_INT(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_STR_LITERAL(t):
    r'\"([^\\\n]|(\\.))*?\"'
    # Remove as aspas delimitadoras
    t.value = t.value[1:-1]
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

# Comentários de linha e de bloco
def t_COMMENT_SINGLE(t):
    r'//.*'
    pass

def t_COMMENT_MULTI(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')
    pass

# Rastreamento de linhas
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# Caracteres ignorados (espaço e tab)
t_ignore = ' \t\r'

# Tratamento de erros léxicos coletando na lista
lexer_errors = []

def find_column(input_text, token):
    line_start = input_text.rfind('\n', 0, token.lexpos)
    if line_start < 0:
        return token.lexpos + 1
    return token.lexpos - line_start

def t_error(t):
    col = find_column(t.lexer.lexdata, t)
    msg = f"Caractere ilegal '{t.value[0]}' (ASCII {ord(t.value[0])})"
    lexer_errors.append({
        'linha': t.lexer.lineno,
        'coluna': col,
        'mensagem': msg,
        'fase': 'LÉXICO'
    })
    t.lexer.skip(1)

def criar_lexer():
    global lexer_errors
    lexer_errors = []
    return lex.lex()
