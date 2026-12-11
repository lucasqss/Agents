#!/usr/bin/env python3
"""Teste dos scripts da skill requisitos-legado com fontes sintéticos (nenhum dado real).

Uso: python3 testar.py [--plantuml plantuml.jar]   (cria uma pasta temporária e apaga no fim)

Junta os fontes de teste do cobol-jcl-analise (COBOL, JCL, DDL) com os daqui (Natural, JCL de
Natural batch, Easytrieve) e roda a sequência completa: extrair_cobol → extrair_natural →
extrair_generico → montar_candidatos → conferir_fichas → conferir_especificacoes.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
aqui = os.path.dirname(os.path.abspath(__file__))
scripts = os.path.dirname(aqui)
cobol_scripts = os.path.join(scripts, '..', '..', 'cobol-jcl-analise', 'scripts')
jar = sys.argv[sys.argv.index('--plantuml') + 1] if '--plantuml' in sys.argv else None
tmp = tempfile.mkdtemp(prefix='req-teste-')
leg, inv = os.path.join(tmp, 'legado'), os.path.join(tmp, 'inventario')
falhas = []


def checa(cond, msg):
    print(('ok    ' if cond else 'FALHA ') + msg)
    if not cond:
        falhas.append(msg)


def ler(p, base=None):
    return open(os.path.join(base or inv, p), encoding='utf-8').read()


def csv_dict(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter=';'))


def roda(script, *args, pasta=scripts, ok=(0,)):
    r = subprocess.run([sys.executable, os.path.join(pasta, script), *args], capture_output=True, text=True)
    if r.returncode not in ok:
        print(r.stdout, r.stderr)
        raise SystemExit(f'{script} terminou com {r.returncode}')
    return r


def especificacao(nome):
    """Copia o exemplo de especificação para uma pasta nova e devolve o caminho da pasta 1.7."""
    base = os.path.join(tmp, nome)
    shutil.copytree(os.path.join(aqui, 'especificacao'), base)
    return os.path.join(base, '1.7-especificacao-as-is')


def troca(caminho, velho, novo):
    t = open(caminho, encoding='utf-8').read()
    assert velho in t, f'{velho!r} não está em {caminho}'
    open(caminho, 'w', encoding='utf-8').write(t.replace(velho, novo, 1))


try:
    shutil.copytree(os.path.join(cobol_scripts, 'testes', 'legado'), leg)
    shutil.copytree(os.path.join(aqui, 'legado'), leg, dirs_exist_ok=True)
    os.makedirs(inv)

    # camada 0
    roda('extrair_cobol.py', leg, inv, pasta=cobol_scripts)
    roda('extrair_natural.py', leg, inv)
    roda('extrair_generico.py', leg, inv, '--tecnologia', 'easytrieve')
    roda('montar_candidatos.py', inv)

    fila = {r['modulo']: r for r in csv_dict(os.path.join(inv, 'fila-modulos.csv'))}
    checa({m: fila[m]['tecnologia'] for m in ('PGMPAG01', 'PAGLIB', 'RELPAG') if m in fila} ==
          {'PGMPAG01': 'cobol', 'PAGLIB': 'natural', 'RELPAG': 'easytrieve'},
          'fila preserva as três tecnologias')
    checa('MPAG00' not in fila and 'LDAPAG' not in fila, 'mapa e LDA são apoio, fora da fila')

    crud = list(csv.reader(open(os.path.join(inv, 'matriz-crud.csv'), encoding='utf-8'), delimiter=';'))
    upd = {r[1] for r in crud if r[0] == 'DDM:PAG-PEDIDO' and r[2] == 'U' and r[3] == 'PAGLIB'}
    checa(upd == {'CD-SIT', 'DT-LIBERACAO'}, 'UPDATE Adabas grava só os campos atribuídos (CD-SIT, DT-LIBERACAO)')
    checa(any(r[0] == 'TBPAG' and r[2] == 'R' and r[3] == 'PAGCONS' for r in crud), 'Natural SQL: leitura de TBPAG')
    checa(any(r[0] == 'TBPAG' and r[3] == 'PGMPAG01' for r in crud), 'matriz-crud consolidada mantém o COBOL')

    meta = json.load(open(os.path.join(inv, 'extracao', 'MENUPAG', 'meta.json'), encoding='utf-8'))
    valores = [r['valor'] for d in meta.get('decisoes', []) for r in d['ramos']]
    checa(["'1'", "'2'", "'3'"] == valores[:3], 'DECIDE ON com as três opções do menu')
    checa('Executado por: JOBNAT1.STEP01' in ler('extracao/PAGREL/resumo-mecanico.md'),
          'PAGREL executado pelo Natural batch (CMSYNIN)')
    checa('2 - LIBERAR PAGAMENTO' in ler('mapa-menus.md'), 'mapa de menus com o rótulo do mapa')

    cands = {r['id']: r for r in csv_dict(os.path.join(inv, 'candidatos-casos-uso.csv'))}
    tipos = {r['tipo'] for r in cands.values()}
    checa({'opcao-menu', 'transacao', 'job'} <= tipos, 'candidatos de menu, transação e job')
    lib = next((r for r in cands.values() if r['chave'] == "MENU:MENUPAG:'2'"), None)
    checa(lib is not None and 'DDM:PAG-PEDIDO' in lib['tabelas_gravadas'], 'opção 2 grava PAG-PEDIDO')
    cadeia = ler(os.path.join('cadeias', lib['id'] + '.md')) if lib else ''
    checa('@startuml' in cadeia and '@enduml' in cadeia and 'CALL MQ [PAGLIB L25]' in cadeia,
          'cadeia da opção 2 com esqueleto PlantUML e a chamada MQ')
    ev = re.findall(r'\| \d+ \| +(\w+) \| (L\d+) \|', cadeia)
    checa(ev.index(('PAGLIB', 'L21')) < ev.index(('PAGLIB', 'L24')), 'UPDATE antes do END TRANSACTION na cadeia')
    integ = csv_dict(os.path.join(inv, 'candidatos-integracoes.csv'))
    checa(any(r['identificador'] == 'MQPUT' and r['meio'] == 'MQ' for r in integ), 'MQPUT vira candidato de integração')
    checa(any(r['identificador'] == 'PRD.PAG.MOVTO' for r in integ), 'arquivo lido e não gravado nos JCLs vira integração')
    checa('RELPAG' in ler('visao-mecanica.md'), 'objeto não alcançado listado na visão mecânica')
    ids_antes = {r['chave']: r['id'] for r in cands.values()}
    roda('montar_candidatos.py', inv)
    ids_depois = {r['chave']: r['id'] for r in csv_dict(os.path.join(inv, 'candidatos-casos-uso.csv'))}
    checa(ids_antes == ids_depois, 'ids dos candidatos estáveis entre execuções')

    # camada 1b: ficha de objeto Natural (título "### (PRINCIPAL)")
    os.makedirs(os.path.join(inv, 'fichas-modulo'))
    shutil.copy(os.path.join(aqui, 'fichas', 'PAGLIB.md'), os.path.join(inv, 'fichas-modulo'))
    roda('conferir_fichas.py', leg, inv, pasta=cobol_scripts)
    fila = {r['modulo']: r for r in csv_dict(os.path.join(inv, 'fila-modulos.csv'))}
    checa(fila['PAGLIB']['status'] == 'conferida', 'ficha Natural com "### (PRINCIPAL)" conferida: '
          + fila['PAGLIB']['observacao'])

    # camada 1b: especificação
    jarg = ['--plantuml', jar] if jar else []
    boa = especificacao('boa')
    r = roda('conferir_especificacoes.py', leg, inv, boa, *jarg, ok=(0, 1))
    st = {x['id']: x['status(rascunho|conferido|refazer|validado|descartado)'] for x in csv_dict(os.path.join(boa, 'catalogo-casos-uso.csv'))}
    checa(r.returncode == 0 and st['UC-01'] == 'conferido', 'especificação correta é conferida: '
          + ler('conferencia-especificacoes.md', boa)[-300:].replace('\n', ' '))

    def ruim(nome, arquivo, velho, novo, esperado):
        p = especificacao(nome)
        troca(os.path.join(p, arquivo), velho, novo)
        r = roda('conferir_especificacoes.py', leg, inv, p, ok=(0, 1))
        rel = ler('conferencia-especificacoes.md', p)
        checa(r.returncode == 1 and esperado in rel, f'reprova {nome} ("{esperado}")')

    uc = 'casos-uso/UC-01-liberar-pagamento.md'
    ruim('linha-inexistente', uc, '[PAGLIB L28]', '[PAGLIB L98]', 'fora do fonte')
    ruim('trecho-errado', uc, '`FIND PEDIDO WITH NR-PEDIDO`', '`READ PEDIDO`', 'não está nas linhas citadas')
    ruim('objeto-inexistente', uc, '[PAGLIB L28]', '[PAGXYZ L28]', 'objeto sem extração')
    ruim('regra-inexistente', uc, '(RN-002)', '(RN-099)', 'RN-099 não existe no catálogo')
    ruim('uc-inexistente', 'ciclo-vida/PEDIDO.md', '| UC-01 |', '| UC-09 |', 'UC-09 não existe no catálogo')
    ruim('integracao-inexistente', uc, '| INT-001 |', '| INT-007 |', 'INT-007 não existe no catálogo')
    ruim('plantuml-aberto', uc, '@enduml', '', '@startuml sem @enduml')
    ruim('passo-sem-citacao', uc, '[PAGLIB L28]\n6.', '\n6.', 'passo sem [OBJETO Lnnn]')
    ruim('candidato-sem-uc', 'catalogo-casos-uso.csv', 'C-001;', ';', 'sem caso de uso nem descarte')
    ruim('descarte-sem-motivo', 'catalogo-casos-uso.csv', 'descartado;;fora do exemplo de teste\nUC-03',
         'descartado;;\nUC-03', 'descartado sem motivo')
    ruim('sobra-do-modelo', uc, '## Objetivo\n', '## Objetivo\n\nNOME DO CASO DE USO\n', 'texto do modelo')
    ruim('titulo-faltando', uc, '## Dados\n', '## Dado\n', 'falta o título "## Dados"')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f'\n{len(falhas)} falha(s).')
sys.exit(1 if falhas else 0)
