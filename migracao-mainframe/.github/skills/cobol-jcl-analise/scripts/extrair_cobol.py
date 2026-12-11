#!/usr/bin/env python3
"""Camada 0 da análise do COBOL: extração mecânica, sem LLM.

Uso:
    python3 extrair_cobol.py <pasta-legado> <pasta-inventario> [--max-linhas-secao 120]

<pasta-legado> tem as subpastas cobol/, copybooks/, jcl/ e ddl/ (todas opcionais).
<pasta-inventario> é, em geral, entregaveis/fase-1-analise-legado/1.2-inventario.

Gera:
    extracao/<MODULO>/resumo-mecanico.md   o que o script achou no módulo, com linhas
    extracao/<MODULO>/crud.csv             matriz CRUD do módulo
    extracao/<MODULO>/secoes/*.txt         código de cada parágrafo, com a linha original
    extracao/<MODULO>/dados.txt            DATA DIVISION, com a linha original
    extracao/<MODULO>/meta.json            dados para o conferir_fichas.py
    layouts/<COPYBOOK>.md                  layout com bytes e posições
    jobs/<JOB>.md, cadeia-jobs.md          steps, programas, datasets e encadeamento
    jobs.json                              o mesmo em formato estruturado (para montar_candidatos.py)
    matriz-crud.csv                        CRUD consolidado de todos os módulos
    ddl-colunas.csv                        colunas do DDL e das DCLGEN
    fila-modulos.csv                       andamento das fichas (preserva o status já gravado)
    inventario-extracao.md                 visão geral e dependências não encontradas

Só biblioteca padrão. Parsing por linhas e expressões regulares: não é um compilador.
O que não for reconhecido aparece na seção "Não reconhecido" de cada saída.
Linhas são citadas como [Lnnn] = número da linha física no arquivo (a partir de 1).
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict

SEP = ';'
VERBOS = set("""MOVE IF ELSE END-IF PERFORM END-PERFORM COMPUTE ADD SUBTRACT MULTIPLY DIVIDE EVALUATE
WHEN END-EVALUATE CALL EXEC DISPLAY GO GOBACK SET INITIALIZE READ WRITE REWRITE DELETE START OPEN CLOSE
STRING UNSTRING INSPECT ACCEPT STOP EXIT CONTINUE NEXT SEARCH RETURN RELEASE SORT MERGE CANCEL
END-READ END-WRITE END-CALL END-COMPUTE END-STRING END-SEARCH NOT AT INVALID""".split())
NAO_PARAGRAFO = {'EXIT', 'GOBACK', 'END-IF', 'END-EVALUATE', 'END-PERFORM', 'END-EXEC', 'STOP',
                 'CONTINUE', 'DECLARATIVES', 'END-READ', 'END-CALL', 'ELSE'}
UTILITARIOS = set("""SORT ICEMAN DFSORT SYNCSORT ICETOOL IEBGENER IEBCOPY IEFBR14 IDCAMS IKJEFT01 IKJEFT1A IKJEFT1B
DSNUTILB DSNTIAUL DSNTEP2 DSNTEP4 ADRDSSU IEBCOMPR IEHLIST IEBPTPCH FTP DFSRRC00 BPXBATCH""".split())
SQL_PALAVRAS = set("""AND OR NOT NULL IS IN BETWEEN LIKE EXISTS CURRENT DATE TIMESTAMP TIME OF WHERE SELECT
FROM INTO SET VALUES UPDATE DELETE INSERT AS ON JOIN INNER LEFT RIGHT OUTER FULL CROSS GROUP BY ORDER
HAVING ASC DESC DISTINCT ALL ANY SOME UNION EXCEPT INTERSECT FETCH FIRST ROWS ROW ONLY WITH UR CS RS RR
FOR READ USE AND KEEP LOCKS CASE WHEN THEN ELSE END TRUE FALSE OPTIMIZE DEFAULT USER COUNT SUM MAX MIN
AVG COALESCE VALUE SUBSTR DECIMAL CHAR INTEGER DAYS YEAR MONTH DAY HOUR MINUTE SECOND MICROSECOND
NEXTVAL PREVVAL SEQUENCE ESCAPE""".split())
RUIDO = re.compile(r"\b(SQLCODE|SQLSTATE|SQLERRM|SQLCA|DISPLAY|OPEN|CLOSE|ABEND|CEE3ABD|DSNTIAR|"
                   r"RETURN-CODE|FILE-STATUS|FS-[A-Z0-9-]+|WS-FS[A-Z0-9-]*|EIBRESP|EIBCALEN|RESP|"
                   r"HANDLE|ABEND-[A-Z0-9-]+)\b")


# ---------------------------------------------------------------- utilidades

def ler_linhas(caminho):
    dados = open(caminho, 'rb').read()
    try:
        texto = dados.decode('utf-8')
    except UnicodeDecodeError:
        texto = dados.decode('latin-1')
    linhas = texto.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    if linhas and linhas[-1] == '':
        linhas.pop()
    return linhas, hashlib.sha1(dados).hexdigest()[:12]


def listar(pasta):
    if not os.path.isdir(pasta):
        return []
    saida = []
    for raiz, _, arquivos in os.walk(pasta):
        for a in sorted(arquivos):
            if a.startswith('.') or a.upper().startswith('README'):
                continue
            saida.append(os.path.join(raiz, a))
    return sorted(saida)


def nome_modulo(caminho):
    return os.path.splitext(os.path.basename(caminho))[0].upper()


def sem_literais(s):
    return re.sub(r"'(?:[^']|'')*'|\"[^\"]*\"", lambda m: "'" + 'L' * max(0, len(m.group(0)) - 2) + "'", s)


def celula(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')


def tabela_md(cab, linhas):
    if not linhas:
        return '_Nenhum._\n'
    out = ['| ' + ' | '.join(cab) + ' |', '|' + '---|' * len(cab)]
    for l in linhas:
        out.append('| ' + ' | '.join(celula(c) for c in l) + ' |')
    return '\n'.join(out) + '\n'


def dividir_topo(s, sep=','):
    """Divide por separador fora de parênteses e aspas."""
    partes, atual, prof, aspa = [], [], 0, None
    for ch in s:
        if aspa:
            atual.append(ch)
            if ch == aspa:
                aspa = None
            continue
        if ch in "'\"":
            aspa = ch
        elif ch == '(':
            prof += 1
        elif ch == ')':
            prof -= 1
        elif ch == sep and prof == 0:
            partes.append(''.join(atual).strip())
            atual = []
            continue
        atual.append(ch)
    if ''.join(atual).strip():
        partes.append(''.join(atual).strip())
    return partes


def escrever_csv(caminho, cab, linhas):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter=SEP)
        w.writerow(cab)
        w.writerows(linhas)


# ---------------------------------------------------------------- formato fixo

class Fonte:
    """Linhas de um fonte.

    formato: 'fixo' (COBOL: 1-6 sequência, 7 indicador, 8-72 código), 'livre' (COBOL sem área de
    sequência), 'natural' (número de linha "0010 " opcional no início; comentário com * ou /*) ou
    'generico' (texto como está). Sem formato, detecta entre 'fixo' e 'livre'.
    """

    def __init__(self, caminho, formato=None):
        self.caminho = caminho
        self.linhas, self.hash = ler_linhas(caminho)
        if formato in ('natural', 'generico'):
            self.formato, self.livre = formato, True
            return
        amostra = [l for l in self.linhas if l.strip()]
        estranhas = sum(1 for l in amostra if re.search(r'[A-Za-z]', l[:6]))
        self.livre = bool(amostra) and estranhas > 0.3 * len(amostra)
        self.formato = 'livre' if self.livre else 'fixo'

    def indicador(self, i):
        l = self.linhas[i - 1]
        if self.formato == 'generico':
            return ' '
        if self.formato == 'natural':
            s = re.sub(r'^\s*\d{4}\s', '', l).lstrip()
            return '*' if s.startswith('*') or s.startswith('/*') else ' '
        if self.livre:
            s = l.lstrip()
            return '*' if s.startswith('*') else ' '
        return l[6] if len(l) > 6 else ' '

    def codigo(self, i):
        l = self.linhas[i - 1].expandtabs(4)
        if self.formato == 'natural':
            return re.sub(r'^\s*\d{4}\s', '', l).rstrip()
        if self.livre:
            return l.rstrip()
        return l[7:72].rstrip() if len(l) > 7 else ''

    def visivel(self, i):
        """Texto mostrado ao modelo e usado na conferência: indicador + código."""
        l = self.linhas[i - 1].expandtabs(4)
        if self.livre:
            return l.rstrip()
        return l[6:72].rstrip() if len(l) > 6 else ''

    def comentario(self, i):
        return self.indicador(i) in '*/'

    def n(self):
        return len(self.linhas)


# ---------------------------------------------------------------- itens de dados

class Item:
    def __init__(self, nivel, nome, linha):
        self.nivel, self.nome, self.linha = nivel, nome, linha
        self.pic = self.uso = self.redefines = self.depending = self.valor = None
        self.occ_min = self.occ_max = None
        self.sinal_separado = False
        self.filhos, self.valores88 = [], []
        self.offset = self.tam = self.total = 0
        self.pai = None


def tamanho_pic(pic, uso, sinal_sep):
    p = pic.upper()
    p = re.sub(r'(.)\((\d+)\)', lambda m: m.group(1) * int(m.group(2)), p)
    digitos = p.count('9')
    if uso == 'COMP-3':
        return digitos // 2 + 1
    if uso == 'BINARIO':
        return 2 if digitos <= 4 else 4 if digitos <= 9 else 8
    if uso == 'COMP-1':
        return 4
    if uso == 'COMP-2':
        return 8
    if uso in ('INDEX', 'POINTER'):
        return 4
    disp = len(p.replace('S', '').replace('V', '').replace('P', ''))
    if 'N' in p:
        disp = p.count('N') * 2
    return disp + (1 if sinal_sep and 'S' in p else 0)


def escala(pic):
    p = re.sub(r'(.)\((\d+)\)', lambda m: m.group(1) * int(m.group(2)), pic.upper())
    return len(p.split('V', 1)[1].replace('S', '')) if 'V' in p else 0


def uso_de(texto):
    t = ' ' + texto.upper() + ' '
    if re.search(r'\b(COMP-3|COMPUTATIONAL-3|PACKED-DECIMAL)\b', t):
        return 'COMP-3'
    if re.search(r'\b(COMP-1|COMPUTATIONAL-1)\b', t):
        return 'COMP-1'
    if re.search(r'\b(COMP-2|COMPUTATIONAL-2)\b', t):
        return 'COMP-2'
    if re.search(r'\b(COMP-4|COMP-5|COMPUTATIONAL-4|COMPUTATIONAL-5|COMP|COMPUTATIONAL|BINARY)\b', t):
        return 'BINARIO'
    if re.search(r'\bINDEX\b', t):
        return 'INDEX'
    if re.search(r'\bPOINTER\b', t):
        return 'POINTER'
    return None


def sentencas(fonte, ini, fim):
    """Junta linhas de código até o ponto final. Retorna (linha_inicial, texto)."""
    out, atual, l0 = [], [], None
    i = ini
    while i <= fim:
        if fonte.comentario(i) or not fonte.codigo(i).strip():
            i += 1
            continue
        cod = fonte.codigo(i).strip()
        if re.match(r'(?i)EXEC\s+SQL', cod) and not atual:
            # bloco EXEC dentro da área de dados: devolve inteiro
            j, bloco = i, []
            while j <= fim:
                if not fonte.comentario(j):
                    bloco.append(fonte.codigo(j).strip())
                if re.search(r'(?i)END-EXEC', fonte.codigo(j)):
                    break
                j += 1
            out.append((i, ' '.join(bloco)))
            i = j + 1
            continue
        if l0 is None:
            l0 = i
        atual.append(cod)
        if sem_literais(cod).rstrip().endswith('.'):
            out.append((l0, ' '.join(atual)))
            atual, l0 = [], None
        i += 1
    if atual:
        out.append((l0, ' '.join(atual)))
    return out


def parse_dados(fonte, ini, fim):
    """Itens de dados entre as linhas ini e fim. Retorna (raízes, não reconhecidos, blocos EXEC)."""
    raizes, pilha, nao_rec, execs = [], [], [], []
    ultimo = None
    for l0, txt in sentencas(fonte, ini, fim):
        t = txt.strip()
        if re.match(r'(?i)EXEC\s+', t):
            execs.append((l0, t))
            continue
        if re.match(r'(?i)(COPY|\+\+INCLUDE)\b', t):
            continue
        if re.match(r'(?i)[A-Z-]+\s+(SECTION|DIVISION)\s*\.', t) or re.match(r'(?i)(FD|SD)\s', t):
            continue
        m = re.match(r'(\d{1,2})\s+(.*)$', t.rstrip('.').strip(), re.S)
        if not m:
            nao_rec.append((l0, t))
            continue
        nivel = int(m.group(1))
        resto = m.group(2).strip()
        nm = re.match(r'([A-Za-z0-9][A-Za-z0-9-]*)\b(.*)$', resto, re.S)
        if nm and nm.group(1).upper() not in ('PIC', 'PICTURE', 'VALUE', 'VALUES', 'OCCURS', 'REDEFINES',
                                               'USAGE', 'COMP', 'COMP-3'):
            nome, clausulas = nm.group(1).upper(), nm.group(2)
        else:
            nome, clausulas = 'FILLER', resto
        it = Item(nivel, nome, l0)
        c = clausulas
        cu = sem_literais(c).upper()
        if nivel == 88:
            vm = re.search(r'(?i)\bVALUES?\s+(?:IS\s+|ARE\s+)?(.*)$', c, re.S)
            it.valores88 = [vm.group(1).strip()] if vm else []
            if ultimo is not None:
                alvo = ultimo
                alvo.filhos.append(it)
                it.pai = alvo
            else:
                nao_rec.append((l0, t))
            continue
        if nivel == 66:
            nao_rec.append((l0, t + '  (RENAMES não tratado)'))
            continue
        pm = re.search(r'\bPIC(?:TURE)?\s+(?:IS\s+)?(\S+)', cu)
        if pm:
            ini_pic = pm.start(1)
            it.pic = c[ini_pic:ini_pic + len(pm.group(1))].upper()
        rm = re.search(r'\bREDEFINES\s+([A-Z0-9-]+)', cu)
        if rm:
            it.redefines = rm.group(1)
        om = re.search(r'\bOCCURS\s+(\d+)(?:\s+TO\s+(\d+))?', cu)
        if om:
            it.occ_min = int(om.group(1))
            it.occ_max = int(om.group(2) or om.group(1))
        dm = re.search(r'\bDEPENDING\s+(?:ON\s+)?([A-Z0-9-]+)', cu)
        if dm:
            it.depending = dm.group(1)
        it.uso = uso_de(cu.replace(it.pic or '#', ' '))
        it.sinal_separado = bool(re.search(r'\bSEPARATE\b', cu))
        vm = re.search(r'(?i)\bVALUE\s+(?:IS\s+)?(.*)$', c, re.S)
        if vm:
            it.valor = vm.group(1).strip()
        while pilha and pilha[-1].nivel >= nivel and not (nivel == 77):
            pilha.pop()
        if nivel in (1, 77) or not pilha:
            pilha = [] if nivel in (1, 77) else pilha
            raizes.append(it)
        else:
            it.pai = pilha[-1]
            pilha[-1].filhos.append(it)
        if nivel != 77:
            pilha.append(it)
        ultimo = it
    return raizes, nao_rec, execs


def calcular(item, inicio, uso_herdado=None):
    item.offset = inicio
    uso = item.uso or uso_herdado
    filhos = [f for f in item.filhos if f.nivel != 88]
    if filhos:
        pos = fim = inicio
        por_nome = {}
        for f in filhos:
            if f.redefines and f.redefines in por_nome:
                base = por_nome[f.redefines].offset
                calcular(f, base, uso)
                fim = max(fim, base + f.total)
            else:
                calcular(f, pos, uso)
                pos += f.total
                fim = max(fim, pos)
            por_nome[f.nome] = f
        item.tam = fim - inicio
    elif item.pic:
        item.tam = tamanho_pic(item.pic, uso, item.sinal_separado)
    else:
        item.tam = tamanho_pic('X', None, False) if uso is None else tamanho_pic('9', uso, False)
    item.uso_efetivo = uso or 'DISPLAY'
    item.total = item.tam * (item.occ_max or 1)


def calcular_raizes(raizes):
    por_nome = {}
    for r in raizes:
        if r.redefines and r.redefines in por_nome:
            calcular(r, por_nome[r.redefines].offset)
        else:
            calcular(r, 0)
        por_nome[r.nome] = r


def percorrer(item, prof=0):
    yield item, prof
    for f in item.filhos:
        yield from percorrer(f, prof + 1)


def mapa_88(raizes):
    m = {}
    for r in raizes:
        for it, _ in percorrer(r):
            if it.nivel == 88 and it.pai is not None:
                m[it.nome] = (it.pai.nome, ' '.join(it.valores88), it.linha)
    return m


def layout_md(nome, caminho_rel, raizes, nao_rec):
    linhas = []
    dominios, atencao = [], []
    for r in raizes:
        for it, prof in percorrer(r):
            if it.nivel == 88:
                dominios.append((it.pai.nome if it.pai else '?', ' '.join(it.valores88), it.nome, f'[L{it.linha}]'))
                continue
            obs = []
            if it.redefines:
                obs.append(f'REDEFINES {it.redefines}')
                atencao.append(f'- `{it.nome}` redefine `{it.redefines}` [L{it.linha}]: procure no código o campo '
                               f'que decide qual layout vale (tipo de registro, modalidade).')
            if it.occ_max:
                occ = f'OCCURS {it.occ_min}' + (f' TO {it.occ_max}' if it.occ_max != it.occ_min else '')
                if it.depending:
                    occ += f' DEPENDING ON {it.depending}'
                obs.append(occ + ' (posição da 1ª ocorrência)')
                atencao.append(f'- `{it.nome}` repete até {it.occ_max} vezes [L{it.linha}]'
                               + (f', contador `{it.depending}`' if it.depending else '') + '.')
            if it.valor:
                obs.append(f'VALUE {it.valor}')
            if it.pic and it.uso_efetivo in ('COMP-3', 'BINARIO') or (it.pic and escala(it.pic)):
                if it.pic and (it.uso_efetivo != 'DISPLAY' or escala(it.pic)):
                    atencao.append(f'- `{it.nome}` {it.pic} {it.uso_efetivo}'
                                   + (f', {escala(it.pic)} casas decimais implícitas' if escala(it.pic) else '')
                                   + f' [L{it.linha}]: converter na extração.')
            if it.nome == 'FILLER' and not it.filhos and it.tam >= 10:
                atencao.append(f'- FILLER de {it.tam} bytes [L{it.linha}]: área reservada ou campo desativado?')
            linhas.append((f'{"  " * prof}{it.nivel:02d}', it.nome, it.pic or ('(grupo)' if it.filhos else ''),
                           it.uso_efetivo if it.pic else '', it.total,
                           f'{it.offset + 1}-{it.offset + it.total}', '; '.join(obs), f'[L{it.linha}]'))
    total = max((r.offset + r.total for r in raizes), default=0)
    s = [f'# Layout: {nome}\n',
         f'> Gerado por `extrair_cobol.py` a partir de `{caminho_rel}`. Não edite à mão. Fase 1: sem modelo-alvo.\n',
         f'Tamanho total: **{total} bytes**. Posições de 1 em diante. Dentro de OCCURS, a posição é a da 1ª ocorrência; '
         'o campo de grupo com OCCURS mostra o tamanho total de todas as ocorrências.\n',
         '## Campos\n',
         tabela_md(['Nível', 'Campo', 'PIC', 'Uso', 'Bytes', 'Posição', 'Observação', 'Linha'], linhas),
         '\n## Domínios de valores (níveis 88)\n',
         tabela_md(['Campo', 'Valor', 'Nome 88', 'Linha'], dominios),
         '\n## Pontos de atenção\n',
         ('\n'.join(atencao) + '\n') if atencao else '_Nenhum._\n',
         '\n## Não reconhecido\n',
         tabela_md(['Linha', 'Texto'], [(f'[L{l}]', t) for l, t in nao_rec])]
    return ''.join(s), total


# ---------------------------------------------------------------- SQL

def limpar_sql(s):
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r"(?i)^EXEC\s+SQL\s+", '', s)
    s = re.sub(r"(?i)\s*END-EXEC\s*\.?\s*$", '', s)
    return s


def identificadores(expr):
    e = re.sub(r"'(?:[^']|'')*'", ' ', expr.upper())
    e = re.sub(r':[A-Z0-9-]+(?:\.[A-Z0-9-]+)?(?:\s*(?:INDICATOR\s*)?:[A-Z0-9-]+)?', ' ', e)
    out = []
    for m in re.finditer(r'\b([A-Z#@$][A-Z0-9_#@$]*(?:\.[A-Z#@$][A-Z0-9_#@$]*)?)\b(\s*\()?', e):
        tok, func = m.group(1), m.group(2)
        if func or tok in SQL_PALAVRAS or tok.split('.')[-1] in SQL_PALAVRAS:
            continue
        out.append(tok)
    return out


def tabelas_from(trecho):
    tabs, alias = [], {}
    t = re.sub(r'(?i)\b(INNER|LEFT|RIGHT|FULL|CROSS)?\s*(OUTER\s+)?JOIN\b', ',', trecho)
    t = re.sub(r'(?i)\bON\b.*?(?=,|$)', '', t)
    for parte in dividir_topo(t):
        toks = parte.split()
        if not toks or toks[0].startswith('('):
            continue
        nome = toks[0].upper()
        tabs.append(nome)
        alias[nome] = nome
        alias[nome.split('.')[-1]] = nome
        if len(toks) >= 2:
            a = toks[2] if toks[1].upper() == 'AS' and len(toks) > 2 else toks[1]
            alias[a.upper()] = nome
    return tabs, alias


def resolver(col, tabs, alias):
    if '.' in col:
        pre, c = col.rsplit('.', 1)
        return alias.get(pre, pre), c
    return (tabs[0] if len(tabs) == 1 else '?'), col


def sql_ops(sql):
    """Lista de (operação, tabela, [colunas], observação) para uma instrução SQL."""
    s = limpar_sql(sql)
    su = s.upper()
    ops = []
    if re.match(r'INCLUDE\b', su):
        return [('INCLUDE', su.split()[1].rstrip('.'), [], '')]
    if re.match(r'(COMMIT|ROLLBACK)\b', su):
        return [(su.split()[0], '', [], '')]
    if re.match(r'DECLARE\s+\S+\s+TABLE\b', su):
        return [('DECLARE-TABLE', su.split()[1], [], '')]
    m = re.match(r'DECLARE\s+(\S+)\s+(?:\w+\s+)*?CURSOR\s+(WITH\s+HOLD\s+)?(?:WITH\s+RETURN\s+)?FOR\s+(.*)$', su)
    if m:
        r = sql_ops(m.group(3))
        hold = ' WITH HOLD' if m.group(2) else ''
        return [(o, t, c, (obs + f' cursor {m.group(1)}{hold}').strip()) for o, t, c, obs in r]
    m = re.match(r'(FETCH|OPEN|CLOSE)\b(?:\s+NEXT|\s+FROM)*\s+([A-Z0-9_-]+)', su)
    if m:
        return [('CURSOR-' + m.group(1), '', [], 'cursor ' + m.group(2))]
    m = re.match(r'INSERT\s+INTO\s+(\S+)\s*(\((.*?)\))?\s*(VALUES|SELECT|WITH|\()', su)
    if m:
        cols = [c.strip() for c in m.group(3).split(',')] if m.group(3) else ['*']
        ops.append(('C', m.group(1), cols, '' if m.group(3) else 'sem lista de colunas'))
        if m.group(4) == 'SELECT':
            ops += sql_ops(su[m.start(4):])
        return ops
    m = re.match(r'UPDATE\s+(\S+)(?:\s+(?:AS\s+)?(\w+))?\s+SET\s+(.*?)(?:\s+WHERE\s+(.*))?$', su)
    if m:
        tab = m.group(1)
        cols = []
        for atr in dividir_topo(m.group(3)):
            lado = atr.split('=', 1)[0].strip().strip('()')
            cols += [c.strip().split('.')[-1] for c in lado.split(',') if c.strip()]
        where = m.group(4) or ''
        obs = 'WHERE CURRENT OF' if 'CURRENT OF' in where else ''
        ops.append(('U', tab, cols, obs))
        if where and not obs:
            ops.append(('R', tab, [c.split('.')[-1] for c in identificadores(where)], 'filtro WHERE'))
        return ops
    m = re.match(r'DELETE\s+FROM\s+(\S+)(?:\s+(?:AS\s+)?(\w+))?(?:\s+WHERE\s+(.*))?$', su)
    if m:
        ops.append(('D', m.group(1), ['*'], ''))
        if m.group(3) and 'CURRENT OF' not in m.group(3):
            ops.append(('R', m.group(1), [c.split('.')[-1] for c in identificadores(m.group(3))], 'filtro WHERE'))
        return ops
    m = re.match(r'(?:WITH\s+.*?\)\s*)?SELECT\s+(?:DISTINCT\s+)?(.*?)\s+(?:INTO\s+.*?\s+)?FROM\s+(.*?)'
                 r'(?:\s+(WHERE|GROUP\s+BY|ORDER\s+BY|HAVING|FETCH\s+FIRST|FOR\s+(?:UPDATE|READ|FETCH)|WITH\s+(?:UR|CS|RS|RR)|UNION|OPTIMIZE)\b(.*))?$', su)
    if m:
        tabs, alias = tabelas_from(m.group(2))
        por_tab = defaultdict(list)
        for expr in dividir_topo(m.group(1)):
            for idt in identificadores(expr) or ([expr] if expr.strip() == '*' else []):
                t, c = resolver(idt, tabs, alias)
                por_tab[t].append(c)
        resto = (m.group(3) or '') + ' ' + (m.group(4) or '')
        wm = re.search(r'\bWHERE\b(.*?)(?:\bGROUP\s+BY|\bORDER\s+BY|\bFETCH\s+FIRST|\bFOR\s+UPDATE|\bWITH\s+UR|$)',
                       'WHERE ' + (m.group(4) or '') if (m.group(3) or '').startswith('WHERE') else '')
        filtro = defaultdict(list)
        if wm:
            for idt in identificadores(wm.group(1)):
                t, c = resolver(idt, tabs, alias)
                filtro[t].append(c)
        obs_multi = f'tabelas: {", ".join(tabs)}' if len(tabs) > 1 else ''
        for t, cols in por_tab.items():
            ops.append(('R', t, list(OrderedDict.fromkeys(cols)), obs_multi))
        for t, cols in filtro.items():
            ops.append(('R', t, list(OrderedDict.fromkeys(cols)), ('filtro WHERE ' + obs_multi).strip()))
        if 'FOR UPDATE' in resto:
            ops = [(o, t, c, (obs + ' FOR UPDATE').strip()) for o, t, c, obs in ops]
        return ops
    if re.match(r'(SET|WHENEVER|LOCK|CALL|PREPARE|EXECUTE|DESCRIBE|CONNECT|SAVEPOINT|RELEASE)\b', su):
        return [('OUTRO', '', [], su[:80])]
    return [('NAO-RECONHECIDO', '', [], su[:120])]


# ---------------------------------------------------------------- DDL

def parse_ddl(caminho, rel):
    linhas, _ = ler_linhas(caminho)
    texto = '\n'.join(linhas)
    out = []
    for m in re.finditer(r'(?is)CREATE\s+TABLE\s+([A-Z0-9_#@$."]+)\s*\(', texto):
        nome = m.group(1).replace('"', '').upper()
        prof, i = 1, m.end()
        while i < len(texto) and prof:
            prof += {'(': 1, ')': -1}.get(texto[i], 0)
            i += 1
        corpo = texto[m.end():i - 1]
        base = texto[:m.end()].count('\n') + 1
        for parte in dividir_topo(corpo):
            toks = parte.split()
            if not toks or toks[0].upper() in ('PRIMARY', 'FOREIGN', 'CONSTRAINT', 'UNIQUE', 'CHECK', 'PERIOD'):
                continue
            col = toks[0].replace('"', '').upper()
            pos = corpo.find(parte)
            out.append((nome, col, ' '.join(toks[1:])[:60], base + corpo[:pos].count('\n'), rel))
    return out


def colunas_dclgen(sql, linha, rel):
    s = limpar_sql(sql)
    m = re.match(r'(?is)DECLARE\s+(\S+)\s+TABLE\s*\((.*)\)\s*$', s)
    if not m:
        return []
    return [(m.group(1).upper(), p.split()[0].upper(), ' '.join(p.split()[1:])[:60], linha, rel)
            for p in dividir_topo(m.group(2)) if p.split()]


# ---------------------------------------------------------------- JCL

def parse_jcl(caminho, rel):
    linhas, _ = ler_linhas(caminho)
    job = {'nome': nome_modulo(caminho), 'arquivo': rel, 'steps': [], 'nao_rec': [], 'linha': 1}
    stmts = []  # (linha, nome, op, operandos)
    i, n = 0, len(linhas)
    while i < n:
        l = linhas[i].rstrip()
        if l.startswith('//*') or not l.startswith('//'):
            if l and not l.startswith('//*') and not l.startswith('/*'):
                job['nao_rec'].append((i + 1, l))
            i += 1
            continue
        if l.strip() == '//':
            i += 1
            continue
        corpo = l[2:71]
        nome = ''
        if corpo and corpo[0] != ' ':
            nome = corpo.split()[0]
            corpo = corpo[len(nome):]
        toks = corpo.split(None, 1)
        if not toks:
            i += 1
            continue
        op = toks[0].upper()
        resto = toks[1] if len(toks) > 1 else ''
        oper = operandos(resto)
        l0 = i + 1
        while oper.endswith(',') and i + 1 < n and linhas[i + 1].startswith('//') and not linhas[i + 1].startswith('//*'):
            i += 1
            oper += operandos(linhas[i][2:71].strip())
        stmts.append([l0, nome, op, oper, []])
        if re.search(r"(^|,)(\*|DATA)(,|$)", oper) and op == 'DD':
            j = i + 1
            while j < n and not linhas[j].startswith('//') and not linhas[j].startswith('/*'):
                stmts[-1][4].append((j + 1, linhas[j].rstrip()))
                j += 1
            i = j - 1
        i += 1
    step = None
    for l0, nome, op, oper, instream in stmts:
        kv = chaves(oper)
        if op == 'JOB':
            job['nome'] = nome.upper() or job['nome']
            job['linha'] = l0
        elif op == 'EXEC':
            pgm = kv.get('PGM')
            proc = kv.get('PROC') or (None if pgm else dividir_topo(oper)[0] if oper else None)
            step = {'nome': nome.upper() or f'#{len(job["steps"]) + 1}', 'linha': l0, 'pgm': (pgm or '').upper(),
                    'proc': (proc or '').upper(), 'cond': kv.get('COND', ''), 'parm': kv.get('PARM', ''),
                    'dds': [], 'run_program': '', 'sysin': []}
            job['steps'].append(step)
            if proc:
                job['nao_rec'].append((l0, f'EXEC da procedure {proc}: não expandida (analise a PROC à parte)'))
        elif op == 'DD' and step is not None:
            dsn = kv.get('DSN') or kv.get('DSNAME') or ''
            disp = kv.get('DISP', '').strip('()').split(',')[0].upper() if kv.get('DISP') else ''
            gen = ''
            gm = re.match(r'(.*)\(([+-]?\d+)\)$', dsn)
            if gm:
                dsn, gen = gm.group(1), gm.group(2)
            dd = {'nome': nome.upper(), 'linha': l0, 'dsn': dsn.upper(), 'gen': gen, 'disp': disp or ('SHR' if dsn else ''),
                  'sysout': kv.get('SYSOUT', ''), 'instream': instream}
            step['dds'].append(dd)
            if instream:
                for ln, tx in instream:
                    rm = re.search(r'\bRUN\s+PROG(?:RAM)?\s*\(\s*([A-Z0-9#@$]+)', tx.upper())
                    if rm:
                        step['run_program'] = rm.group(1)
                    step['sysin'].append((ln, tx.strip()))
                    if dd['nome'] == 'CMSYNIN':
                        tok = tx.strip().upper().split()
                        if tok and tok[0] not in ('LOGON', 'FIN', 'END', '%%') and not tok[0].startswith(('/*', '%', '*')):
                            step.setdefault('natural', []).append(tok[0].rstrip(','))
        elif op in ('IF', 'ELSE', 'ENDIF'):
            job['steps'].append({'nome': f'({op} {oper})'.strip(), 'linha': l0, 'pgm': '', 'proc': '', 'cond': '',
                                 'parm': '', 'dds': [], 'run_program': '', 'sysin': [], 'controle': True})
        elif op in ('PROC', 'PEND', 'SET', 'JCLLIB', 'INCLUDE', 'OUTPUT'):
            job['nao_rec'].append((l0, f'{op} {oper}'))
    return job


def operandos(s):
    out, aspa = [], False
    for ch in s:
        if ch == "'":
            aspa = not aspa
        if ch == ' ' and not aspa:
            break
        out.append(ch)
    return ''.join(out)


def chaves(oper):
    kv = {}
    for p in dividir_topo(oper):
        if '=' in p:
            k, v = p.split('=', 1)
            kv[k.strip().upper()] = v.strip()
    return kv


def programa_do_step(st):
    if st.get('natural'):
        return st['natural'][0]
    if st['pgm'] in ('IKJEFT01', 'IKJEFT1A', 'IKJEFT1B') and st['run_program']:
        return st['run_program']
    return st['pgm'] or st['proc']


def job_md(job):
    linhas = []
    for k, st in enumerate(job['steps'], 1):
        if st.get('controle'):
            linhas.append((k, st['nome'], '', '', '', '', f'[L{st["linha"]}]'))
            continue
        ent = [f'{d["nome"]}: {d["dsn"]}{"(" + d["gen"] + ")" if d["gen"] else ""}' for d in st['dds']
               if d['dsn'] and d['disp'] in ('SHR', 'OLD', '')]
        sai = [f'{d["nome"]}: {d["dsn"]}{"(" + d["gen"] + ")" if d["gen"] else ""} ({d["disp"]})' for d in st['dds']
               if d['dsn'] and d['disp'] in ('NEW', 'MOD', 'OLD')]
        prog = programa_do_step(st)
        nota = []
        if st['pgm'] in ('SORT', 'ICEMAN', 'DFSORT', 'SYNCSORT'):
            nota.append('utilitário de ordenação; ver SYSIN (INCLUDE/OMIT filtram registros)')
        if st['run_program']:
            nota.append(f'Db2 batch via {st["pgm"]}')
        if st.get('natural'):
            nota.append(f'Natural batch via {st["pgm"]}: {", ".join(st["natural"])}')
        if st['parm']:
            nota.append(f'PARM={st["parm"]}')
        linhas.append((k, st['nome'], prog, st['cond'], '<br>'.join(ent), '<br>'.join(sai) + ('<br>' if sai and nota else '') + '; '.join(nota),
                       f'[L{st["linha"]}]'))
    sysin = []
    for st in job['steps']:
        for ln, tx in st.get('sysin', []):
            sysin.append((st['nome'], f'[L{ln}]', tx))
    return ''.join([
        f'# Job: {job["nome"]}\n',
        f'> Gerado por `extrair_cobol.py` a partir de `{job["arquivo"]}`. Não edite à mão. Fase 1: sem modelo-alvo.\n\n',
        '## Steps\n',
        tabela_md(['#', 'Step', 'Programa', 'COND', 'Lê', 'Grava / observação', 'Linha'], linhas),
        '\nDISP=OLD aparece nas duas colunas: pode ler e regravar.\n',
        '\n## Dados em linha (SYSIN, SYSTSIN)\n',
        tabela_md(['Step', 'Linha', 'Texto'], sysin),
        '\n## Não reconhecido\n',
        tabela_md(['Linha', 'Texto'], [(f'[L{l}]', t) for l, t in job['nao_rec']])])


# ---------------------------------------------------------------- programa COBOL

def achar_linha(fonte, padrao, ini=1, fim=None):
    fim = fim or fonte.n()
    for i in range(ini, fim + 1):
        if not fonte.comentario(i) and re.search(padrao, sem_literais(fonte.codigo(i)).upper()):
            return i
    return None


def continuar(fonte, i, fim):
    """Linha final de uma instrução que continua nas linhas seguintes."""
    j = i
    if sem_literais(fonte.codigo(i)).rstrip().endswith('.'):
        return i
    while j + 1 <= fim:
        k = j + 1
        if fonte.comentario(k):
            j = k
            continue
        cod = fonte.codigo(k).strip()
        if not cod:
            j = k
            continue
        primeiro = sem_literais(cod).upper().split()[0]
        if primeiro in VERBOS or primeiro.startswith('END-'):
            break
        j = k
        if sem_literais(cod).rstrip().endswith('.'):
            break
    return j


def analisar_programa(fonte, rel, copybooks, max_secao, executado_por):
    mod = nome_modulo(fonte.caminho)
    n = fonte.n()
    pid = None
    for i in range(1, n + 1):
        m = re.search(r'PROGRAM-ID\.?\s+([A-Z0-9#@$-]+)', fonte.codigo(i).upper())
        if m and not fonte.comentario(i):
            pid = m.group(1).rstrip('.')
            break
    proc_ini = achar_linha(fonte, r'\bPROCEDURE\s+DIVISION\b') or n + 1
    dados_ini = achar_linha(fonte, r'\bDATA\s+DIVISION\b') or 1
    cics = any(not fonte.comentario(i) and re.search(r'\bEXEC\s+CICS\b', fonte.codigo(i).upper()) for i in range(1, n + 1))

    # ---- dados do programa + copybooks incluídos
    raizes, nao_rec_dados, execs_dados = parse_dados(fonte, dados_ini, proc_ini - 1)
    copies = []
    for i in range(1, n + 1):
        if fonte.comentario(i):
            continue
        c = sem_literais(fonte.codigo(i)).upper()
        for m in re.finditer(r'(?:\bCOPY|\+\+INCLUDE)\s+([A-Z0-9#@$-]+)', c):
            copies.append((i, m.group(1).rstrip('.'), 'COPY'))
    mapa88 = mapa_88(raizes)
    campos_ws = {}
    for r in raizes:
        for it, _ in percorrer(r):
            if it.nivel != 88:
                campos_ws[it.nome] = it
    for _, nome, _ in copies:
        if nome in copybooks:
            mapa88.update(copybooks[nome]['mapa88'])

    # ---- parágrafos
    paragrafos = []
    for i in range(proc_ini + 1, n + 1):
        if fonte.comentario(i):
            continue
        cod = fonte.codigo(i)
        if not cod or cod[0] == ' ' and not fonte.livre:
            continue
        m = re.match(r'([A-Z0-9][A-Z0-9-]*)(\s+SECTION)?\s*\.\s*$', cod.strip().upper())
        if m and m.group(1) not in NAO_PARAGRAFO:
            paragrafos.append({'nome': m.group(1), 'secao': bool(m.group(2)), 'inicio': i})
    if proc_ini <= n:
        primeiro = paragrafos[0]['inicio'] if paragrafos else n + 1
        tem_codigo = any(not fonte.comentario(i) and fonte.codigo(i).strip() for i in range(proc_ini + 1, primeiro))
        if tem_codigo or not paragrafos:
            paragrafos.insert(0, {'nome': '(INICIO)', 'secao': False, 'inicio': proc_ini})
    for k, p in enumerate(paragrafos):
        p['fim'] = paragrafos[k + 1]['inicio'] - 1 if k + 1 < len(paragrafos) else n

    def paragrafo_de(i):
        if i < proc_ini:
            return '(DADOS)'
        for p in paragrafos:
            if p['inicio'] <= i <= p['fim']:
                return p['nome']
        return '(?)'

    # ---- varredura do código
    perform, calls, arquivos, condicoes, moves, calculos, marcos, cics_ops = [], [], [], [], [], [], [], []
    sql, crud, nao_rec = [], [], []
    selects = []
    i = 1
    while i <= n:
        if fonte.comentario(i):
            i += 1
            continue
        cod = fonte.codigo(i)
        cu = sem_literais(cod).upper()
        par = paragrafo_de(i)
        em = re.search(r'\bEXEC\s+(SQL|CICS|DLI)\b', cu)
        if em:
            j, bloco = i, []
            while j <= n:
                if not fonte.comentario(j):
                    trecho = fonte.codigo(j)
                    if j == i:
                        trecho = trecho[em.start():]
                    bloco.append(trecho)
                if re.search(r'\bEND-EXEC\b', sem_literais(fonte.codigo(j)).upper()):
                    break
                j += 1
            texto = ' '.join(b.strip() for b in bloco)
            tipo = em.group(1)
            if tipo == 'SQL':
                ops = sql_ops(texto)
                instr = {'C': 'INSERT', 'R': 'SELECT', 'U': 'UPDATE', 'D': 'DELETE'}.get(ops[0][0], '') if ops else ''
                for op, tab, cols, obs in ops:
                    if op == 'INCLUDE':
                        copies.append((i, tab, 'INCLUDE'))
                    elif op in ('COMMIT', 'ROLLBACK'):
                        marcos.append((i, par, op))
                    elif op == 'DECLARE-TABLE':
                        pass
                    elif op in ('C', 'R', 'U', 'D'):
                        sql.append((i, j, par, op, tab, cols, obs))
                        for c in cols:
                            crud.append([tab, c, op, mod, par, i, instr, '', obs])
                    elif op.startswith('CURSOR-'):
                        sql.append((i, j, par, op, '', [], obs))
                    else:
                        if op == 'NAO-RECONHECIDO':
                            nao_rec.append((i, 'SQL: ' + obs))
                        sql.append((i, j, par, op, '', [], obs))
            elif tipo == 'CICS':
                tu = texto.upper()
                cm = re.match(r"EXEC\s+CICS\s+([A-Z]+)", tu)
                verbo = cm.group(1) if cm else '?'
                arg = re.search(r"\b(PROGRAM|MAP|FILE|DATASET|TRANSID|QUEUE)\s*\(\s*'?([^')]+)'?\s*\)", tu)
                alvo = f'{arg.group(1)}={arg.group(2)}' if arg else ''
                cics_ops.append((i, par, verbo, alvo))
                if verbo == 'SYNCPOINT':
                    marcos.append((i, par, 'SYNCPOINT' + (' ROLLBACK' if 'ROLLBACK' in tu else '')))
                if verbo == 'RETURN':
                    marcos.append((i, par, 'RETURN (fim da tarefa CICS: commit implícito)'))
                if verbo in ('LINK', 'XCTL') and arg:
                    calls.append((i, par, arg.group(2).strip(), verbo))
                if verbo in ('READ', 'WRITE', 'REWRITE', 'DELETE') and arg and arg.group(1) in ('FILE', 'DATASET'):
                    op = {'READ': 'R', 'WRITE': 'C', 'REWRITE': 'U', 'DELETE': 'D'}[verbo]
                    crud.append(['VSAM:' + arg.group(2).strip(), '*', op, mod, par, i, 'CICS ' + verbo, '', 'arquivo VSAM'])
            i = j + 1
            continue
        if i <= proc_ini:
            m = re.search(r'\bSELECT\s+(OPTIONAL\s+)?([A-Z0-9-]+)\s+ASSIGN\s+(?:TO\s+)?([A-Z0-9-]+)', cu)
            if m:
                selects.append((i, m.group(2), m.group(3)))
            i += 1
            continue
        primeiro = cu.split()[0] if cu.split() else ''
        if re.match(r'[A-Z0-9][A-Z0-9-]*(\s+SECTION)?\s*\.$', cod.strip().upper()) and cod[:1] != ' ':
            i += 1
            continue
        for m in re.finditer(r'\bPERFORM\s+([A-Z0-9][A-Z0-9-]*)(?:\s+(?:THRU|THROUGH)\s+([A-Z0-9-]+))?', cu):
            alvo = m.group(1)
            depois = cu[m.end():].split()
            if alvo in ('UNTIL', 'VARYING', 'WITH', 'TEST', 'FOREVER') or (depois[:1] == ['TIMES'] and alvo.isdigit()):
                continue
            perform.append((i, par, alvo + (f' THRU {m.group(2)}' if m.group(2) else ''), 'PERFORM'))
        for m in re.finditer(r'\bGO\s+TO\s+([A-Z0-9][A-Z0-9-]*)', cu):
            perform.append((i, par, m.group(1), 'GO TO'))
        for m in re.finditer(r"\bCALL\s+('([^']+)'|\"([^\"]+)\"|([A-Z0-9-]+))", cod.upper()):
            if m.group(4):
                alvo = m.group(4)
                v = campos_ws.get(alvo)
                calls.append((i, par, alvo, 'CALL dinâmico' + (f' (VALUE {v.valor})' if v and v.valor else '')))
            else:
                calls.append((i, par, m.group(2) or m.group(3), 'CALL'))
        fm = re.match(r'(OPEN\s+(INPUT|OUTPUT|I-O|EXTEND)|READ|WRITE|REWRITE|CLOSE|DELETE|START)\b\s*([A-Z0-9-]+)?', cu.strip())
        if fm:
            arquivos.append((i, par, fm.group(1), fm.group(3) or ''))
        if primeiro in ('IF', 'EVALUATE', 'WHEN') or re.match(r'\s*ELSE\s+IF\b', cu) or re.search(r'\bUNTIL\b', cu):
            fim_c = continuar(fonte, i, paragrafos[-1]['fim'] if paragrafos else n)
            texto = ' '.join(fonte.codigo(k).strip() for k in range(i, fim_c + 1) if not fonte.comentario(k))
            if primeiro == 'IF' or re.match(r'\s*ELSE\s+IF\b', cu):
                texto = re.split(r'\s(?=(?:MOVE|PERFORM|COMPUTE|SET|CALL|DISPLAY|ADD|SUBTRACT|GO|EXEC|CONTINUE|NEXT)\b)', texto)[0]
            condicoes.append((i, fim_c, par, texto))
        for m in re.finditer(r"\bMOVE\s+(ALL\s+)?('(?:[^']|'')*'|\"[^\"]*\"|[+-]?\d+(?:[.,]\d+)?|ZEROS?|ZEROES|SPACES?|"
                             r"HIGH-VALUES?|LOW-VALUES?)\s+TO\s+([A-Z0-9(),:\s-]+?)(?=\s+(?:MOVE|PERFORM|ELSE|END-|IF|WHEN|"
                             r"COMPUTE|SET|CALL|EXEC)\b|\.?\s*$)", cod.upper()):
            for alvo in re.split(r'[\s,]+', m.group(3).strip().rstrip('.')):
                if alvo:
                    moves.append((i, par, m.group(2), alvo, ''))
        for m in re.finditer(r'\bSET\s+([A-Z0-9-]+)\s+TO\s+TRUE\b', cu):
            nome88 = m.group(1)
            campo, valor, _ = mapa88.get(nome88, ('?', '?', None))
            moves.append((i, par, valor, campo, nome88))
        if primeiro in ('COMPUTE', 'ADD', 'SUBTRACT', 'MULTIPLY', 'DIVIDE'):
            fim_c = continuar(fonte, i, paragrafos[-1]['fim'] if paragrafos else n)
            texto = ' '.join(fonte.codigo(k).strip() for k in range(i, fim_c + 1) if not fonte.comentario(k))
            calculos.append((i, fim_c, par, texto))
        i += 1

    # ---- níveis 88 usados e constantes usadas
    proc_texto = {i: sem_literais(fonte.codigo(i)).upper() for i in range(proc_ini + 1, n + 1) if not fonte.comentario(i)}

    def usos(nome):
        pad = re.compile(r'(?<![A-Z0-9-])' + re.escape(nome) + r'(?![A-Z0-9-])')
        return [i for i, t in proc_texto.items() if pad.search(t)]

    usados88 = []
    for nome88, (campo, valor, linha) in sorted(mapa88.items()):
        u = usos(nome88)
        if u:
            usados88.append((nome88, campo, valor, ', '.join(f'[L{x}]' for x in u[:8]) + (' …' if len(u) > 8 else '')))
    constantes = []
    for nome, it in campos_ws.items():
        if it.valor and nome != 'FILLER' and not re.match(r'(?i)^(SPACES?|ZEROS?|ZEROES|LOW-VALUES?|HIGH-VALUES?)$', it.valor):
            u = usos(nome)
            if u:
                constantes.append((f'[L{it.linha}]', nome, it.pic or '', it.valor,
                                   ', '.join(f'[L{x}]' for x in u[:8]) + (' …' if len(u) > 8 else '')))

    # ---- ruído técnico por parágrafo e seções
    os_secoes = []
    for k, p in enumerate(paragrafos, 1):
        cod_l = [i for i in range(p['inicio'], p['fim'] + 1) if not fonte.comentario(i) and fonte.codigo(i).strip()]
        ruido = [i for i in cod_l if RUIDO.search(sem_literais(fonte.codigo(i)).upper())]
        p['linhas_codigo'] = len(cod_l)
        p['ruido'] = len(ruido)
        uteis = [i for i in cod_l if i != p['inicio']]
        p['indicio'] = 'provável só técnico' if uteis and len([i for i in uteis if i in ruido]) >= 0.8 * len(uteis) else ''
        # cortes
        partes, ini = [], p['inicio']
        while ini <= p['fim']:
            fim = min(p['fim'], ini + max_secao - 1)
            if fim < p['fim']:
                for ext in range(fim, min(p['fim'], fim + 25) + 1):
                    if sem_literais(fonte.codigo(ext)).rstrip().endswith('.') or \
                            re.match(r'\s*END-(IF|EVALUATE|PERFORM|EXEC)', fonte.codigo(ext).upper()):
                        fim = ext
                        break
            partes.append((ini, fim))
            ini = fim + 1
        p['arquivos'] = []
        for q, (a, b) in enumerate(partes, 1):
            sufixo = f'-parte{q}' if len(partes) > 1 else ''
            arq = f'{k:03d}-{p["nome"].strip("()")}{sufixo}.txt'
            p['arquivos'].append({'arquivo': arq, 'inicio': a, 'fim': b})
            os_secoes.append((arq, p['nome'], a, b, q, len(partes)))

    return {
        'modulo': mod, 'program_id': pid, 'fonte': rel, 'hash': fonte.hash, 'linhas': n, 'livre': fonte.livre,
        'cics': cics, 'proc_ini': proc_ini, 'dados_ini': dados_ini, 'paragrafos': paragrafos, 'secoes': os_secoes,
        'perform': perform, 'calls': calls, 'copies': copies, 'selects': selects, 'arquivos': arquivos,
        'sql': sql, 'crud': crud, 'marcos': marcos, 'condicoes': condicoes, 'moves': moves, 'calculos': calculos,
        'constantes': constantes, 'usados88': usados88, 'cics_ops': cics_ops, 'executado_por': executado_por,
        'nao_rec': nao_rec + nao_rec_dados, 'execs_dados': execs_dados,
    }


def escrever_secoes(fonte, r, pasta):
    sec = os.path.join(pasta, 'secoes')
    os.makedirs(sec, exist_ok=True)
    for f in os.listdir(sec):
        os.remove(os.path.join(sec, f))
    larg = len(str(fonte.n()))
    for arq, nome, a, b, q, tot in r['secoes']:
        with open(os.path.join(sec, arq), 'w', encoding='utf-8') as f:
            f.write(f'# {r["modulo"]} · {nome} · linhas {a}-{b}' + (f' (parte {q} de {tot})' if tot > 1 else '') + '\n')
            f.write('# Cite as linhas como [Lnnn]. Linha com * na primeira posição é comentário.\n')
            for i in range(a, b + 1):
                f.write(f'L{i:<{larg}} | {fonte.visivel(i)}\n')
    with open(os.path.join(pasta, 'dados.txt'), 'w', encoding='utf-8') as f:
        f.write(f'# {r["modulo"]} · DATA DIVISION · linhas {r["dados_ini"]}-{r["proc_ini"] - 1}\n')
        for i in range(r['dados_ini'], min(r['proc_ini'], fonte.n() + 1)):
            f.write(f'L{i:<{larg}} | {fonte.visivel(i)}\n')


def resumo_md(r, copybooks, modulos):
    L = lambda a, b=None: f'[L{a}]' if b is None or b == a else f'[L{a}-{b}]'
    grav = [(L(a, b), par, {'C': 'INSERT', 'U': 'UPDATE'}[op], tab, ', '.join(cols))
            for a, b, par, op, tab, cols, obs in r['sql'] if op in ('C', 'U')]
    sqlt = [(L(a, b), par, op, tab, ', '.join(cols), obs) for a, b, par, op, tab, cols, obs in r['sql']]
    pars = [(k, p['nome'] + (' SECTION' if p['secao'] else ''), L(p['inicio'], p['fim']),
             ', '.join(x['arquivo'] for x in p['arquivos']), p['linhas_codigo'], p['ruido'], p['indicio'])
            for k, p in enumerate(r['paragrafos'], 1)]
    copies = [(L(i), nome, tipo, 'sim' if nome in copybooks else ('—' if nome in ('SQLCA', 'SQLDA') else 'NÃO ENCONTRADO'))
              for i, nome, tipo in r['copies']]
    calls = [(L(i), par, alvo, tipo, 'sim' if alvo.upper() in modulos else 'NÃO ENCONTRADO') for i, par, alvo, tipo in r['calls']]
    s = [f'# Resumo mecânico: {r["modulo"]}\n',
         '> Gerado por `extrair_cobol.py`. **Não edite à mão**: rode o script de novo. Fase 1: sem modelo-alvo.\n',
         '> Tudo aqui é extração mecânica. Interpretação (regra de negócio ou técnica, unidade de trabalho, domínio) '
         'é da camada 2.\n\n',
         f'- Fonte: `{r["fonte"]}` · {r["linhas"]} linhas · formato {"livre (sem área de sequência)" if r["livre"] else "fixo"}\n',
         f'- PROGRAM-ID: `{r["program_id"] or "não encontrado"}`\n',
         f'- Tipo: {"online (tem EXEC CICS)" if r["cics"] else "batch (sem EXEC CICS)"}\n',
         f'- Executado por: {", ".join(r["executado_por"]) if r["executado_por"] else "nenhum JCL encontrado em legado/jcl/"}\n',
         f'- PROCEDURE DIVISION começa em [L{r["proc_ini"]}]. DATA DIVISION em `dados.txt`.\n',
         '\n## Parágrafos e seções\n',
         'Cada parágrafo tem um arquivo em `secoes/`. "Ruído" conta linhas de tratamento técnico '
         '(SQLCODE, DISPLAY, OPEN/CLOSE, ABEND…). "Indício" é só um sinal; confirme lendo.\n\n',
         tabela_md(['#', 'Parágrafo', 'Linhas', 'Arquivo(s)', 'Linhas de código', 'Ruído', 'Indício'], pars),
         '\n## PERFORM e GO TO\n', tabela_md(['Linha', 'De', 'Para', 'Tipo'], [(L(i), p, a, t) for i, p, a, t in r['perform']]),
         '\n## CALL, LINK e XCTL\n', tabela_md(['Linha', 'Parágrafo', 'Programa', 'Tipo', 'Fonte encontrado?'], calls),
         '\n## COPY e INCLUDE\n', tabela_md(['Linha', 'Nome', 'Tipo', 'Copybook encontrado?'], copies),
         '\n## Arquivos\n',
         tabela_md(['Linha', 'Arquivo lógico', 'DD (ASSIGN)'], [(L(i), a, b) for i, a, b in r['selects']]),
         '\n', tabela_md(['Linha', 'Parágrafo', 'Operação', 'Arquivo/registro'], [(L(i), p, o, a) for i, p, o, a in r['arquivos']]),
         '\n## SQL embutido\n',
         tabela_md(['Linhas', 'Parágrafo', 'Operação', 'Tabela', 'Colunas', 'Observação'], sqlt),
         '\n### Colunas gravadas juntas na mesma instrução (evidência E1)\n',
         tabela_md(['Linhas', 'Parágrafo', 'Instrução', 'Tabela', 'Colunas gravadas juntas'], grav),
         '\n## Marcos de unidade de trabalho\n',
         'Em batch, COMMIT dentro de laço costuma ser checkpoint: a unidade de negócio é o registro de entrada. '
         'A interpretação é da camada 2.\n\n',
         tabela_md(['Linha', 'Parágrafo', 'Marco'], [(L(i), p, m) for i, p, m in r['marcos']]),
         '\n## Condições (IF, EVALUATE, WHEN, UNTIL)\n',
         tabela_md(['Linhas', 'Parágrafo', 'Texto'], [(L(a, b), p, t) for a, b, p, t in r['condicoes']]),
         '\n## Valores atribuídos por literal (MOVE literal, SET … TO TRUE)\n',
         'Atribuição de literal a campo de situação costuma marcar mudança de estado.\n\n',
         tabela_md(['Linha', 'Parágrafo', 'Valor', 'Campo', 'Nível 88'], [(L(i), p, v, c, n88) for i, p, v, c, n88 in r['moves']]),
         '\n## Cálculos (COMPUTE, ADD, SUBTRACT, MULTIPLY, DIVIDE)\n',
         tabela_md(['Linhas', 'Parágrafo', 'Texto'], [(L(a, b), p, t) for a, b, p, t in r['calculos']]),
         '\n## Constantes da DATA DIVISION usadas no código\n',
         'Constante de negócio no código é candidata a parâmetro.\n\n',
         tabela_md(['Linha', 'Campo', 'PIC', 'VALUE', 'Usada em'], r['constantes']),
         '\n## Níveis 88 usados no código\n',
         tabela_md(['Nome 88', 'Campo', 'Valor', 'Usado em'], r['usados88']),
         '\n## CICS\n',
         tabela_md(['Linha', 'Parágrafo', 'Comando', 'Alvo'], [(L(i), p, v, a) for i, p, v, a in r['cics_ops']]),
         '\n## Não reconhecido\n',
         tabela_md(['Linha', 'Texto'], [(L(i), t) for i, t in r['nao_rec']])]
    return ''.join(s)


# ---------------------------------------------------------------- principal

def ler_fila(caminho):
    if not os.path.exists(caminho):
        return {}
    with open(caminho, encoding='utf-8') as f:
        return {row['modulo']: row for row in csv.DictReader(f, delimiter=SEP)}


FILA_CAB = ['modulo', 'tecnologia', 'linhas', 'paragrafos', 'arquivos_secao', 'status', 'modelo', 'hash', 'observacao']
CRUD_CAB = ['tabela', 'coluna', 'operacao(C|R|U|D)', 'programa', 'paragrafo', 'linha', 'instrucao',
            'condicao_gatilho', 'observacao']


def linha_fila(fila, mod, tecnologia, linhas, paragrafos, n_arq, hash_):
    """Linha da fila preservando status, modelo e observação já gravados."""
    antigo = fila.get(mod)
    status, modelo, obs = 'pendente', '', ''
    if antigo:
        status, modelo, obs = antigo.get('status', 'pendente'), antigo.get('modelo', ''), antigo.get('observacao', '')
        if antigo.get('hash') and antigo.get('hash') != hash_:
            status, obs = 'pendente', 'fonte mudou desde a ficha anterior: refaça'
    return [mod, tecnologia, linhas, paragrafos, n_arq, status, modelo, hash_, obs]


def gravar_fila(inv, novas, tecnologias):
    """Grava a fila: as linhas novas substituem as das tecnologias informadas; as outras ficam."""
    fila = ler_fila(os.path.join(inv, 'fila-modulos.csv'))
    manter = [[row.get(c, '') if c != 'tecnologia' else (row.get('tecnologia') or 'cobol') for c in FILA_CAB]
              for m, row in fila.items() if (row.get('tecnologia') or 'cobol') not in tecnologias]
    novos_mods = {l[0] for l in novas}
    manter = [l for l in manter if l[0] not in novos_mods]
    escrever_csv(os.path.join(inv, 'fila-modulos.csv'), FILA_CAB, sorted(manter + novas))
    return manter + novas


def consolidar_crud(inv):
    """matriz-crud.csv = concatenação de extracao/*/crud.csv (todas as tecnologias)."""
    total = []
    base = os.path.join(inv, 'extracao')
    for mod in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        p = os.path.join(base, mod, 'crud.csv')
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                total += list(csv.reader(f, delimiter=SEP))[1:]
    escrever_csv(os.path.join(inv, 'matriz-crud.csv'), CRUD_CAB, total)
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('legado')
    ap.add_argument('inventario')
    ap.add_argument('--max-linhas-secao', type=int, default=120,
                    help='parágrafos maiores que isso são divididos em partes (padrão 120)')
    a = ap.parse_args()
    leg, inv = a.legado, a.inventario
    os.makedirs(inv, exist_ok=True)
    rel = lambda p: os.path.relpath(p, leg)

    # DDL
    ddl = []
    for p in listar(os.path.join(leg, 'ddl')):
        ddl += parse_ddl(p, rel(p))

    # copybooks
    copybooks = {}
    os.makedirs(os.path.join(inv, 'layouts'), exist_ok=True)
    for p in listar(os.path.join(leg, 'copybooks')):
        f = Fonte(p)
        raizes, nao_rec, execs = parse_dados(f, 1, f.n())
        for l0, t in execs:
            ddl += colunas_dclgen(t, l0, rel(p))
        calcular_raizes(raizes)
        nome = nome_modulo(p)
        md, total = layout_md(nome, rel(p), raizes, nao_rec)
        open(os.path.join(inv, 'layouts', nome + '.md'), 'w', encoding='utf-8').write(md)
        copybooks[nome] = {'mapa88': mapa_88(raizes), 'bytes': total, 'nao_rec': len(nao_rec)}

    # JCL
    jobs = []
    os.makedirs(os.path.join(inv, 'jobs'), exist_ok=True)
    for p in listar(os.path.join(leg, 'jcl')):
        job = parse_jcl(p, rel(p))
        jobs.append(job)
        open(os.path.join(inv, 'jobs', job['nome'] + '.md'), 'w', encoding='utf-8').write(job_md(job))
    executado_por = defaultdict(list)
    produz, consome = defaultdict(list), defaultdict(list)
    for job in jobs:
        for st in job['steps']:
            if st.get('controle'):
                continue
            prog = programa_do_step(st)
            for pr in (st.get('natural') or ([prog] if prog else [])):
                executado_por[pr].append(f'{job["nome"]}.{st["nome"]}')
            for d in st['dds']:
                if not d['dsn'] or d['dsn'].startswith('&&'):
                    continue
                if d['disp'] in ('NEW', 'MOD', 'OLD'):
                    produz[d['dsn']].append(f'{job["nome"]}.{st["nome"]} ({prog})')
                if d['disp'] in ('SHR', 'OLD'):
                    consome[d['dsn']].append(f'{job["nome"]}.{st["nome"]} ({prog})')
    json.dump({'jobs': [{'job': j['nome'], 'arquivo': j['arquivo'], 'steps': [
        {'step': st['nome'], 'linha': st['linha'], 'pgm': st['pgm'], 'programas': st.get('natural') or
         ([programa_do_step(st)] if programa_do_step(st) else []), 'cond': st['cond'],
         'utilitario': st['pgm'] in UTILITARIOS and not st.get('natural') and not st['run_program'],
         'dds': [{'dd': d['nome'], 'dsn': d['dsn'], 'gen': d['gen'], 'disp': d['disp'], 'linha': d['linha']}
                 for d in st['dds']]} for st in j['steps'] if not st.get('controle')]} for j in jobs],
        'datasets': {dsn: {'gravado_por': produz.get(dsn, []), 'lido_por': consome.get(dsn, [])}
                     for dsn in sorted(set(produz) | set(consome))}},
        open(os.path.join(inv, 'jobs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cadeia = []
    for dsn in sorted(set(produz) | set(consome)):
        cadeia.append((dsn, '<br>'.join(produz.get(dsn, [])) or '(fora dos JCLs recebidos)',
                       '<br>'.join(consome.get(dsn, [])) or '(fora dos JCLs recebidos)'))
    elos = sorted({(pj.split(' ')[0].split('.')[0], cj.split(' ')[0].split('.')[0], dsn)
                   for dsn in produz for pj in produz[dsn] for cj in consome.get(dsn, [])
                   if pj.split('.')[0] != cj.split('.')[0]})
    open(os.path.join(inv, 'cadeia-jobs.md'), 'w', encoding='utf-8').write(''.join([
        '# Cadeia de jobs\n\n> Gerado por `extrair_cobol.py`. Não edite à mão. Gerações GDG (+1)/(0) foram '
        'normalizadas para o nome base. Datasets temporários (&&) foram omitidos.\n\n',
        '## Encadeamento entre jobs\n',
        tabela_md(['Job que grava', 'Job que lê', 'Dataset'], elos),
        '\n## Datasets\n',
        tabela_md(['Dataset', 'Gravado por', 'Lido por'], cadeia)]))

    # COBOL
    fontes = [Fonte(p) for p in listar(os.path.join(leg, 'cobol'))]
    modulos = {nome_modulo(f.caminho) for f in fontes}
    # objetos de outras tecnologias também contam como "fonte encontrado"
    modulos |= {nome_modulo(p) for sub in ('natural', 'outros') for p in listar(os.path.join(leg, sub))}
    fila = ler_fila(os.path.join(inv, 'fila-modulos.csv'))
    crud_total, linhas_fila, inv_mod = [], [], []
    chamado_por = defaultdict(list)
    resultados = []
    for f in fontes:
        mod = nome_modulo(f.caminho)
        r = analisar_programa(f, rel(f.caminho), copybooks, a.max_linhas_secao, executado_por.get(mod, []))
        resultados.append((f, r))
        for _, _, alvo, _ in r['calls']:
            chamado_por[alvo.upper()].append(mod)
    for f, r in resultados:
        mod = r['modulo']
        pasta = os.path.join(inv, 'extracao', mod)
        os.makedirs(pasta, exist_ok=True)
        escrever_secoes(f, r, pasta)
        open(os.path.join(pasta, 'resumo-mecanico.md'), 'w', encoding='utf-8').write(resumo_md(r, copybooks, modulos))
        escrever_csv(os.path.join(pasta, 'crud.csv'), CRUD_CAB, r['crud'])
        crud_total += r['crud']
        meta = {'modulo': mod, 'tecnologia': 'cobol', 'formato': f.formato, 'fonte': r['fonte'], 'hash': r['hash'],
                'linhas': r['linhas'], 'livre': r['livre'], 'tipo': 'online' if r['cics'] else 'batch',
                'paragrafos': [{'nome': p['nome'], 'inicio': p['inicio'], 'fim': p['fim'], 'arquivos': p['arquivos']}
                               for p in r['paragrafos']],
                'executado_por': r['executado_por'],
                'chamadas': [{'linha': i, 'paragrafo': par, 'alvo': alvo.upper(), 'tipo': tipo}
                             for i, par, alvo, tipo in r['calls']]
                + [{'linha': i, 'paragrafo': par, 'alvo': alvo.split(' ')[0], 'tipo': tipo}
                   for i, par, alvo, tipo in r['perform']],
                'dados': [{'linha': a, 'paragrafo': par, 'op': op, 'tabela': tab, 'colunas': cols, 'obs': obs}
                          for a, b, par, op, tab, cols, obs in r['sql'] if op in ('C', 'R', 'U', 'D')]
                + [{'linha': c[5], 'paragrafo': c[4], 'op': c[2], 'tabela': c[0], 'colunas': ['*'], 'obs': c[8]}
                   for c in r['crud'] if c[0].startswith('VSAM:')],
                'arquivos': [{'linha': i, 'paragrafo': par, 'op': op, 'arquivo': arq} for i, par, op, arq in r['arquivos']],
                'selects': [{'linha': i, 'arquivo': a, 'dd': b} for i, a, b in r['selects']],
                'marcos': [{'linha': i, 'paragrafo': par, 'marco': m} for i, par, m in r['marcos']],
                'cics': [{'linha': i, 'paragrafo': par, 'comando': v, 'alvo': al} for i, par, v, al in r['cics_ops']],
                'mensagens': []}
        json.dump(meta, open(os.path.join(pasta, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        n_arq = sum(len(p['arquivos']) for p in r['paragrafos'])
        linhas_fila.append(linha_fila(fila, mod, 'cobol', r['linhas'], len(r['paragrafos']), n_arq, r['hash']))
        tabs = sorted({c[0] for c in r['crud'] if c[2] in ('C', 'U', 'D')})
        inv_mod.append((mod, r['linhas'], len(r['paragrafos']), 'online' if r['cics'] else 'batch',
                        ', '.join(tabs), ', '.join(r['executado_por']), ', '.join(sorted(set(chamado_por.get(mod, [])))),
                        ', '.join(sorted({c[2] for c in r['calls']}))))
    consolidar_crud(inv)
    escrever_csv(os.path.join(inv, 'ddl-colunas.csv'), ['tabela', 'coluna', 'tipo', 'linha', 'arquivo'], ddl)
    gravar_fila(inv, linhas_fila, {'cobol'})

    nao_achados_call = sorted({alvo for _, r in resultados for _, _, alvo, _ in r['calls'] if alvo.upper() not in modulos})
    nao_achados_copy = sorted({n for _, r in resultados for _, n, _ in r['copies']
                               if n not in copybooks and n not in ('SQLCA', 'SQLDA')})
    progs_jcl = sorted(p for p in executado_por if p not in modulos and p not in UTILITARIOS)
    ddl_tabs = {t for t, *_ in ddl} | {t.split('.')[-1] for t, *_ in ddl}
    tabs_sem_ddl = sorted({c[0] for c in crud_total if not c[0].startswith('VSAM:') and c[0] != '?'
                           and c[0] not in ddl_tabs and c[0].split('.')[-1] not in ddl_tabs})
    open(os.path.join(inv, 'inventario-extracao.md'), 'w', encoding='utf-8').write(''.join([
        '# Inventário da extração mecânica\n\n> Gerado por `extrair_cobol.py`. Não edite à mão. Fase 1: sem modelo-alvo.\n\n',
        f'- Programas COBOL: {len(fontes)} · copybooks: {len(copybooks)} · JCL: {len(jobs)} · colunas de DDL: {len(ddl)}\n',
        f'- Linhas de CRUD: {len(crud_total)}\n\n',
        '## Programas\n',
        tabela_md(['Módulo', 'Linhas', 'Parágrafos', 'Tipo', 'Grava em (C/U/D)', 'Executado por', 'Chamado por', 'Chama'], inv_mod),
        '\n## Copybooks\n',
        tabela_md(['Copybook', 'Bytes', 'Itens não reconhecidos'],
                  [(k, v['bytes'], v['nao_rec']) for k, v in sorted(copybooks.items())]),
        '\n## Dependências não encontradas (pedir os fontes ou registrar como "não analisada")\n',
        f'- Programas chamados (CALL/LINK/XCTL) sem fonte: {", ".join(nao_achados_call) or "nenhum"}\n',
        f'- Programas executados pelos JCLs sem fonte: {", ".join(progs_jcl) or "nenhum"}\n',
        f'- Copybooks sem fonte: {", ".join(nao_achados_copy) or "nenhum"}\n',
        f'- Tabelas usadas no SQL sem DDL: {", ".join(tabs_sem_ddl) or "nenhuma"}\n']))
    pend = sum(1 for l in linhas_fila if l[5] in ('pendente', 'refazer'))
    print(f'{len(fontes)} programas, {len(copybooks)} copybooks, {len(jobs)} JCL, {len(crud_total)} linhas de CRUD. '
          f'Fila: {pend} módulo(s) pendente(s) ou a refazer. Saída em {inv}')


if __name__ == '__main__':
    main()
