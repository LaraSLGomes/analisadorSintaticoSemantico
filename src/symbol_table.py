class Simbolo:
    def __init__(self, nome, categoria, tipo, escopo, nivel, linha, coluna, params=None):
        self.nome = nome
        self.categoria = categoria  # 'variavel', 'funcao', 'parametro'
        self.tipo = tipo            # 'int', 'float', 'string', 'bool', 'void'
        self.escopo = escopo        # nome do escopo (ex: 'global', 'func:soma', 'bloco_1')
        self.nivel = nivel          # 0 para global, 1, 2...
        self.linha = linha
        self.coluna = coluna
        self.params = params if params is not None else []  # lista de tipos para funções: ['int', 'int']

    def __repr__(self):
        tipo_str = f"({', '.join(self.params)}) -> {self.tipo}" if self.categoria == 'funcao' else self.tipo
        return f"Simbolo({self.nome}, {self.categoria}, {tipo_str}, escopo={self.escopo}, lvl={self.nivel})"

class TabelaSimbolos:
    def __init__(self):
        # Lista de escopos (pilha de dicionários): cada elemento é {'nome': str, 'nivel': int, 'simbolos': {nome: Simbolo}}
        self.pilha_escopos = []
        self.historico_simbolos = [] # Guarda todos os símbolos criados para exibição final
        self.contador_blocos = 0

    def entrar_escopo(self, nome=None):
        nivel = len(self.pilha_escopos)
        if nome is None:
            self.contador_blocos += 1
            nome = f"bloco_{self.contador_blocos}"
        escopo = {
            'nome': nome,
            'nivel': nivel,
            'simbolos': {}
        }
        self.pilha_escopos.append(escopo)
        return escopo

    def sair_escopo(self):
        if self.pilha_escopos:
            return self.pilha_escopos.pop()
        return None

    def escopo_atual(self):
        return self.pilha_escopos[-1] if self.pilha_escopos else None

    def inserir(self, nome, categoria, tipo, linha, coluna, params=None):
        escopo = self.escopo_atual()
        if not escopo:
            return False, "Nenhum escopo ativo"
        
        # Checa se já existe declaração no mesmo escopo
        if nome in escopo['simbolos']:
            simb_existente = escopo['simbolos'][nome]
            return False, f"Identificador '{nome}' já declarado neste escopo (linha {simb_existente.linha}, coluna {simb_existente.coluna})"
        
        novo_simbolo = Simbolo(nome, categoria, tipo, escopo['nome'], escopo['nivel'], linha, coluna, params)
        escopo['simbolos'][nome] = novo_simbolo
        self.historico_simbolos.append(novo_simbolo)
        return True, novo_simbolo

    def buscar(self, nome):
        # Busca do topo da pilha até o escopo global
        for escopo in reversed(self.pilha_escopos):
            if nome in escopo['simbolos']:
                return escopo['simbolos'][nome]
        return None

    def buscar_no_escopo_atual(self, nome):
        escopo = self.escopo_atual()
        if escopo and nome in escopo['simbolos']:
            return escopo['simbolos'][nome]
        return None
