#!/usr/bin/env python3
"""Camada 0 para Natural (Software AG): extração mecânica, sem LLM.

Uso:
    python3 extrair_natural.py <pasta-legado> <pasta-inventario> [--max-linhas-secao 120]
                               [--extensoes .NSP=programa,.NSN=subprograma,...]

Lê <pasta-legado>/natural/ (qualquer extensão). Rode DEPOIS do extrair_cobol.py, que trata
os JCLs (o jobs.json dele diz qual job executa cada programa Natural).

Tipos de objeto: programa, subprograma, sub-rotina, helproutine, copycode (viram módulos da fila),
mapa, LDA, PDA, GDA e DDM (apoio: rótulos, views e campos). O tipo vem da extensão (mapa
configurável) e, sem extensão conhecida, do conteúdo.

Gera, no mesmo formato do extrair_cobol.py:
    extracao/<OBJETO>/resumo-mecanico.md, crud.csv, secoes/*.txt, dados.txt, meta.json
    ddm-campos.csv             campos das DDMs encontradas
    inventario-natural.md      objetos, chamadas, views, dependências não encontradas
    matriz-crud.csv            consolidada (todas as tecnologias)
    fila-modulos.csv           linhas de tecnologia "natural" (as outras são preservadas)

Acesso a dados:
    FIND/READ/HISTOGRAM/GET = R, STORE = C, UPDATE = U, DELETE = D sobre a view (tabela "DDM:<ddm>").
    UPDATE/STORE: colunas = campos da view atribuídos desde o início do laço (ou todos, com aviso).
    A DDM pode apontar para Adabas ou para Db2: confira no cabeçalho da DDM.
    Natural SQL (SELECT/INSERT/UPDATE … SET/DELETE FROM) = Db2, pelo mesmo parser do COBOL.
    END TRANSACTION / BACKOUT TRANSACTION / COMMIT / ROLLBACK = marcos de unidade de trabalho.
Linhas citadas como [Lnnn] = linha física do arquivo (o número "0010" do Natural é só exibido).
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'cobol-jcl-analise', 'scripts'))
from extrair_cobol import (CRUD_CAB, Fonte, consolidar_crud, escrever_csv, gravar_fila, ler_fila,  # noqa: E402
                           linha_fila, listar, nome_modulo, sem_literais, sql_ops, tabela_md)

EXT_PADRAO = {'.NSP': 'programa', '.NSN': 'subprograma', '.NSS': 'sub-rotina', '.NSH': 'helproutine',
              '.NSC': 'copycode', '.NSM': 'mapa', '.NSL': 'LDA', '.NSA': 'PDA', '.NSG': 'GDA', '.NSD': 'DDM'}
CODIGO = {'programa', 'subprograma', 'sub-rotina', 'helproutine', 'copycode'}
MQ = re.compile(r'^(MQ[A-Z0-9]*|CSQ[A-Z0-9]*)$')
SQL_CONT = ('INTO', 'FROM', 'WHERE', 'AND', 'OR', 'SET', 'VALUES', 'ORDER', 'GROUP', 'HAVING', 'FETCH', 'WITH',
            'UNION', 'JOIN', 'INNER', 'LEFT', 'ON', ',', '(', ')')
FIM_LACO = re.compile(r'^(END-FIND|END-READ|END-HISTOGRAM|END-ALL|END-SORT|LOOP)\b')


def tipo_objeto(caminho, fonte, extensoes):
    ext = os.path.splitext(caminho)[1].upper()
    if ext in extensoes:
        return extensoes[ext]
    texto = '\n'.join(fonte.codigo(i).upper() for i in range(1, min(fonte.n(), 400) + 1))
    if re.search(r'\bDB:\s*\d+\s+FILE:', texto) or re.search(r'^\s*T\s+L\s+DB\s+NAME', texto, re.M):
        return 'DDM'
    if re.search(r'^\s*DEFINE\s+DATA\s+(LOCAL|PARAMETER|GLOBAL)\s*$', texto, re.M) and \
            not re.search(r'^\s*(FIND|READ|CALLNAT|FETCH|INPUT|WRITE|IF|PERFORM|END)\b', texto, re.M):
        return 'LDA'
    if re.search(r'\bPARAMETER\b', texto) and 'DEFINE DATA' in texto:
        return 'subprograma'
    if re.search(r'^\s*DEFINE\s+SUBROUTINE\b', texto, re.M) and 'DEFINE DATA' not in texto:
        return 'sub-rotina'
    if 'DEFINE DATA' in texto or re.search(r'^\s*(FIND|READ|CALLNAT|FETCH|INPUT|WRITE)\b', texto, re.M):
        return 'programa'
    if re.search(r"^\s*'[^']*'", texto, re.M):
        return 'mapa'
    return 'desconhecido'


def codigo_limpo(fonte, i):
    """Código da linha em maiúsculas, sem comentário no fim e sem rótulo 'F1.' no início."""
    c = fonte.codigo(i)
    sl = sem_literais(c)
    k = sl.find('/*')
    if k >= 0:
        c, sl = c[:k], sl[:k]
    sl = sl.strip().upper()
    c = c.strip()
    m = re.match(r'^([A-Z0-9#][A-Z0-9#-]*)\.\s+(?=[A-Z])', sl)
    if m:
        sl, c = sl[m.end():], c[m.end():]
    return c, sl


def parse_define_data(fonte, ini, fim):
    """Views, constantes e áreas de dados usadas, entre DEFINE DATA e END-DEFINE."""
    views, consts, usando = {}, [], []
    view = None
    for i in range(ini, fim + 1):
        if fonte.comentario(i):
            continue
        c, u = codigo_limpo(fonte, i)
        m = re.match(r'(LOCAL|PARAMETER|GLOBAL)\s+USING\s+([A-Z0-9#@$-]+)', u)
        if m:
            usando.append((i, m.group(1), m.group(2)))
            continue
        m = re.match(r'(\d+)\s+([A-Z0-9#@$-]+)\s+VIEW\s+(?:OF\s+)?([A-Z0-9#@$-]+)', u)
        if m:
            view = {'nome': m.group(2), 'ddm': m.group(3), 'nivel': int(m.group(1)), 'campos': [], 'linha': i}
            views[m.group(2)] = view
            continue
        m = re.match(r'(\d+)\s+([A-Z0-9#@$-]+)', u)
        if m and view and int(m.group(1)) > view['nivel']:
            view['campos'].append(m.group(2))
            continue
        if m:
            view = None
            cm = re.search(r'\b(INIT|CONST)\s*(?:\(\s*\*\s*\)\s*)?<(.*)>', c, re.I)
            if cm:
                consts.append((i, m.group(2), cm.group(1).upper(), cm.group(2).strip()))
    return views, consts, usando


def areas_de_dados(objs):
    """Views e constantes de cada LDA/PDA/GDA, para objetos que usam 'LOCAL USING X'."""
    areas = {}
    for o in objs:
        if o['tipo'] in ('LDA', 'PDA', 'GDA'):
            f = o['fonte']
            views, consts, _ = parse_define_data(f, 1, f.n())
            areas[o['nome']] = (views, consts)
    return areas


def parse_ddm(o, rel):
    f = o['fonte']
    campos = []
    for i in range(1, f.n() + 1):
        l = f.codigo(i)
        m = re.match(r'^\s*[A-Z*]?\s*(\d)\s+([A-Z0-9]{2})\s+([A-Z0-9#@$-]+)\s+([A-Z])\s+([\d.,]+)?(.*)$', l.upper())
        if m:
            campos.append((o['nome'], m.group(3), m.group(4) + ' ' + (m.group(5) or ''), m.group(2), i, rel))
    cab = ' '.join(f.codigo(i) for i in range(1, min(f.n(), 3) + 1)).upper()
    db = re.search(r'DB:\s*(\d+)\s+FILE:\s*(\d+)', cab)
    return campos, (f'Adabas DB {db.group(1)} FILE {db.group(2)}' if db else ('Db2' if 'DB2' in cab or 'TABLE' in cab else '?'))


def segmentos(fonte, ini, fim):
    """(PRINCIPAL) e cada DEFINE SUBROUTINE, como faixas contíguas de linhas."""
    segs, atual, k = [], {'nome': '(PRINCIPAL)', 'inicio': ini}, 1
    for i in range(ini, fim + 1):
        if fonte.comentario(i):
            continue
        _, u = codigo_limpo(fonte, i)
        m = re.match(r'DEFINE\s+SUBROUTINE\s+([A-Z0-9#@$-]+)', u)
        if m:
            if i > atual['inicio']:
                atual['fim'] = i - 1
                segs.append(atual)
            atual = {'nome': m.group(1), 'inicio': i}
        elif u.startswith('END-SUBROUTINE'):
            atual['fim'] = i
            segs.append(atual)
            k += 1
            atual = {'nome': f'(PRINCIPAL-{k})', 'inicio': i + 1}
    if atual['inicio'] <= fim:
        atual['fim'] = fim
        segs.append(atual)
    # descarta segmentos só com comentário ou vazios
    out = []
    for s in segs:
        if any(not fonte.comentario(i) and codigo_limpo(fonte, i)[1] not in ('', 'END', '*')
               for i in range(s['inicio'], s['fim'] + 1)):
            out.append(s)
        elif out:
            out[-1]['fim'] = s['fim']
    if out and out[0]['nome'] != '(PRINCIPAL)' and out[0]['inicio'] > ini:
        out[0]['inicio'] = ini
    return out


def analisar(o, areas, ddms, max_secao):
    f, nome = o['fonte'], o['nome']
    n = f.n()
    dd_ini = dd_fim = None
    for i in range(1, n + 1):
        if f.comentario(i):
            continue
        _, u = codigo_limpo(f, i)
        if dd_ini is None and u.startswith('DEFINE DATA'):
            dd_ini = i
        if dd_ini and u.startswith('END-DEFINE'):
            dd_fim = i
            break
    views, consts, usando = parse_define_data(f, dd_ini, dd_fim) if dd_ini and dd_fim else ({}, [], [])
    for _, _, area in usando:
        if area in areas:
            views.update(areas[area][0])
            consts += areas[area][1]
    corpo_ini = (dd_fim or 0) + 1
    segs = segmentos(f, corpo_ini, n)

    def seg_de(i):
        if dd_ini and dd_ini <= i <= (dd_fim or 0):
            return '(DADOS)'
        for s in segs:
            if s['inicio'] <= i <= s['fim']:
                return s['nome']
        return '(?)'

    subrotinas = {s['nome'] for s in segs if not s['nome'].startswith('(')}
    chamadas, dados, crud, arquivos, marcos, telas, teclas = [], [], [], [], [], [], []
    condicoes, atribs, calculos, mensagens, decisoes, nao_rec, sqls = [], [], [], [], [], [], []
    lacos = []          # pilha: (view, linha_inicio)
    dec_pilha = []      # pilha de DECIDE
    i = corpo_ini
    while i <= n:
        if f.comentario(i) or not f.codigo(i).strip():
            i += 1
            continue
        c, u = codigo_limpo(f, i)
        seg = seg_de(i)
        if not u:
            i += 1
            continue
        tok = u.split()
        # ---- Natural SQL
        if re.match(r'(SELECT|INSERT\s+INTO|UPDATE\s+[A-Z0-9_.#@$]+\s+SET|DELETE\s+FROM|COMMIT|ROLLBACK)\b', u) and \
                not re.match(r'UPDATE\s*(\(|$)', u):
            j, partes = i, [c]
            while j + 1 <= n and not f.comentario(j + 1):
                _, prox = codigo_limpo(f, j + 1)
                if prox and (prox.split()[0] in SQL_CONT or prox[0] in ',()'):
                    j += 1
                    partes.append(codigo_limpo(f, j)[0])
                else:
                    break
            sql = re.sub(r'#[A-Z0-9#@$-]+', ':V', ' '.join(partes).upper())
            sql = re.sub(r'\b[A-Z0-9-]+\.[A-Z0-9#@$-]*-[A-Z0-9#@$-]*\b', ':V', sql)
            for op, tab, cols, obs in sql_ops(sql):
                if op in ('COMMIT', 'ROLLBACK'):
                    marcos.append((i, seg, op))
                elif op in ('C', 'R', 'U', 'D'):
                    dados.append({'linha': i, 'paragrafo': seg, 'op': op, 'tabela': tab, 'colunas': cols,
                                  'obs': ('Natural SQL ' + obs).strip()})
                    instr = {'C': 'INSERT', 'R': 'SELECT', 'U': 'UPDATE', 'D': 'DELETE'}[op]
                    crud += [[tab, col, op, nome, seg, i, instr, '', ('Natural SQL ' + obs).strip()] for col in cols]
                elif op == 'NAO-RECONHECIDO':
                    nao_rec.append((i, 'SQL: ' + obs))
            sqls.append((i, j))
            i = j + 1
            continue
        # ---- chamadas
        m = re.match(r"CALLNAT\s+(?:'([^']+)'|([#A-Z0-9-]+))", c.upper())
        if m:
            chamadas.append({'linha': i, 'paragrafo': seg, 'alvo': m.group(1) or m.group(2),
                             'tipo': 'CALLNAT' + ('' if m.group(1) else ' dinâmico')})
        m = re.match(r"FETCH\s+(RETURN\s+)?(?:'([^']+)'|([#A-Z0-9-]+))", c.upper())
        if m:
            chamadas.append({'linha': i, 'paragrafo': seg, 'alvo': m.group(2) or m.group(3),
                             'tipo': ('FETCH RETURN' if m.group(1) else 'FETCH') + ('' if m.group(2) else ' dinâmico')})
        m = re.match(r'PERFORM\s+([A-Z0-9#@$-]+)', u)
        if m:
            chamadas.append({'linha': i, 'paragrafo': seg, 'alvo': m.group(1),
                             'tipo': 'PERFORM' if m.group(1) in subrotinas else 'PERFORM externo'})
        m = re.match(r'INCLUDE\s+([A-Z0-9#@$-]+)', u)
        if m:
            chamadas.append({'linha': i, 'paragrafo': seg, 'alvo': m.group(1), 'tipo': 'INCLUDE'})
        m = re.match(r"CALL\s+(?:'([^']+)'|([#A-Z0-9-]+))", c.upper())
        if m:
            alvo = m.group(1) or m.group(2)
            chamadas.append({'linha': i, 'paragrafo': seg, 'alvo': alvo,
                             'tipo': 'CALL MQ' if MQ.match(alvo) else 'CALL externo'})
        # ---- tela e teclas
        m = re.match(r"INPUT\b.*?\bUSING\s+MAP\s+'([^']+)'", c.upper())
        if m:
            telas.append({'linha': i, 'paragrafo': seg, 'mapa': m.group(1)})
        elif tok[0] == 'INPUT':
            telas.append({'linha': i, 'paragrafo': seg, 'mapa': '(INPUT sem mapa)'})
        m = re.match(r'SET\s+KEY\s+(.*)$', c.upper())
        if m:
            teclas.append((i, seg, m.group(1)))
        if u.startswith('ON ERROR'):
            marcos.append((i, seg, 'ON ERROR (tratamento de erro)'))
        # ---- Adabas / DDM
        m = re.match(r'(FIND|READ|HISTOGRAM|GET)\b(.*)$', u)
        if m and not re.match(r'READ\s+WORK\b', u):
            resto = re.sub(r'\(\s*[^)]*\)', ' ', m.group(2))
            toks = [t for t in resto.split() if t not in ('FIRST', 'NUMBER', 'UNIQUE', 'ALL', 'LOGICAL', 'PHYSICAL',
                                                       'IN', 'FILE', 'RECORD', 'RECORDS', 'MULTI-FETCH', 'OF', 'ON',
                                                       'OFF', 'DESCENDING', 'ASCENDING', 'VARIABLE')]
            vnome = toks[0] if toks else '?'
            v = views.get(vnome)
            ddm = v['ddm'] if v else vnome
            desc = re.search(r'\b(?:WITH|BY|FOR|DESCRIPTOR)\s+([A-Z0-9#@$-]+)', resto)
            obs_v = 'campos da view' + ('' if v else ' (view não encontrada no DEFINE DATA)')
            campos = v['campos'] if v else ['*']
            dados.append({'linha': i, 'paragrafo': seg, 'op': 'R', 'tabela': 'DDM:' + ddm, 'colunas': campos,
                          'obs': m.group(1) + (f' por {desc.group(1)}' if desc else '')})
            crud += [['DDM:' + ddm, col, 'R', nome, seg, i, m.group(1), '', obs_v] for col in campos]
            if desc:
                crud.append(['DDM:' + ddm, desc.group(1), 'R', nome, seg, i, m.group(1), '', 'filtro (descritor)'])
            if m.group(1) != 'GET':
                lacos.append((vnome, i))
        elif FIM_LACO.match(u) and lacos:
            lacos.pop()
        m = re.match(r'(STORE|UPDATE|DELETE)\b\s*(?:RECORD\s+)?(?:IN\s+)?(?:FILE\s+)?(\([^)]*\)|[A-Z0-9#@$-]+)?', u)
        if m and not re.match(r'(UPDATE\s+[A-Z0-9_.#@$]+\s+SET|DELETE\s+FROM)', u):
            op = {'STORE': 'C', 'UPDATE': 'U', 'DELETE': 'D'}[m.group(1)]
            alvo = m.group(2) if m.group(2) and not m.group(2).startswith('(') else None
            vnome = alvo or (lacos[-1][0] if lacos else '?')
            v = views.get(vnome)
            ddm = v['ddm'] if v else vnome
            desde = lacos[-1][1] if lacos and op != 'C' else max([s['inicio'] for s in segs if s['inicio'] <= i] or [corpo_ini])
            if op == 'D':
                cols, obs = ['*'], 'registro inteiro'
            else:
                atrib = [a[3] for a in atribs if desde <= a[0] <= i]
                cols = [x for x in (v['campos'] if v else []) if x in atrib or f'{vnome}.{x}' in atrib]
                obs = 'campos da view atribuídos antes do ' + m.group(1)
                if not cols:
                    cols = v['campos'] if v else ['*']
                    obs = 'todos os campos da view (nenhuma atribuição encontrada antes)'
            dados.append({'linha': i, 'paragrafo': seg, 'op': op, 'tabela': 'DDM:' + ddm, 'colunas': cols, 'obs': obs})
            crud += [['DDM:' + ddm, col, op, nome, seg, i, m.group(1), '', obs] for col in cols]
        if re.match(r'(END\s+(OF\s+)?TRANSACTION|ET)\b', u):
            marcos.append((i, seg, 'END TRANSACTION'))
        if re.match(r'BACKOUT(\s+TRANSACTION)?\b', u) or u == 'BT':
            marcos.append((i, seg, 'BACKOUT TRANSACTION'))
        # ---- work files e relatórios
        m = re.match(r'(READ|WRITE)\s+WORK\s+(?:FILE\s+)?(\d+)', u)
        if m:
            arquivos.append({'linha': i, 'paragrafo': seg, 'op': m.group(1), 'arquivo': f'WORK FILE {m.group(2)}',
                             'dd': f'CMWKF{int(m.group(2)):02d}'})
        m = re.match(r"DEFINE\s+WORK\s+FILE\s+(\d+)\s+'?([^'\s]+)", c.upper())
        if m:
            arquivos.append({'linha': i, 'paragrafo': seg, 'op': 'DEFINE', 'arquivo': f'WORK FILE {m.group(1)}',
                             'dd': m.group(2)})
        if tok[0] in ('WRITE', 'DISPLAY', 'PRINT') and 'WORK' not in tok[:3]:
            arquivos.append({'linha': i, 'paragrafo': seg, 'op': tok[0], 'arquivo': 'relatório/tela', 'dd': ''})
        # ---- decisões
        m = re.match(r'DECIDE\s+(ON|FOR)\b\s*(.*)$', u)
        if m:
            sujeito = re.sub(r'^(FIRST|EVERY)\s+(VALUE\s+)?(OF\s+)?', '', m.group(2)).strip()
            dec = {'linha': i, 'paragrafo': seg, 'tipo': m.group(1), 'sujeito': sujeito, 'ramos': []}
            decisoes.append(dec)
            dec_pilha.append(dec)
            condicoes.append((i, i, seg, c))
        elif dec_pilha and re.match(r'(VALUE|VALUES|NONE|ANY|ALL|WHEN)\b', u):
            valor = re.sub(r'^(VALUES?|WHEN)\s+', '', c.strip(), flags=re.I)
            dec_pilha[-1]['ramos'].append({'linha': i, 'valor': valor, 'destinos': []})
            condicoes.append((i, i, seg, c))
        elif u.startswith('END-DECIDE') and dec_pilha:
            dec_pilha.pop()['fim'] = i
        if dec_pilha and dec_pilha[-1]['ramos']:
            for ch in chamadas:
                if ch['linha'] == i and ch['tipo'].split()[0] in ('FETCH', 'CALLNAT', 'PERFORM'):
                    dec_pilha[-1]['ramos'][-1]['destinos'].append(ch['alvo'])
        if re.match(r'(IF|ACCEPT\s+IF|REJECT\s+IF|ELSE\s+IF)\b', u) or re.search(r'\b(UNTIL|WHILE)\b', u):
            condicoes.append((i, i, seg, c))
        # ---- mensagens, atribuições, cálculos
        if tok[0] == 'REINPUT':
            lit = re.search(r"'([^']*)'", c)
            mensagens.append({'linha': i, 'paragrafo': seg, 'tipo': 'REINPUT',
                              'texto': lit.group(1) if lit else re.sub(r'(?i)^REINPUT\s*(FULL\s+)?', '', c.strip())})
        m = re.match(r"([#A-Z0-9.@$-]+(?:\([^)]*\))?)\s*:=\s*(.+)$", c.strip(), re.I) or \
            re.match(r"ASSIGN\s+([#A-Z0-9.@$-]+)\s*=\s*(.+)$", c.strip(), re.I)
        if m:
            destino, valor_orig = m.group(1).upper(), m.group(2).strip()
            literal = re.match(r"^('(?:[^']|'')*'|\"[^\"]*\"|[+-]?\d+(?:[.,]\d+)?|TRUE|FALSE)$", valor_orig.upper())
            atribs.append((i, seg, valor_orig if literal else '', destino.split('(')[0]))
            if not literal and re.search(r'[+\-*/]', sem_literais(valor_orig)):
                calculos.append((i, i, seg, c.strip()))
            if literal and valor_orig.startswith(("'", '"')) and len(valor_orig) >= 10 and ' ' in valor_orig:
                mensagens.append({'linha': i, 'paragrafo': seg, 'tipo': 'texto atribuído', 'texto': valor_orig.strip("'\"")})
        m = re.match(r"MOVE\s+(?:EDITED\s+|ROUNDED\s+|LEFT\s+|RIGHT\s+)*(.+?)\s+TO\s+(.+)$", c.upper().strip())
        if m:
            origem_o = re.match(r"MOVE\s+(?:\w+\s+)*?('(?:[^']|'')*'|\"[^\"]*\"|\S+)\s+TO\s", c.strip(), re.I)
            origem = origem_o.group(1) if origem_o else m.group(1)
            literal = re.match(r"^('(?:[^']|'')*'|\"[^\"]*\"|[+-]?\d+(?:[.,]\d+)?)$", origem)
            for d in re.split(r'[\s,]+', m.group(2).strip()):
                if d:
                    atribs.append((i, seg, origem if literal else '', d.split('(')[0]))
        if tok[0] in ('COMPUTE', 'ADD', 'SUBTRACT', 'MULTIPLY', 'DIVIDE'):
            calculos.append((i, i, seg, c.strip()))
        i += 1

    # ---- cortes das seções
    for k, s in enumerate(segs, 1):
        partes, ini = [], s['inicio']
        while ini <= s['fim']:
            fim = min(s['fim'], ini + max_secao - 1)
            partes.append((ini, fim))
            ini = fim + 1
        s['arquivos'] = [{'arquivo': f'{k:03d}-{s["nome"].strip("()")}{"-parte" + str(q) if len(partes) > 1 else ""}.txt',
                          'inicio': a, 'fim': b} for q, (a, b) in enumerate(partes, 1)]
    return {'views': views, 'consts': consts, 'usando': usando, 'segs': segs, 'chamadas': chamadas, 'dados': dados,
            'crud': crud, 'arquivos': arquivos, 'marcos': marcos, 'telas': telas, 'teclas': teclas,
            'condicoes': condicoes, 'atribs': atribs, 'calculos': calculos, 'mensagens': mensagens,
            'decisoes': decisoes, 'nao_rec': nao_rec, 'dd': (dd_ini, dd_fim)}


def escrever(o, r, pasta, rel, encontrados, executado_por):
    f = o['fonte']
    sec = os.path.join(pasta, 'secoes')
    os.makedirs(sec, exist_ok=True)
    for x in os.listdir(sec):
        os.remove(os.path.join(sec, x))
    larg = len(str(f.n()))
    for s in r['segs']:
        for q, a in enumerate(s['arquivos'], 1):
            with open(os.path.join(sec, a['arquivo']), 'w', encoding='utf-8') as fh:
                fh.write(f'# {o["nome"]} · {s["nome"]} · linhas {a["inicio"]}-{a["fim"]}'
                         + (f' (parte {q} de {len(s["arquivos"])})' if len(s['arquivos']) > 1 else '') + '\n')
                fh.write('# Cite as linhas como [Lnnn] (número antes do |, não o 0010 do Natural). '
                         'Linha que começa com * ou /* é comentário.\n')
                for i in range(a['inicio'], a['fim'] + 1):
                    fh.write(f'L{i:<{larg}} | {f.visivel(i)}\n')
    dd_ini, dd_fim = r['dd']
    with open(os.path.join(pasta, 'dados.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f'# {o["nome"]} · DEFINE DATA' + (f' · linhas {dd_ini}-{dd_fim}' if dd_ini else ' · não encontrado') + '\n')
        if dd_ini and dd_fim:
            for i in range(dd_ini, dd_fim + 1):
                fh.write(f'L{i:<{larg}} | {f.visivel(i)}\n')
    escrever_csv(os.path.join(pasta, 'crud.csv'), CRUD_CAB, r['crud'])
    L = lambda a, b=None: f'[L{a}]' if b is None or b == a else f'[L{a}-{b}]'
    md = [f'# Resumo mecânico: {o["nome"]}\n',
          '> Gerado por `extrair_natural.py`. **Não edite à mão**: rode o script de novo. Fase 1: sem modelo-alvo.\n',
          '> Tudo aqui é extração mecânica. A interpretação é da camada 2.\n\n',
          f'- Fonte: `{rel}` · {f.n()} linhas · Natural, tipo **{o["tipo"]}**\n',
          f'- Executado por: {", ".join(executado_por) or "nenhum JCL encontrado"}\n',
          f'- Áreas de dados usadas: {", ".join(f"{t} USING {a}" for _, t, a in r["usando"]) or "nenhuma"}\n',
          '- DEFINE DATA em `dados.txt`. As linhas citadas são as linhas físicas do arquivo.\n',
          '\n## Seções (programa principal e sub-rotinas)\n',
          tabela_md(['#', 'Seção', 'Linhas', 'Arquivo(s)'],
                    [(k, s['nome'], L(s['inicio'], s['fim']), ', '.join(a['arquivo'] for a in s['arquivos']))
                     for k, s in enumerate(r['segs'], 1)]),
          '\n## Views (DDM)\n',
          tabela_md(['View', 'DDM', 'Campos', 'Linha'],
                    [(v['nome'], v['ddm'], ', '.join(v['campos']), L(v['linha'])) for v in r['views'].values()]),
          '\n## Chamadas (CALLNAT, FETCH, PERFORM, INCLUDE, CALL)\n',
          tabela_md(['Linha', 'Seção', 'Alvo', 'Tipo', 'Fonte encontrado?'],
                    [(L(c['linha']), c['paragrafo'], c['alvo'], c['tipo'],
                      '—' if c['tipo'] == 'PERFORM' else ('sim' if c['alvo'] in encontrados else 'NÃO ENCONTRADO'))
                     for c in r['chamadas']]),
          '\n## Telas e teclas\n',
          tabela_md(['Linha', 'Seção', 'Mapa'], [(L(t['linha']), t['paragrafo'], t['mapa']) for t in r['telas']]),
          '\n', tabela_md(['Linha', 'Seção', 'SET KEY'], [(L(i), s, k) for i, s, k in r['teclas']]),
          '\n## Acesso a dados\n',
          'Tabela `DDM:<nome>` = view Natural (Adabas, ou Db2 se a DDM apontar para tabela Db2). '
          'Sem `DDM:` = Natural SQL no Db2.\n\n',
          tabela_md(['Linha', 'Seção', 'Operação', 'Tabela', 'Colunas', 'Observação'],
                    [(L(d['linha']), d['paragrafo'], d['op'], d['tabela'], ', '.join(d['colunas']), d['obs'])
                     for d in r['dados']]),
          '\n### Campos gravados juntos na mesma instrução (evidência E1)\n',
          tabela_md(['Linha', 'Seção', 'Operação', 'Tabela', 'Campos'],
                    [(L(d['linha']), d['paragrafo'], d['op'], d['tabela'], ', '.join(d['colunas']))
                     for d in r['dados'] if d['op'] in ('C', 'U')]),
          '\n## Marcos de unidade de trabalho\n',
          tabela_md(['Linha', 'Seção', 'Marco'], [(L(i), s, m) for i, s, m in r['marcos']]),
          '\n## Arquivos de trabalho e relatórios\n',
          tabela_md(['Linha', 'Seção', 'Operação', 'Arquivo', 'DD provável'],
                    [(L(a['linha']), a['paragrafo'], a['op'], a['arquivo'], a['dd']) for a in r['arquivos']]),
          '\n## Decisões (DECIDE)\n',
          tabela_md(['Linha', 'Seção', 'Sujeito', 'Valor', 'Linha do ramo', 'Chama'],
                    [(L(d['linha']), d['paragrafo'], d['sujeito'], rm['valor'], L(rm['linha']), ', '.join(rm['destinos']))
                     for d in r['decisoes'] for rm in d['ramos']]),
          '\n## Condições (IF, DECIDE, ACCEPT/REJECT, UNTIL/WHILE)\n',
          tabela_md(['Linhas', 'Seção', 'Texto'], [(L(a, b), s, t) for a, b, s, t in r['condicoes']]),
          '\n## Mensagens ao usuário (REINPUT e textos atribuídos)\n',
          'Mensagem de validação costuma revelar regra de negócio.\n\n',
          tabela_md(['Linha', 'Seção', 'Tipo', 'Texto'],
                    [(L(m['linha']), m['paragrafo'], m['tipo'], m['texto']) for m in r['mensagens']]),
          '\n## Valores atribuídos por literal\n',
          tabela_md(['Linha', 'Seção', 'Valor', 'Campo'], [(L(i), s, v, d) for i, s, v, d in r['atribs'] if v]),
          '\n## Cálculos\n',
          tabela_md(['Linhas', 'Seção', 'Texto'], [(L(a, b), s, t) for a, b, s, t in r['calculos']]),
          '\n## Constantes (INIT/CONST)\n',
          tabela_md(['Linha', 'Campo', 'Tipo', 'Valor'], [(L(i), nm, t, v) for i, nm, t, v in r['consts']]),
          '\n## Não reconhecido\n',
          tabela_md(['Linha', 'Texto'], [(L(i), t) for i, t in r['nao_rec']])]
    open(os.path.join(pasta, 'resumo-mecanico.md'), 'w', encoding='utf-8').write(''.join(md))
    meta = {'modulo': o['nome'], 'tecnologia': 'natural', 'formato': 'natural', 'tipo': o['tipo'], 'fonte': rel,
            'hash': f.hash, 'linhas': f.n(), 'livre': True,
            'paragrafos': [{'nome': s['nome'], 'inicio': s['inicio'], 'fim': s['fim'], 'arquivos': s['arquivos']}
                           for s in r['segs']],
            'executado_por': executado_por, 'chamadas': r['chamadas'], 'dados': r['dados'],
            'arquivos': r['arquivos'], 'marcos': [{'linha': i, 'paragrafo': s, 'marco': m} for i, s, m in r['marcos']],
            'telas': r['telas'], 'teclas': [{'linha': i, 'tecla': k} for i, _, k in r['teclas']],
            'decisoes': r['decisoes'], 'mensagens': r['mensagens'], 'cics': [], 'selects': []}
    json.dump(meta, open(os.path.join(pasta, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('legado')
    ap.add_argument('inventario')
    ap.add_argument('--max-linhas-secao', type=int, default=120)
    ap.add_argument('--extensoes', default='', help='ex.: .NSP=programa,.TXT=subprograma (soma ao padrão)')
    a = ap.parse_args()
    extensoes = dict(EXT_PADRAO)
    for par in filter(None, a.extensoes.split(',')):
        k, v = par.split('=')
        extensoes[k.strip().upper()] = v.strip()
    leg, inv = a.legado, a.inventario
    os.makedirs(inv, exist_ok=True)
    objs = []
    for p in listar(os.path.join(leg, 'natural')):
        f = Fonte(p, 'natural')
        objs.append({'nome': nome_modulo(p), 'caminho': p, 'fonte': f, 'tipo': tipo_objeto(p, f, extensoes)})
    nomes = {o['nome'] for o in objs}
    outros = {nome_modulo(p) for sub in ('cobol', 'outros') for p in listar(os.path.join(leg, sub))}
    areas = areas_de_dados(objs)
    ddm_campos, ddm_info = [], {}
    for o in objs:
        if o['tipo'] == 'DDM':
            campos, origem = parse_ddm(o, os.path.relpath(o['caminho'], leg))
            ddm_campos += campos
            ddm_info[o['nome']] = origem
    escrever_csv(os.path.join(inv, 'ddm-campos.csv'), ['ddm', 'campo', 'formato', 'nome_curto', 'linha', 'arquivo'],
                 ddm_campos)
    executado = {}
    jp = os.path.join(inv, 'jobs.json')
    if os.path.exists(jp):
        for j in json.load(open(jp, encoding='utf-8'))['jobs']:
            for st in j['steps']:
                for pr in st['programas']:
                    executado.setdefault(pr, []).append(f'{j["job"]}.{st["step"]}')
    fila = ler_fila(os.path.join(inv, 'fila-modulos.csv'))
    linhas_fila, inv_rows, metas = [], [], []
    chamado_por = defaultdict(set)
    resultados = []
    for o in objs:
        if o['tipo'] in CODIGO:
            r = analisar(o, areas, ddm_info, a.max_linhas_secao)
            resultados.append((o, r))
            for c in r['chamadas']:
                chamado_por[c['alvo']].add(o['nome'])
    for o, r in resultados:
        rel = os.path.relpath(o['caminho'], leg)
        pasta = os.path.join(inv, 'extracao', o['nome'])
        os.makedirs(pasta, exist_ok=True)
        meta = escrever(o, r, pasta, rel, nomes | outros, executado.get(o['nome'], []))
        metas.append(meta)
        n_arq = sum(len(s['arquivos']) for s in r['segs'])
        linhas_fila.append(linha_fila(fila, o['nome'], 'natural', o['fonte'].n(), len(r['segs']), n_arq, o['fonte'].hash))
        inv_rows.append((o['nome'], o['tipo'], o['fonte'].n(), ', '.join(sorted({t['mapa'] for t in r['telas']})),
                         ', '.join(sorted({d['tabela'] for d in r['dados'] if d['op'] in 'CUD'})),
                         ', '.join(sorted({d['tabela'] for d in r['dados'] if d['op'] == 'R'})),
                         ', '.join(sorted({c['alvo'] for c in r['chamadas'] if c['tipo'] != 'PERFORM'})),
                         ', '.join(sorted(chamado_por.get(o['nome'], []))), ', '.join(executado.get(o['nome'], []))))
    # objetos de apoio (mapas, áreas de dados, DDMs): meta.json sem fila
    for o in objs:
        if o['tipo'] in CODIGO:
            continue
        f = o['fonte']
        rotulos = []
        if o['tipo'] == 'mapa':
            for i in range(1, f.n() + 1):
                if not f.comentario(i):
                    rotulos += [{'linha': i, 'texto': t} for t in re.findall(r"'([^']+)'", f.codigo(i))]
        pasta = os.path.join(inv, 'extracao', o['nome'])
        os.makedirs(pasta, exist_ok=True)
        json.dump({'modulo': o['nome'], 'tecnologia': 'natural', 'formato': 'natural', 'tipo': o['tipo'],
                   'fonte': os.path.relpath(o['caminho'], leg), 'hash': f.hash, 'linhas': f.n(), 'apoio': True,
                   'rotulos': rotulos, 'origem_ddm': ddm_info.get(o['nome'], '')},
                  open(os.path.join(pasta, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    gravar_fila(inv, linhas_fila, {'natural'})
    consolidar_crud(inv)
    usados = {c['alvo'] for _, r in resultados for c in r['chamadas'] if c['tipo'] != 'PERFORM'} | \
             {t['mapa'] for _, r in resultados for t in r['telas'] if not t['mapa'].startswith('(')} | \
             {a for _, r in resultados for _, _, a in r['usando']} | \
             {v['ddm'] for _, r in resultados for v in r['views'].values()}
    faltam = sorted(x for x in usados if x not in nomes and x not in outros and not x.startswith('#'))
    open(os.path.join(inv, 'inventario-natural.md'), 'w', encoding='utf-8').write(''.join([
        '# Inventário da extração Natural\n\n> Gerado por `extrair_natural.py`. Não edite à mão. Fase 1: sem modelo-alvo.\n\n',
        f'- Objetos: {len(objs)} (' + ', '.join(f'{t}: {sum(1 for o in objs if o["tipo"] == t)}'
                                               for t in sorted({o['tipo'] for o in objs})) + ')\n',
        f'- DDMs: ' + (', '.join(f'{k} ({v})' for k, v in sorted(ddm_info.items())) or 'nenhuma') + '\n\n',
        '## Objetos com código\n',
        tabela_md(['Objeto', 'Tipo', 'Linhas', 'Mapas', 'Grava (C/U/D)', 'Lê', 'Chama', 'Chamado por', 'Executado por'],
                  inv_rows),
        '\n## Objetos de apoio\n',
        tabela_md(['Objeto', 'Tipo'], [(o['nome'], o['tipo']) for o in objs if o['tipo'] not in CODIGO]),
        '\n## Dependências não encontradas (pedir os fontes ou registrar como "não analisada")\n',
        f'- {", ".join(faltam) or "nenhuma"}\n',
        '\nCALL para MQ (`MQ*`, `CSQ*`) e outros `CALL` externos são candidatos a integração '
        '(ver `montar_candidatos.py`).\n']))
    pend = sum(1 for l in linhas_fila if l[5] in ('pendente', 'refazer'))
    print(f'{len(objs)} objetos Natural ({len(resultados)} com código), {len(ddm_campos)} campos de DDM. '
          f'Fila Natural: {pend} pendente(s) ou a refazer. Saída em {inv}')


if __name__ == '__main__':
    main()
