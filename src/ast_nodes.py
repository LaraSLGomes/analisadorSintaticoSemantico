class NoAST:
    def __init__(self, tipo_no, valor=None, filhos=None, linha=None, coluna=None):
        self.tipo_no = tipo_no
        self.valor = valor
        self.filhos = filhos if filhos is not None else []
        self.linha = linha
        self.coluna = coluna
        self.tipo_dado = None  # Atribuído na análise semântica (ex: int, float, bool, string, void)

    def __repr__(self):
        info = f"{self.tipo_no}"
        if self.valor is not None:
            info += f" {self.valor}"
        if self.tipo_dado:
            info += f" : {self.tipo_dado}"
        if self.linha is not None and self.linha > 0 and self.tipo_no in ("DeclVar", "DeclFunc", "Atribuicao", "If", "IfElse", "While", "For", "Return", "Print", "ChamadaFuncao"):
            info += f"  [{self.linha}:{self.coluna}]"
        return info

    def exibir(self, prefixo="", eh_ultimo=True):
        linhas = []
        ramo = "└── " if eh_ultimo else "├── "
        linhas.append(prefixo + ramo + str(self))
        novo_prefixo = prefixo + ("    " if eh_ultimo else "│   ")
        for i, filho in enumerate(self.filhos):
            ultimo = (i == len(self.filhos) - 1)
            if isinstance(filho, NoAST):
                linhas.extend(filho.exibir(novo_prefixo, ultimo))
            else:
                linhas.append(novo_prefixo + ("└── " if ultimo else "├── ") + str(filho))
        return linhas
