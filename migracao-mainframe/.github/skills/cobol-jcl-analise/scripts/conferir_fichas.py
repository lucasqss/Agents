#!/usr/bin/env python3
"""Confere as fichas de módulo feitas pelos modelos menores (camada 1), sem LLM.

Uso:
    python3 conferir_fichas.py <pasta-legado> <pasta-inventario> [--comparar SUFIXO]

Para cada fichas-modulo/<MODULO>.md:
  - toda citação [Lnnn] ou [Lnnn-mmm] existe no fonte;
  - todo trecho entre crases aparece nas linhas citadas na mesma linha da ficha
    (maiúsculas e espaços normalizados; "..." ou "…" separam pedaços que devem aparecer em ordem);
  - toda linha "- " tem citação, ou diz "não sei" / "nenhum";
  - na seção "## Parágrafos", cada "### NOME" é um parágrafo real e as citações abaixo dele
    caem dentro das linhas desse parágrafo;
  - todos os parágrafos do resumo mecânico aparecem na ficha;
  - nomes com sublinhado fora de crases (tabela ou coluna Db2) existem no CRUD ou no DDL;
  - não sobrou texto do modelo (NOME-DO-MODULO, NOME-DO-MODELO, 0000-EXEMPLO).

Atualiza fila-modulos.csv: "conferida" ou "refazer" (com o motivo) e o modelo informado na ficha.
Grava conferencia-fichas.md com todos os erros.

--comparar SUFIXO: compara <MODULO>.md com <MODULO>.<SUFIXO>.md (ficha do segundo modelo) e grava
conferencia/comparacao-<MODULO>.md com as linhas e trechos citados só por um dos dois.
"""
import argparse
import csv
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extrair_cobol import Fonte, FILA_CAB, SEP, ler_fila, escrever_csv  # noqa: E402

CIT = re.compile(r'\[L(\d+)(?:\s*-\s*L?(\d+))?\]')
CRASE = re.compile(r'`([^`]+)`')
SOBRAS = ('NOME-DO-MODULO', 'NOME-DO-MODELO', '0000-EXEMPLO')


def norm(s):
    s = re.sub(r'\s+', ' ', s.upper()).strip()
    return s[:-1].rstrip() if s.endswith('.') else s


def contem(texto, trecho):
    pos = 0
    for pedaco in re.split(r'\.\.\.|…', trecho):
        p = norm(pedaco)
        if not p:
            continue
        k = texto.find(p, pos)
        if k < 0:
            # tolera diferença só de espaços perto de parênteses e vírgulas
            t2 = re.sub(r'\s*([(),=])\s*', r'\1', texto)
            p2 = re.sub(r'\s*([(),=])\s*', r'\1', p)
            if p2 not in t2:
                return False
            continue
        pos = k + len(p)
    return True


def ler_ficha(caminho):
    texto = open(caminho, encoding='utf-8').read()
    texto = re.sub(r'<!--.*?-->', '', texto, flags=re.S)
    return texto.split('\n')


def conferir(caminho, fonte, meta, conhecidos):
    erros, avisos = [], []
    linhas = ler_ficha(caminho)
    n = fonte.n()
    pars = {p['nome']: p for p in meta['paragrafos']}
    texto_linha = {i: norm(fonte.visivel(i)) for i in range(1, n + 1)}
    secao, par_atual, vistos = '', None, set()
    modelo = ''
    for k, l in enumerate(linhas, 1):
        ref = f'ficha linha {k}'
        mm = re.search(r'Modelo que preencheu:\s*([^·]+)', l)
        if mm:
            modelo = mm.group(1).strip()
        for s in SOBRAS:
            if s in l:
                erros.append(f'{ref}: texto do modelo não substituído ({s})')
        if l.startswith('## '):
            secao = l[3:].strip().lower()
            par_atual = None
            continue
        if l.startswith('### ') and secao.startswith('parágrafo'):
            nome = l[4:].strip()
            if not nome.startswith('('):
                nome = re.sub(r'\s*\(.*\)\s*$', '', nome)
            nome = nome.upper()
            nome = nome.replace(' SECTION', '')
            if nome not in pars:
                erros.append(f'{ref}: parágrafo "{nome}" não existe no módulo')
                par_atual = None
            else:
                par_atual = pars[nome]
                vistos.add(nome)
            continue
        if not l.lstrip().startswith('- '):
            continue
        baixo = l.lower()
        cits = [(int(a), int(b or a)) for a, b in CIT.findall(l)]
        isento = 'não sei' in baixo or re.search(r'-\s+nenhu(m|ma)\b', baixo) or secao.startswith('dúvida')
        if not cits:
            if not isento:
                erros.append(f'{ref}: item sem linha citada: "{l.strip()[:80]}"')
            continue
        for a, b in cits:
            if a < 1 or b > n or b < a:
                erros.append(f'{ref}: [L{a}{"-" + str(b) if b != a else ""}] fora do fonte (1-{n})')
            elif par_atual and not (par_atual['inicio'] <= a and b <= par_atual['fim']):
                erros.append(f'{ref}: [L{a}-{b}] fora do parágrafo {par_atual["nome"]} '
                             f'({par_atual["inicio"]}-{par_atual["fim"]})')
        validas = [(a, b) for a, b in cits if 1 <= a <= b <= n]
        if validas:
            blocos = [' '.join(texto_linha[i] for i in range(a, b + 1)) for a, b in validas]
            lo, hi = min(a for a, _ in validas), max(b for _, b in validas)
            if hi - lo <= 60:
                blocos.append(' '.join(texto_linha[i] for i in range(lo, hi + 1)))
            for trecho in CRASE.findall(l):
                if not any(contem(bl, trecho) for bl in blocos):
                    erros.append(f'{ref}: trecho `{trecho[:60]}` não está nas linhas citadas')
        fora = CRASE.sub(' ', l)
        if conhecidos:
            for tok in re.findall(r'\b[A-Z][A-Z0-9#@$]*_[A-Z0-9_#@$]+\b', fora):
                if tok not in conhecidos:
                    erros.append(f'{ref}: {tok} não existe no CRUD nem no DDL')
    faltam = [p for p in pars if p not in vistos]
    if faltam:
        erros.append(f'parágrafos sem título "###" na ficha: {", ".join(faltam)}')
    return erros, avisos, modelo


def cobertura(caminho):
    """Linhas citadas e trechos por parágrafo, para comparar duas fichas."""
    por = {}
    atual = '(geral)'
    for l in ler_ficha(caminho):
        if l.startswith('### '):
            atual = l[4:].strip().upper()
        elif l.startswith('## '):
            atual = l[3:].strip()
        d = por.setdefault(atual, {'linhas': set(), 'trechos': set(), 'faz': ''})
        for a, b in CIT.findall(l):
            d['linhas'].update(range(int(a), int(b or a) + 1))
        d['trechos'].update(norm(t) for t in CRASE.findall(l))
        if l.strip().startswith('- Faz:'):
            d['faz'] = l.strip()[6:].strip()
    return por


def comparar(mod, a, b, sufixo, saida):
    ca, cb = cobertura(a), cobertura(b)
    out = [f'# Comparação das fichas de {mod}: principal × {sufixo}\n',
           '> Gerado por `conferir_fichas.py --comparar`. Diferenças para a camada 2 (Claude) decidir.\n']
    difs = 0
    for chave in sorted(set(ca) | set(cb)):
        x, y = ca.get(chave, {'linhas': set(), 'trechos': set(), 'faz': ''}), cb.get(chave, {'linhas': set(), 'trechos': set(), 'faz': ''})
        so_a, so_b = sorted(x['linhas'] - y['linhas']), sorted(y['linhas'] - x['linhas'])
        ta, tb = sorted(x['trechos'] - y['trechos']), sorted(y['trechos'] - x['trechos'])
        if not (so_a or so_b or ta or tb or x['faz'] != y['faz']):
            continue
        difs += 1
        out.append(f'\n## {chave}\n')
        if x['faz'] or y['faz']:
            out.append(f'- Faz (principal): {x["faz"] or "—"}\n- Faz ({sufixo}): {y["faz"] or "—"}\n')
        if so_a:
            out.append(f'- Linhas citadas só na principal: {", ".join(map(str, so_a))}\n')
        if so_b:
            out.append(f'- Linhas citadas só em {sufixo}: {", ".join(map(str, so_b))}\n')
        for t in ta:
            out.append(f'- Trecho só na principal: `{t}`\n')
        for t in tb:
            out.append(f'- Trecho só em {sufixo}: `{t}`\n')
    if not difs:
        out.append('\nSem diferenças.\n')
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    open(saida, 'w', encoding='utf-8').write(''.join(out))
    return difs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('legado')
    ap.add_argument('inventario')
    ap.add_argument('--comparar', metavar='SUFIXO', help='compara <MOD>.md com <MOD>.<SUFIXO>.md')
    a = ap.parse_args()
    inv = a.inventario
    pasta_fichas = os.path.join(inv, 'fichas-modulo')
    fila = ler_fila(os.path.join(inv, 'fila-modulos.csv'))
    if not fila:
        sys.exit('fila-modulos.csv não encontrada: rode um extrator (extrair_cobol.py, extrair_natural.py, extrair_generico.py) antes.')
    conhecidos = set()
    for nome in ('matriz-crud.csv', 'ddl-colunas.csv'):
        p = os.path.join(inv, nome)
        if os.path.exists(p):
            for row in csv.reader(open(p, encoding='utf-8'), delimiter=SEP):
                if len(row) >= 2:
                    conhecidos.update({row[0].upper(), row[0].split('.')[-1].upper(), row[1].upper()})
    relatorio = ['# Conferência das fichas de módulo\n',
                 '> Gerado por `conferir_fichas.py`. Ficha com erro volta para `/ficha-modulo` (status "refazer").\n\n']
    resumo = {'conferida': 0, 'refazer': 0, 'sem ficha': 0}
    for mod, row in sorted(fila.items()):
        ficha = os.path.join(pasta_fichas, mod + '.md')
        meta_p = os.path.join(inv, 'extracao', mod, 'meta.json')
        if not os.path.exists(ficha):
            resumo['sem ficha'] += 1
            continue
        meta = json.load(open(meta_p, encoding='utf-8'))
        fonte = Fonte(os.path.join(a.legado, meta['fonte']), meta.get('formato'))
        if fonte.hash != meta['hash']:
            erros, modelo = ['o fonte mudou depois da extração: rode extrair_cobol.py e refaça a ficha'], ''
        else:
            erros, _, modelo = conferir(ficha, fonte, meta, conhecidos)
        row['status'] = 'refazer' if erros else 'conferida'
        row['modelo'] = modelo or row.get('modelo', '')
        row['observacao'] = ('; '.join(erros[:2]) + (f' (+{len(erros) - 2})' if len(erros) > 2 else ''))[:300] if erros else ''
        resumo[row['status']] += 1
        relatorio.append(f'## {mod}: {row["status"]}\n\n')
        relatorio.append(''.join(f'- {e}\n' for e in erros) if erros else '- sem erros\n')
        if a.comparar:
            outra = os.path.join(pasta_fichas, f'{mod}.{a.comparar}.md')
            if os.path.exists(outra):
                erros_b, _, _ = conferir(outra, fonte, meta, conhecidos)
                difs = comparar(mod, ficha, outra, a.comparar, os.path.join(inv, 'conferencia', f'comparacao-{mod}.md'))
                relatorio.append(f'- ficha {a.comparar}: {len(erros_b)} erro(s); {difs} bloco(s) com diferença '
                                 f'(ver `conferencia/comparacao-{mod}.md`)\n')
        relatorio.append('\n')
    escrever_csv(os.path.join(inv, 'fila-modulos.csv'), FILA_CAB,
                 [[fila[m].get(c, '') for c in FILA_CAB] for m in sorted(fila)])
    open(os.path.join(inv, 'conferencia-fichas.md'), 'w', encoding='utf-8').write(''.join(relatorio))
    print(f'conferidas: {resumo["conferida"]} · refazer: {resumo["refazer"]} · sem ficha: {resumo["sem ficha"]}. '
          f'Detalhes em {os.path.join(inv, "conferencia-fichas.md")}')


if __name__ == '__main__':
    main()
