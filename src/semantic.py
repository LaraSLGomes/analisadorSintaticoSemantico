from src.symbol_table import TabelaSimbolos
from src.ast_nodes import NoAST

class AnalisadorSemantico:
    def __init__(self):
        self.tabela = TabelaSimbolos()
        self.erros = []
        self.funcao_atual = None
        self._inicializar_simbolos_padrao()

    def _inicializar_simbolos_padrao(self):
        # Abre escopo global
        self.tabela.entrar_escopo('global')
        
        # Funções pré-definidas (built-ins da linguagem)
        # soma(int, int) -> int
        self.tabela.inserir('soma', 'funcao', 'int', 0, 0, params=['int', 'int'])
        # mult(int, int) -> int
        self.tabela.inserir('mult', 'funcao', 'int', 0, 0, params=['int', 'int'])
        # par(int) -> bool
        self.tabela.inserir('par', 'funcao', 'bool', 0, 0, params=['int'])

    def registrar_erro(self, msg, linha, coluna):
        self.erros.append({
            'linha': linha if linha is not None else 1,
            'coluna': coluna if coluna is not None else 1,
            'mensagem': msg,
            'fase': 'SEMÂNTICO'
        })

    def analisar(self, no_ast):
        if not no_ast:
            return
        self.visitar(no_ast)

    def visitar(self, no):
        if no is None:
            return None
        metodo_nome = f"visitar_{no.tipo_no}"
        visitante = getattr(self, metodo_nome, self.visitar_padrao)
        return visitante(no)

    def visitar_padrao(self, no):
        for filho in no.filhos:
            if isinstance(filho, NoAST):
                self.visitar(filho)
        return None

    def visitar_Programa(self, no):
        for decl in no.filhos:
            self.visitar(decl)

    def visitar_DeclVar(self, no):
        tipo_var = no.filhos[0].valor  # int, float, string, bool, void
        nome_var = no.valor
        
        if tipo_var == 'void':
            self.registrar_erro(f"Variável '{nome_var}' não pode ser do tipo 'void'", no.linha, no.coluna)
            return

        sucesso, res = self.tabela.inserir(nome_var, 'variavel', tipo_var, no.linha, no.coluna)
        if not sucesso:
            self.registrar_erro(res, no.linha, no.coluna)

        # Se houver expressão de inicialização
        if len(no.filhos) > 1:
            tipo_expr = self.visitar(no.filhos[1])
            if tipo_expr and not self._tipos_compativeis(tipo_var, tipo_expr):
                self.registrar_erro(
                    f"Incompatibilidade de tipos na inicialização de '{nome_var}': esperado '{tipo_var}', mas obteve '{tipo_expr}'",
                    no.linha, no.coluna
                )

    def visitar_DeclFunc(self, no):
        tipo_retorno = no.filhos[0].valor
        nome_func = no.valor
        no_params = no.filhos[1]
        corpo = no.filhos[2]

        tipos_params = []
        for param in no_params.filhos:
            tipos_params.append(param.filhos[0].valor)

        sucesso, res = self.tabela.inserir(nome_func, 'funcao', tipo_retorno, no.linha, no.coluna, params=tipos_params)
        if not sucesso:
            self.registrar_erro(res, no.linha, no.coluna)

        # Entra no escopo da função
        self.tabela.entrar_escopo(f"func_{nome_func}")
        funcao_anterior = self.funcao_atual
        self.funcao_atual = {'nome': nome_func, 'tipo_retorno': tipo_retorno, 'tem_return': False}

        # Insere parâmetros como variáveis no escopo da função
        for param in no_params.filhos:
            t_p = param.filhos[0].valor
            n_p = param.valor
            suc_p, res_p = self.tabela.inserir(n_p, 'parametro', t_p, param.linha, param.coluna)
            if not suc_p:
                self.registrar_erro(res_p, param.linha, param.coluna)

        # Visita corpo da função
        for cmd in corpo.filhos:
            self.visitar(cmd)

        if tipo_retorno != 'void' and not self.funcao_atual['tem_return']:
            self.registrar_erro(f"Função '{nome_func}' do tipo '{tipo_retorno}' deve retornar um valor", no.linha, no.coluna)

        self.funcao_atual = funcao_anterior
        self.tabela.sair_escopo()

    def visitar_Bloco(self, no):
        self.tabela.entrar_escopo()
        for cmd in no.filhos:
            self.visitar(cmd)
        self.tabela.sair_escopo()

    def visitar_Atribuicao(self, no):
        nome_var = no.valor
        simb = self.tabela.buscar(nome_var)
        if not simb:
            self.registrar_erro(f"Variável '{nome_var}' não declarada neste escopo", no.linha, no.coluna)
            tipo_alvo = None
        else:
            if simb.categoria == 'funcao':
                self.registrar_erro(f"Não é permitido atribuir valor à função '{nome_var}'", no.linha, no.coluna)
                tipo_alvo = None
            else:
                tipo_alvo = simb.tipo

        tipo_expr = self.visitar(no.filhos[0])
        if tipo_alvo and tipo_expr:
            if not self._tipos_compativeis(tipo_alvo, tipo_expr):
                self.registrar_erro(
                    f"Incompatibilidade de tipos na atribuição para '{nome_var}': esperado '{tipo_alvo}', mas obteve '{tipo_expr}'",
                    no.linha, no.coluna
                )
        no.tipo_dado = tipo_alvo

    def visitar_If(self, no):
        tipo_cond = self.visitar(no.filhos[0])
        if tipo_cond and tipo_cond != 'bool':
            self.registrar_erro(f"Condição do 'if' deve ser do tipo 'bool', mas obteve '{tipo_cond}'", no.linha, no.coluna)
        self.visitar(no.filhos[1])

    def visitar_IfElse(self, no):
        tipo_cond = self.visitar(no.filhos[0])
        if tipo_cond and tipo_cond != 'bool':
            self.registrar_erro(f"Condição do 'if' deve ser do tipo 'bool', mas obteve '{tipo_cond}'", no.linha, no.coluna)
        self.visitar(no.filhos[1])
        self.visitar(no.filhos[2])

    def visitar_While(self, no):
        tipo_cond = self.visitar(no.filhos[0])
        if tipo_cond and tipo_cond != 'bool':
            self.registrar_erro(f"Condição do 'while' deve ser do tipo 'bool', mas obteve '{tipo_cond}'", no.linha, no.coluna)
        self.visitar(no.filhos[1])

    def visitar_For(self, no):
        self.tabela.entrar_escopo()
        self.visitar(no.filhos[0]) # init
        tipo_cond = self.visitar(no.filhos[1]) # cond
        if tipo_cond and tipo_cond != 'bool':
            self.registrar_erro(f"Condição do laço 'for' deve ser do tipo 'bool', mas obteve '{tipo_cond}'", no.linha, no.coluna)
        self.visitar(no.filhos[2]) # inc
        self.visitar(no.filhos[3]) # bloco
        self.tabela.sair_escopo()

    def visitar_Return(self, no):
        if not self.funcao_atual:
            self.registrar_erro("Comando 'return' fora do corpo de uma função", no.linha, no.coluna)
            return

        self.funcao_atual['tem_return'] = True
        tipo_esperado = self.funcao_atual['tipo_retorno']

        if not no.filhos:
            # return;
            if tipo_esperado != 'void':
                self.registrar_erro(f"Comando 'return' sem valor em função de tipo '{tipo_esperado}'", no.linha, no.coluna)
        else:
            tipo_expr = self.visitar(no.filhos[0])
            if tipo_esperado == 'void':
                self.registrar_erro("Função 'void' não deve retornar valor", no.linha, no.coluna)
            elif tipo_expr and not self._tipos_compativeis(tipo_esperado, tipo_expr):
                self.registrar_erro(
                    f"Tipo de retorno incompatível na função '{self.funcao_atual['nome']}': esperado '{tipo_esperado}', obteve '{tipo_expr}'",
                    no.linha, no.coluna
                )

    def visitar_Print(self, no):
        tipo_expr = self.visitar(no.filhos[0])
        if tipo_expr == 'void':
            self.registrar_erro("Não é possível imprimir expressão do tipo 'void'", no.linha, no.coluna)

    def visitar_OpBinario(self, no):
        t_esq = self.visitar(no.filhos[0])
        t_dir = self.visitar(no.filhos[1])
        op = no.valor

        if not t_esq or not t_dir:
            no.tipo_dado = None
            return None

        # Operações aritméticas: +, -, *, /, %
        if op in ('+', '-', '*', '/', '%'):
            if op == '+':
                # Concatenação de string
                if t_esq == 'string' or t_dir == 'string':
                    no.tipo_dado = 'string'
                    return 'string'
            
            if t_esq in ('int', 'float') and t_dir in ('int', 'float'):
                if op == '%':
                    if t_esq == 'int' and t_dir == 'int':
                        no.tipo_dado = 'int'
                        return 'int'
                    else:
                        self.registrar_erro(f"Operador módulo '%' requer operandos inteiros ('int'), obteve '{t_esq}' e '{t_dir}'", no.linha, no.coluna)
                        return None
                resultado = 'float' if (t_esq == 'float' or t_dir == 'float' or op == '/') else 'int'
                no.tipo_dado = resultado
                return resultado
            else:
                self.registrar_erro(f"Operador aritmético '{op}' não suporta operandos dos tipos '{t_esq}' e '{t_dir}'", no.linha, no.coluna)
                return None

        # Operadores relacionais: <, <=, >, >=
        if op in ('<', '<=', '>', '>='):
            if t_esq in ('int', 'float') and t_dir in ('int', 'float'):
                no.tipo_dado = 'bool'
                return 'bool'
            else:
                self.registrar_erro(f"Operador relacional '{op}' requer operandos numéricos ('int' ou 'float'), obteve '{t_esq}' e '{t_dir}'", no.linha, no.coluna)
                no.tipo_dado = 'bool'
                return 'bool'

        # Operadores de igualdade: ==, !=
        if op in ('==', '!='):
            if self._tipos_compativeis(t_esq, t_dir) or self._tipos_compativeis(t_dir, t_esq):
                no.tipo_dado = 'bool'
                return 'bool'
            else:
                self.registrar_erro(f"Comparação '{op}' entre tipos incompatíveis: '{t_esq}' e '{t_dir}'", no.linha, no.coluna)
                no.tipo_dado = 'bool'
                return 'bool'

        # Operadores lógicos: &&, ||
        if op in ('&&', '||'):
            if t_esq == 'bool' and t_dir == 'bool':
                no.tipo_dado = 'bool'
                return 'bool'
            else:
                self.registrar_erro(f"Operador lógico '{op}' requer operandos do tipo 'bool', obteve '{t_esq}' e '{t_dir}'", no.linha, no.coluna)
                no.tipo_dado = 'bool'
                return 'bool'

        return None

    def visitar_OpUnario(self, no):
        t_op = self.visitar(no.filhos[0])
        op = no.valor
        if not t_op:
            return None

        if op == '-':
            if t_op in ('int', 'float'):
                no.tipo_dado = t_op
                return t_op
            else:
                self.registrar_erro(f"Operador unário '-' requer operando numérico, obteve '{t_op}'", no.linha, no.coluna)
                return None
        elif op == '!':
            if t_op == 'bool':
                no.tipo_dado = 'bool'
                return 'bool'
            else:
                self.registrar_erro(f"Operador unário '!' requer operando booleano ('bool'), obteve '{t_op}'", no.linha, no.coluna)
                return 'bool'
        return None

    def visitar_ChamadaFuncao(self, no):
        nome_func = no.valor
        simb = self.tabela.buscar(nome_func)

        if not simb:
            self.registrar_erro(f"Função '{nome_func}' não declarada", no.linha, no.coluna)
            return None
        
        if simb.categoria != 'funcao':
            self.registrar_erro(f"Identificador '{nome_func}' não é uma função e não pode ser chamado", no.linha, no.coluna)
            return None

        no_args = no.filhos[0]
        tipos_args_passados = [self.visitar(arg) for arg in no_args.filhos]

        # Verifica quantidade de argumentos
        if len(tipos_args_passados) != len(simb.params):
            self.registrar_erro(
                f"Chamada de '{nome_func}' requer {len(simb.params)} argumento(s), mas foram fornecidos {len(tipos_args_passados)}",
                no.linha, no.coluna
            )
        else:
            # Verifica tipos dos argumentos
            for i, (esp, rec) in enumerate(zip(simb.params, tipos_args_passados)):
                if rec and not self._tipos_compativeis(esp, rec):
                    self.registrar_erro(
                        f"Argumento {i+1} de '{nome_func}': tipo incompatível. Esperado '{esp}', obteve '{rec}'",
                        no.linha, no.coluna
                    )

        no.tipo_dado = simb.tipo
        return simb.tipo

    def visitar_Variavel(self, no):
        nome = no.valor
        simb = self.tabela.buscar(nome)
        if not simb:
            self.registrar_erro(f"Variável '{nome}' não declarada neste escopo", no.linha, no.coluna)
            return None
        if simb.categoria == 'funcao':
            self.registrar_erro(f"Uso do nome de função '{nome}' como variável", no.linha, no.coluna)
            return None
        no.tipo_dado = simb.tipo
        return simb.tipo

    def visitar_LiteralInt(self, no):
        no.tipo_dado = 'int'
        return 'int'

    def visitar_LiteralFloat(self, no):
        no.tipo_dado = 'float'
        return 'float'

    def visitar_LiteralString(self, no):
        no.tipo_dado = 'string'
        return 'string'

    def visitar_LiteralBool(self, no):
        no.tipo_dado = 'bool'
        return 'bool'

    def _tipos_compativeis(self, esperado, recebido):
        if esperado == recebido:
            return True
        # Promoção implícita: int para float
        if esperado == 'float' and recebido == 'int':
            return True
        return False
