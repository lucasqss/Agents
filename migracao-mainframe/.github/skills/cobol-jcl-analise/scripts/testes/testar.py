#!/usr/bin/env python3
"""Teste dos scripts com os fontes sintéticos de testes/legado (nenhum dado real).

Uso: python3 testar.py   (cria uma pasta temporária e apaga no fim)
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

aqui = os.path.dirname(os.path.abspath(__file__))
scripts = os.path.dirname(aqui)
leg = os.path.join(aqui, 'legado')
inv = tempfile.mkdtemp(prefix='inv-teste-')
falhas = []


def checa(cond, msg):
    print(('ok    ' if cond else 'FALHA ') + msg)
    if not cond:
        falhas.append(msg)


def ler(p):
    return open(os.path.join(inv, p), encoding='utf-8').read()


try:
    subprocess.run([sys.executable, os.path.join(scripts, 'extrair_cobol.py'), leg, inv], check=True)
    crud = list(csv.reader(open(os.path.join(inv, 'matriz-crud.csv'), encoding='utf-8'), delimiter=';'))
    upd = {r[1] for r in crud if r[0] == 'TBPAG' and r[2] == 'U' and r[3] == 'PGMPAG01'}
    checa(upd == {'CD_SIT', 'DT_PAGTO', 'QT_DIAS'}, 'UPDATE de PGMPAG01 grava CD_SIT, DT_PAGTO e QT_DIAS juntos')
    checa({r[1] for r in crud if r[0] == 'TBPAG_HIST' and r[2] == 'C'} == {'NR_PEDIDO', 'CD_SIT', 'DT_EVENTO'},
          'INSERT em TBPAG_HIST com as três colunas')
    checa(any(r[0] == 'TBPAG_DEST' and r[2] == 'D' for r in crud), 'DELETE em TBPAG_DEST')
    checa(any(r[0] == 'TBPAG' and r[1] == 'VL_CREDITO' and 'cursor CUR-DEST' in r[8] for r in crud),
          'cursor com join resolve alias P → TBPAG')
    lay = ler('layouts/CPYPAG.md')
    checa('**92 bytes**' in lay, 'copybook com 92 bytes')
    checa('| PAG-VL-CREDITO | S9(13)V99 | COMP-3 | 8 | 11-18 |' in lay, 'COMP-3 S9(13)V99 = 8 bytes na posição 11')
    checa('| PAG-DADOS-VEIC | (grupo) |  | 20 | 20-39 |' in lay, 'REDEFINES começa na posição do redefinido')
    checa('| PAG-DEST | (grupo) |  | 50 | 41-90 |' in lay, 'OCCURS 5 × 10 bytes')
    checa('| PAG-QT-DIAS | S9(04) | BINARIO | 2 | 91-92 |' in lay, 'COMP S9(04) = 2 bytes')
    sec = ler('extracao/PGMPAG01/secoes/004-3000-PAGAR.txt')
    checa("L40 |         MOVE 'R' TO PAG-CD-SIT" in sec, 'seção preserva a linha original')
    res = ler('extracao/PGMPAG01/resumo-mecanico.md')
    checa('Executado por: JOBPAG1.STEP02' in res, 'programa ligado ao step do JCL (RUN PROGRAM)')
    checa("| [L42] | 3000-PAGAR | 'P' | PAG-CD-SIT | PAG-SIT-PAGO |" in res, 'SET … TO TRUE vira valor do nível 88')
    checa('| [L35] | 2000-PROCESSAR | COMMIT |' in res, 'COMMIT registrado como marco')
    checa('| JOBPAG1 | JOBPAG2 | PRD.PAG.LIBERADOS |' in ler('cadeia-jobs.md'), 'cadeia JOBPAG1 → JOBPAG2 via GDG')
    checa('SYNCPOINT' in ler('extracao/PGMPAG02/resumo-mecanico.md'), 'SYNCPOINT do CICS registrado')

    os.makedirs(os.path.join(inv, 'fichas-modulo'))
    for f in os.listdir(os.path.join(aqui, 'fichas')):
        shutil.copy(os.path.join(aqui, 'fichas', f), os.path.join(inv, 'fichas-modulo', f))
    subprocess.run([sys.executable, os.path.join(scripts, 'conferir_fichas.py'), leg, inv, '--comparar', 'deepseek'],
                   check=True)
    fila = {r['modulo']: r for r in csv.DictReader(open(os.path.join(inv, 'fila-modulos.csv'), encoding='utf-8'),
                                                   delimiter=';')}
    checa(fila['PGMPAG01']['status'] == 'conferida', 'ficha correta: conferida')
    checa(fila['PGMPAG01']['modelo'] == 'qwen-teste', 'modelo da ficha registrado na fila')
    checa(fila['PGMPAG02']['status'] == 'refazer', 'ficha com erros: refazer')
    rel = ler('conferencia-fichas.md')
    for esperado in ("trecho `MOVE 'X' TO PAG-CD-SIT`", 'TBPAG_INEXISTENTE', '"9999-FIM" não existe',
                     'fora do fonte', 'item sem linha citada', 'NOME-DO-MODULO', 'sem título "###"'):
        checa(esperado in rel, f'erro detectado: {esperado}')
    comp = ler('conferencia/comparacao-PGMPAG01.md')
    checa('Trecho só na principal' in comp, 'comparação entre modelos lista diferenças')
    # roda de novo: status preservado
    subprocess.run([sys.executable, os.path.join(scripts, 'extrair_cobol.py'), leg, inv], check=True,
                   stdout=subprocess.DEVNULL)
    fila = {r['modulo']: r for r in csv.DictReader(open(os.path.join(inv, 'fila-modulos.csv'), encoding='utf-8'),
                                                   delimiter=';')}
    checa(fila['PGMPAG01']['status'] == 'conferida', 'nova extração preserva o status da fila')
finally:
    shutil.rmtree(inv, ignore_errors=True)

print(f'\n{len(falhas)} falha(s)')
sys.exit(1 if falhas else 0)
