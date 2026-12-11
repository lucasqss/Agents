#!/usr/bin/env python3
"""Camada 0 para uma tecnologia sem extrator próprio (Easytrieve, REXX, PL/I, Assembler, …).

Uso:
    python3 extrair_generico.py <pasta-legado> <pasta-inventario> --tecnologia <nome>
                                [--pasta outros/<nome>] [--max-linhas-secao 80]

Lê <pasta-legado>/outros/<nome>/ (ou --pasta). Não interpreta a linguagem: corta cada arquivo em
blocos (em linha em branco ou em linha que começa na coluna 1, perto do limite) e lista as linhas
que mencionam chamadas, SQL, arquivos e condições, para orientar a ficha. Assim, /ficha-modulo e
conferir_fichas.py funcionam para qualquer linguagem.

Gera extracao/<MODULO>/ (resumo-mecanico.md, secoes/, meta.json, crud.csv vazio) e linhas na
fila-modulos.csv com tecnologia = <nome> (as outras tecnologias são preservadas).
Quando uma tecnologia aparecer muito, vale escrever um extrator próprio, como extrair_natural.py.
"""
import argparse
import json
import os
import re
import sys

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'cobol-jcl-analise', 'scripts'))
from extrair_cobol import (CRUD_CAB, Fonte, escrever_csv, gravar_fila, ler_fila, linha_fila, listar,  # noqa: E402
                           nome_modulo, sem_literais, tabela_md)

PADROES = [
    ('chamada', r'\b(CALL|LINK|XCTL|EXEC|PERFORM|INCLUDE|COPY|ADDRESS|SIGNAL)\b'),
    ('SQL', r'\b(SELECT|INSERT|UPDATE|DELETE|COMMIT|ROLLBACK)\b'),
    ('arquivo', r'\b(FILE|READ|WRITE|GET|PUT|OPEN|CLOSE|PRINT|REPORT|EXECIO|ALLOC)\b'),
    ('condição', r'\b(IF|WHEN|CASE|EVALUATE|SELECT\s+WHEN|DO\s+WHILE|DO\s+UNTIL)\b'),
]


def blocos(f, maximo):
    out, ini = [], 1
    n = f.n()
    for i in range(1, n + 1):
        tam = i - ini + 1
        prox = f.linhas[i] if i < n else None
        quebra = prox is not None and (not prox.strip() or (prox[:1].strip() and not prox.lstrip().startswith(('*', '/*', '#'))))
        if i == n or tam >= maximo or (tam >= maximo // 2 and quebra):
            out.append((ini, i))
            ini = i + 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('legado')
    ap.add_argument('inventario')
    ap.add_argument('--tecnologia', required=True)
    ap.add_argument('--pasta')
    ap.add_argument('--max-linhas-secao', type=int, default=80)
    a = ap.parse_args()
    tec = a.tecnologia.lower()
    pasta_fontes = os.path.join(a.legado, a.pasta or os.path.join('outros', tec))
    fila = ler_fila(os.path.join(a.inventario, 'fila-modulos.csv'))
    linhas_fila = []
    for p in listar(pasta_fontes):
        f = Fonte(p, 'generico')
        mod = nome_modulo(p)
        rel = os.path.relpath(p, a.legado)
        pasta = os.path.join(a.inventario, 'extracao', mod)
        sec = os.path.join(pasta, 'secoes')
        os.makedirs(sec, exist_ok=True)
        for x in os.listdir(sec):
            os.remove(os.path.join(sec, x))
        larg = len(str(f.n()))
        pars = []
        for k, (ini, fim) in enumerate(blocos(f, a.max_linhas_secao), 1):
            nome = f'BLOCO-{k:02d}'
            arq = f'{k:03d}-{nome}.txt'
            pars.append({'nome': nome, 'inicio': ini, 'fim': fim, 'arquivos': [{'arquivo': arq, 'inicio': ini, 'fim': fim}]})
            with open(os.path.join(sec, arq), 'w', encoding='utf-8') as fh:
                fh.write(f'# {mod} · {nome} · linhas {ini}-{fim} · tecnologia {tec}\n')
                fh.write('# Cite as linhas como [Lnnn].\n')
                for i in range(ini, fim + 1):
                    fh.write(f'L{i:<{larg}} | {f.visivel(i)}\n')
        achados = []
        chamadas = []
        for i in range(1, f.n() + 1):
            t = sem_literais(f.codigo(i)).upper()
            for rotulo, pad in PADROES:
                if re.search(pad, t):
                    achados.append((f'[L{i}]', rotulo, f.codigo(i).strip()[:100]))
            m = re.search(r"\b(?:CALL|LINK|XCTL)\s+(?:PROGRAM\s*\(\s*)?'?([A-Z0-9#@$-]+)", f.codigo(i).upper())
            if m:
                chamadas.append({'linha': i, 'paragrafo': next(x['nome'] for x in pars if x['inicio'] <= i <= x['fim']),
                                 'alvo': m.group(1), 'tipo': 'CALL'})
        md = [f'# Resumo mecânico: {mod}\n',
              f'> Gerado por `extrair_generico.py` (tecnologia **{tec}**, sem extrator próprio). Não edite à mão.\n',
              '> O script não entende a linguagem: só corta em blocos e aponta linhas que merecem atenção.\n\n',
              f'- Fonte: `{rel}` · {f.n()} linhas\n\n',
              '## Blocos\n',
              tabela_md(['Bloco', 'Linhas', 'Arquivo'], [(x['nome'], f'[L{x["inicio"]}-{x["fim"]}]', x['arquivos'][0]['arquivo'])
                                                      for x in pars]),
              '\n## Linhas que mencionam chamadas, SQL, arquivos ou condições\n',
              tabela_md(['Linha', 'Tipo', 'Texto'], achados)]
        open(os.path.join(pasta, 'resumo-mecanico.md'), 'w', encoding='utf-8').write(''.join(md))
        escrever_csv(os.path.join(pasta, 'crud.csv'), CRUD_CAB, [])
        json.dump({'modulo': mod, 'tecnologia': tec, 'formato': 'generico', 'tipo': tec, 'fonte': rel, 'hash': f.hash,
                   'linhas': f.n(), 'livre': True, 'paragrafos': pars, 'chamadas': chamadas, 'dados': [],
                   'arquivos': [], 'marcos': [], 'telas': [], 'decisoes': [], 'mensagens': [], 'cics': [],
                   'executado_por': []},
                  open(os.path.join(pasta, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        linhas_fila.append(linha_fila(fila, mod, tec, f.n(), len(pars), len(pars), f.hash))
    gravar_fila(a.inventario, linhas_fila, {tec})
    print(f'{len(linhas_fila)} arquivo(s) de {tec} cortados em blocos. Saída em {a.inventario}')


if __name__ == '__main__':
    main()
