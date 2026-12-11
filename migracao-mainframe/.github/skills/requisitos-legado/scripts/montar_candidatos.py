#!/usr/bin/env python3
"""Camada 0 dos requisitos: candidatos a caso de uso, cadeias de chamadas e esqueletos de sequência.

Uso:
    python3 montar_candidatos.py <pasta-inventario> [--profundidade 6]

Rode depois dos extratores (extrair_cobol.py, extrair_natural.py, extrair_generico.py). Lê
extracao/*/meta.json e jobs.json e gera, em <pasta-inventario>:
    candidatos-casos-uso.csv     um candidato por opção de menu, transação/programa online, job e
                                 integração de entrada; o id (C-nnn) é estável entre execuções
    cadeias/<C-nnn>.md           cadeia de chamadas a partir do ponto de entrada, eventos em ordem
                                 de linha e esqueleto PlantUML do diagrama de sequência
    mapa-menus.md                árvore de menus → opções → objetos, com o rótulo do mapa
    candidatos-integracoes.csv   arquivos de/para fora dos JCLs, transferências, MQ, LINK/CALL sem fonte
    visao-mecanica.md            números por tecnologia, candidatos e objetos não alcançados
Nada aqui é interpretação: nomes, fusões e descartes são da camada 2 (/especificar-caso-uso).
"""
import argparse
import csv
import json
import os
import re
import sys

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'cobol-jcl-analise', 'scripts'))
from extrair_cobol import SEP, UTILITARIOS, escrever_csv, tabela_md  # noqa: E402

MQ = re.compile(r'^(MQ[A-Z0-9]*|CSQ[A-Z0-9]*)$')
TRANSFERENCIA = {'FTP', 'DMBATCH', 'NDMBATCH', 'XCOM', 'XCOMJOB', 'CONNECT', 'IKJEFT01-FTP'}
CHAMA = ('CALLNAT', 'FETCH', 'FETCH RETURN', 'PERFORM externo', 'CALL', 'CALL externo', 'LINK', 'XCTL', 'CALL MQ')
SEM_RETORNO = ('FETCH', 'XCTL')


def alias(x):
    return re.sub(r'[^A-Za-z0-9_]', '_', x)


class Inventario:
    def __init__(self, inv):
        self.inv = inv
        self.metas = {}
        base = os.path.join(inv, 'extracao')
        for mod in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            p = os.path.join(base, mod, 'meta.json')
            if os.path.exists(p):
                self.metas[mod] = json.load(open(p, encoding='utf-8'))
        jp = os.path.join(inv, 'jobs.json')
        self.jobs = json.load(open(jp, encoding='utf-8')) if os.path.exists(jp) else {'jobs': [], 'datasets': {}}
        self.codigo = {k: v for k, v in self.metas.items() if not v.get('apoio')}
        self.mapas = {k: v for k, v in self.metas.items() if v.get('tipo') == 'mapa'}

    def tipo_chamada(self, c):
        t = c['tipo']
        if t.startswith('CALL dinâmico') or t.endswith('dinâmico'):
            return 'dinâmico'
        if t == 'CALL' and MQ.match(c['alvo']):
            return 'CALL MQ'
        return t

    def eventos(self, mod, ini=None, fim=None):
        m = self.codigo.get(mod, {})
        ev = []
        for t in m.get('telas', []):
            ev.append((t['linha'], 'tela', t['mapa'], ''))
        for c in m.get('chamadas', []):
            t = self.tipo_chamada(c)
            if t in CHAMA or t == 'dinâmico':
                ev.append((c['linha'], 'chamada', c['alvo'], t))
            elif t == 'PERFORM':
                ev.append((c['linha'], 'perform', c['alvo'], ''))
        for d in m.get('dados', []):
            ev.append((d['linha'], 'dados', d['tabela'], f'{d["op"]} {", ".join(d["colunas"][:6])}'
                       + (' …' if len(d['colunas']) > 6 else '')))
        dd_de = {x['arquivo']: x['dd'] for x in m.get('selects', [])}
        for a in m.get('arquivos', []):
            if a.get('arquivo') != 'relatório/tela' and a.get('op') not in ('CLOSE', 'DEFINE'):
                ev.append((a['linha'], 'arquivo', a.get('dd') or dd_de.get(a.get('arquivo'), a.get('arquivo')), a['op']))
        for k in m.get('marcos', []):
            ev.append((k['linha'], 'marco', k['marco'], ''))
        for c in m.get('cics', []):
            if c['comando'] in ('RECEIVE', 'SEND') and c['alvo'].startswith('MAP='):
                ev.append((c['linha'], 'tela', c['alvo'][4:], 'CICS ' + c['comando']))
            elif c['comando'] in ('WEB', 'INVOKE', 'WRITEQ', 'READQ', 'START'):
                ev.append((c['linha'], 'externo', c['alvo'] or c['comando'], 'CICS ' + c['comando']))
        ev.sort()
        return [e for e in ev if (ini is None or e[0] >= ini) and (fim is None or e[0] <= fim)]

    def fluxo(self, mod, ini=None, fim=None):
        """Eventos do objeto em ordem de execução aproximada: segue PERFORM internos a partir do
        primeiro parágrafo (ou da faixa ini-fim); parágrafos nunca alcançados entram no fim, com aviso."""
        m = self.codigo.get(mod, {})
        pars = {p['nome']: (p['inicio'], p['fim']) for p in m.get('paragrafos', [])}
        ev = self.eventos(mod)
        out, alcancados = [], set()

        def faixa(alvo):
            partes = alvo.split(' THRU ')
            if partes[0] not in pars:
                return None
            fim_p = pars[partes[1]][1] if len(partes) > 1 and partes[1] in pars else pars[partes[0]][1]
            return pars[partes[0]][0], fim_p

        def rodar(a, b, pilha):
            for nome, (pi, pf) in pars.items():
                if a <= pi <= b:
                    alcancados.add(nome)
            for e in ev:
                if not (a <= e[0] <= b) or len(out) > 400:
                    continue
                if e[1] == 'perform':
                    fx = faixa(e[2])
                    if fx and e[2] not in pilha and len(pilha) < 25:
                        rodar(fx[0], fx[1], pilha + [e[2]])
                else:
                    out.append(e)

        if ini is not None:
            rodar(ini, fim if fim is not None else 10 ** 9, [])
            return out
        if not pars:
            rodar(1, 10 ** 9, [])
            return out
        primeiro = m['paragrafos'][0]
        rodar(primeiro['inicio'], primeiro['fim'], [primeiro['nome']])
        resto = [p for p in m['paragrafos'] if p['nome'] not in alcancados]
        if resto:
            out.append((resto[0]['inicio'], 'nota', 'parágrafos não alcançados por PERFORM a partir do início '
                        '(fall-through, GO TO ou código morto): ' + ', '.join(p['nome'] for p in resto), ''))
            for p in resto:
                rodar(p['inicio'], p['fim'], [p['nome']])
        return out

    def expandir(self, mod, prof, pilha, ini=None, fim=None):
        """Lista de (nível, objeto, linha, tipo, alvo, detalhe) em ordem de execução aproximada."""
        out = []
        for linha, tipo, alvo, det in self.fluxo(mod, ini, fim):
            out.append((prof, mod, linha, tipo, alvo, det))
            if tipo == 'chamada' and alvo in self.codigo and alvo not in pilha and prof < self.max_prof:
                out += self.expandir(alvo, prof + 1, pilha + [alvo])
                if det not in SEM_RETORNO:
                    out.append((prof, alvo, None, 'retorno', mod, det))
        return out


def rotulo_menu(inv, menu, valor):
    v = valor.strip().strip("'\"").split(',')[0].strip().strip("'\"")
    for t in inv.codigo[menu].get('telas', []):
        mapa = inv.mapas.get(t['mapa'])
        for r in (mapa or {}).get('rotulos', []):
            if v and re.match(re.escape(v) + r'(\W|$)', r['texto'].strip()):
                return r['texto'].strip(), f'[{t["mapa"]} L{r["linha"]}]'
    return '', ''


def plantuml(inv, cid, titulo, ator, eventos, raiz, mensagem_inicial, job=None):
    part, ordem = {}, []

    def p(chave, decl):
        if chave not in part:
            part[chave] = decl
            ordem.append(chave)
        return alias(chave)

    linhas = []
    a_ator = p('ATOR', f'actor "{ator}" as ATOR')
    if job:
        a_job = p('JOB_' + job, f'participant "{job}\\n(job JCL)" as {alias("JOB_" + job)}')
        linhas.append(f'{a_ator} -> {a_job} : dispara')
    for prof, obj, linha, tipo, alvo, det in eventos:
        m = inv.codigo.get(obj)
        rot = f'{m.get("tecnologia")} {m.get("tipo", "")}' if m else ('utilitário' if obj in UTILITARIOS else 'sem fonte')
        a_obj = p(obj, f'participant "{obj}\\n({rot})" as {alias(obj)}')
        ref = f'[{obj} L{linha}]' if linha else ''
        if tipo == 'inicio':
            origem = a_job if job else a_ator
            linhas.append(f'{origem} -> {a_obj} : {alvo} {ref}'.rstrip())
        elif tipo == 'tela':
            a = p('MAPA_' + alvo, f'boundary "{alvo}\\n(tela)" as {alias("MAPA_" + alvo)}')
            linhas.append(f'{a_obj} -> {a} : {det or "INPUT"} {ref}')
            linhas.append(f'{a_ator} -> {a} : informa dados')
            if obj == raiz and mensagem_inicial and tipo == 'tela':
                linhas.append(f'{a} --> {a_obj} : {mensagem_inicial}')
                mensagem_inicial = None
        elif tipo == 'chamada':
            if alvo in inv.codigo:
                mt = inv.codigo[alvo]
                a = p(alvo, f'participant "{alvo}\\n({mt.get("tecnologia")} {mt.get("tipo", "")})" as {alias(alvo)}')
            elif det == 'CALL MQ' or MQ.match(alvo):
                a = p('MQ', 'queue "MQ\\n(sistema externo?)" as MQ')
            else:
                a = p('EXT_' + alvo, f'participant "{alvo}\\n(sem fonte)" as {alias("EXT_" + alvo)} #lightgray')
            linhas.append(f'{a_obj} -> {a} : {det} {ref}')
        elif tipo == 'retorno':
            linhas.append(f'{alias(obj)} --> {alias(alvo)} : retorno')
        elif tipo == 'dados':
            nome = alvo[4:] + '\\n(DDM)' if alvo.startswith('DDM:') else (alvo[5:] + '\\n(VSAM)' if alvo.startswith('VSAM:') else alvo + '\\n(Db2)')
            a = p('DB_' + alvo, f'database "{nome}" as {alias("DB_" + alvo)}')
            linhas.append(f'{a_obj} -> {a} : {det} {ref}')
        elif tipo == 'arquivo':
            a = p('ARQ_' + alvo, f'collections "{alvo}\\n(arquivo)" as {alias("ARQ_" + alvo)}')
            linhas.append(f'{a_obj} -> {a} : {det} {ref}')
        elif tipo == 'marco':
            linhas.append(f'note right of {a_obj} : {alvo} {ref}')
        elif tipo == 'nota':
            linhas.append(f'note over {a_obj} : {alvo}')
        elif tipo == 'externo':
            a = p('EXT_' + alvo, f'participant "{alvo}\\n(externo)" as {alias("EXT_" + alvo)} #lightgray')
            linhas.append(f'{a_obj} -> {a} : {det} {ref}')
        elif tipo == 'dataset':
            a = p('DS_' + alvo, f'collections "{alvo}\\n(dataset)" as {alias("DS_" + alvo)}')
            linhas.append(f'{a_obj} -> {a} : {det} {ref}'.rstrip())
    return '\n'.join(['@startuml', f'title {cid} {titulo} (esqueleto gerado: renomeie, complete e corrija)',
                      'autonumber'] + [part[k] for k in ordem] + linhas + ['@enduml'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inventario')
    ap.add_argument('--profundidade', type=int, default=6)
    a = ap.parse_args()
    inv = Inventario(a.inventario)
    inv.max_prof = a.profundidade
    out = a.inventario

    # ---- ids estáveis
    ids_antigos = {}
    cp = os.path.join(out, 'candidatos-casos-uso.csv')
    if os.path.exists(cp):
        for row in csv.DictReader(open(cp, encoding='utf-8'), delimiter=SEP):
            ids_antigos[row['chave']] = row['id']
    proximo = [max([int(v[2:]) for v in ids_antigos.values()] or [0]) + 1]

    def novo_id(chave):
        if chave not in ids_antigos:
            ids_antigos[chave] = f'C-{proximo[0]:03d}'
            proximo[0] += 1
        return ids_antigos[chave]

    candidatos = []   # dict: id, chave, tipo, gatilho, rotulo, entrada, eventos, ator, raiz, msg, job

    # ---- menus Natural
    menus = {}
    for mod, m in inv.codigo.items():
        decs = [d for d in m.get('decisoes', []) if any(r['destinos'] for r in d['ramos'])]
        if m.get('telas') and decs:
            menus[mod] = decs
    alvos_de_menu = {dst for ds in menus.values() for d in ds for r in d['ramos'] for dst in r['destinos']}
    chamados = {c['alvo'] for m in inv.codigo.values() for c in m.get('chamadas', [])}
    arvore = []

    def descer(menu, nivel, vistos):
        for d in menus[menu]:
            ramos = d['ramos']
            for k, r in enumerate(ramos):
                rot, ref = rotulo_menu(inv, menu, r['valor'])
                fim = ramos[k + 1]['linha'] - 1 if k + 1 < len(ramos) else d.get('fim')
                arvore.append(('  ' * nivel) + f'- **{menu}** opção `{r["valor"]}`' + (f' "{rot}" {ref}' if rot else '')
                              + f' [{menu} L{r["linha"]}] → ' + (', '.join(r['destinos']) or '(sem chamada)'))
                if not r['destinos']:
                    continue
                if all(x in menus for x in r['destinos']):
                    for x in r['destinos']:
                        if x not in vistos:
                            descer(x, nivel + 1, vistos | {x})
                    continue
                cid = novo_id(f'MENU:{menu}:{r["valor"]}')
                tela_ini = [e for e in inv.eventos(menu) if e[1] == 'tela' and e[0] < d['linha']]
                evs = [(0, menu, e[0], e[1], e[2], e[3]) for e in tela_ini[-1:]]
                evs += inv.expandir(menu, 0, [menu], r['linha'], fim)
                candidatos.append({'id': cid, 'chave': f'MENU:{menu}:{r["valor"]}', 'tipo': 'opcao-menu',
                                   'gatilho': f'menu {menu} opção {r["valor"]}', 'rotulo': rot,
                                   'entrada': ', '.join(r['destinos']), 'eventos': evs, 'ator': 'Usuário',
                                   'raiz': menu, 'msg': f'opção {r["valor"]}' + (f' ({rot})' if rot else '')})
    raizes = [mm for mm in menus if mm not in alvos_de_menu and mm not in chamados] or list(menus)
    for mm in sorted(raizes):
        arvore.append(f'\n### Menu {mm}\n')
        descer(mm, 0, {mm})

    # ---- online fora de menu (Natural com INPUT, COBOL CICS com mapa)
    alcancados_menu = set(menus)
    for c in candidatos:
        alcancados_menu |= {e[1] for e in c['eventos']}
    for mod, m in sorted(inv.codigo.items()):
        if mod in alcancados_menu or mod in chamados:
            continue
        tem_tela = bool(m.get('telas')) or any(c['comando'] in ('RECEIVE', 'SEND') for c in m.get('cics', []))
        if not tem_tela:
            continue
        transid = next((c['alvo'][8:] for c in m.get('cics', []) if c['alvo'].startswith('TRANSID=')), '')
        tipo = 'transacao' if m.get('cics') else 'programa-online'
        cid = novo_id(f'ONLINE:{mod}')
        evs = [(0, mod, None, 'inicio', 'inicia' + (f' (TRANSID {transid})' if transid else ''), '')]
        evs += inv.expandir(mod, 0, [mod])
        candidatos.append({'id': cid, 'chave': f'ONLINE:{mod}', 'tipo': tipo,
                           'gatilho': (f'transação {transid}' if transid else f'programa {mod}'), 'rotulo': '',
                           'entrada': mod, 'eventos': evs, 'ator': 'Usuário', 'raiz': mod, 'msg': None})

    # ---- jobs
    for j in inv.jobs['jobs']:
        progs = [pr for st in j['steps'] for pr in st['programas']]
        if not progs:
            continue
        cid = novo_id(f'JOB:{j["job"]}')
        evs = []
        for st in j['steps']:
            for pr in st['programas']:
                nome = pr if pr in inv.codigo else pr
                evs.append((0, nome, None, 'inicio', f'{st["step"]} EXEC {st["pgm"]}' + (' (utilitário)' if st['utilitario'] else ''), ''))
                usados = set()
                dsn_de = {d['dd']: d['dsn'] for d in st['dds'] if d['dsn']}
                if pr in inv.codigo:
                    for e in inv.expandir(pr, 0, [pr]):
                        if e[3] == 'arquivo' and e[1] == pr and e[4] in dsn_de:
                            usados.add(e[4])
                            e = (e[0], e[1], e[2], 'dataset', dsn_de[e[4]], f'{e[5]} (DD {e[4]}) [{e[1]} L{e[2]}]')
                            e = (e[0], e[1], None, e[3], e[4], e[5])
                        evs.append(e)
                for d in st['dds']:
                    if d['dd'] in usados:
                        continue
                    if d['dsn'] and not d['dsn'].startswith('&&'):
                        acao = 'grava' if d['disp'] in ('NEW', 'MOD') else ('lê/regrava' if d['disp'] == 'OLD' else 'lê')
                        evs.append((0, nome, None, 'dataset', d['dsn'], f'{acao} (DD {d["dd"]}) [{j["job"]} L{d["linha"]}]'))
        candidatos.append({'id': cid, 'chave': f'JOB:{j["job"]}', 'tipo': 'job', 'gatilho': f'job {j["job"]}',
                           'rotulo': '', 'entrada': ', '.join(progs), 'eventos': evs, 'ator': 'Agendador',
                           'raiz': progs[0], 'msg': None, 'job': j['job']})

    # ---- integrações
    integ = []
    for dsn, d in sorted(inv.jobs.get('datasets', {}).items()):
        if d['lido_por'] and not d['gravado_por']:
            integ.append(('entrada?', 'arquivo', dsn, '; '.join(d['lido_por']), 'lido nos JCLs, gravado fora deles'))
        if d['gravado_por'] and not d['lido_por']:
            integ.append(('saída?', 'arquivo', dsn, '; '.join(d['gravado_por']), 'gravado nos JCLs, lido fora deles'))
    for j in inv.jobs['jobs']:
        for st in j['steps']:
            if st['pgm'] in TRANSFERENCIA:
                integ.append(('?', 'transferência (FTP/NDM)', st['pgm'], f'{j["job"]}.{st["step"]}', 'ver SYSIN do step'))
    for mod, m in sorted(inv.codigo.items()):
        for c in m.get('chamadas', []):
            t = inv.tipo_chamada(c)
            if t == 'CALL MQ':
                d = 'saída' if 'PUT' in c['alvo'] else ('entrada' if 'GET' in c['alvo'] else '?')
                integ.append((d, 'MQ', c['alvo'], f'{mod} L{c["linha"]}', ''))
            elif t in ('LINK', 'XCTL', 'CALL', 'CALL externo') and c['alvo'] not in inv.codigo \
                    and c['alvo'] not in UTILITARIOS:
                integ.append(('?', f'{t} sem fonte', c['alvo'], f'{mod} L{c["linha"]}',
                              'programa de outro sistema ou biblioteca não recebida'))
        for c in m.get('cics', []):
            if c['comando'] in ('WEB', 'INVOKE'):
                integ.append(('?', 'web service (CICS)', c['alvo'] or c['comando'], f'{mod} L{c["linha"]}', ''))
    linhas_int = [[f'I-{k:03d}', *x] for k, x in enumerate(integ, 1)]
    escrever_csv(os.path.join(out, 'candidatos-integracoes.csv'),
                 ['id', 'direcao', 'meio', 'identificador', 'onde', 'observacao'], linhas_int)

    # ---- cadeias
    pasta = os.path.join(out, 'cadeias')
    os.makedirs(pasta, exist_ok=True)
    for x in os.listdir(pasta):
        os.remove(os.path.join(pasta, x))
    linhas_csv = []
    for c in sorted(candidatos, key=lambda c: c['id']):
        objs = sorted({e[1] for e in c['eventos']})
        grava = sorted({e[4] for e in c['eventos'] if e[3] == 'dados' and e[5][:1] in 'CUD'})
        le = sorted({e[4] for e in c['eventos'] if e[3] == 'dados' and e[5][:1] == 'R'})
        ints = sorted({li[0] for li in linhas_int for o in objs if li[4].startswith(o + ' ') or o in li[4]})
        arvore_txt = []
        for prof, obj, linha, tipo, alvo, det in c['eventos']:
            if tipo == 'chamada':
                arvore_txt.append(f'{"  " * prof}- {obj} → **{alvo}** ({det}) [{obj} L{linha}]')
        tab = [(k, '  ' * prof + obj, f'L{linha}' if linha else '', tipo, alvo, det)
               for k, (prof, obj, linha, tipo, alvo, det) in enumerate(c['eventos'], 1) if tipo != 'retorno']
        puml = plantuml(inv, c['id'], c['rotulo'] or c['gatilho'], c['ator'], c['eventos'], c['raiz'], c['msg'], c.get('job'))
        open(os.path.join(pasta, c['id'] + '.md'), 'w', encoding='utf-8').write(''.join([
            f'# Cadeia {c["id"]}: {c["gatilho"]}' + (f' "{c["rotulo"]}"' if c['rotulo'] else '') + '\n\n',
            '> Gerado por `montar_candidatos.py`. Não edite à mão. Ordem aproximada: por linha dentro de cada objeto, '
            'descendo em cada chamada. Desvios (IF, DECIDE) não são resolvidos: todos os eventos aparecem.\n\n',
            f'- Tipo: {c["tipo"]} · ator provável: {c["ator"]} · entrada: {c["entrada"]}\n',
            f'- Objetos alcançados: {", ".join(objs)}\n',
            f'- Grava: {", ".join(grava) or "nada"} · Lê: {", ".join(le) or "nada"}\n',
            f'- Integrações candidatas: {", ".join(ints) or "nenhuma"}\n\n',
            '## Chamadas\n\n', ('\n'.join(arvore_txt) or '_Nenhuma._') + '\n\n',
            '## Eventos\n\n', tabela_md(['#', 'Objeto', 'Linha', 'Evento', 'Alvo', 'Detalhe'], tab),
            '\n## Esqueleto do diagrama de sequência\n\n```plantuml\n', puml, '\n```\n']))
        linhas_csv.append([c['id'], c['chave'], c['tipo'], c['gatilho'], c['rotulo'], c['entrada'], ', '.join(objs),
                           ', '.join(grava), ', '.join(le), ', '.join(ints), f'cadeias/{c["id"]}.md'])
    escrever_csv(cp, ['id', 'chave', 'tipo', 'gatilho', 'rotulo', 'objetos_entrada', 'objetos_alcancados',
                      'tabelas_gravadas', 'tabelas_lidas', 'integracoes', 'cadeia'], linhas_csv)

    alcancados = {e[1] for c in candidatos for e in c['eventos']} | {e[4] for c in candidatos for e in c['eventos']}
    orfaos = sorted(m for m in inv.codigo if m not in alcancados)
    open(os.path.join(out, 'mapa-menus.md'), 'w', encoding='utf-8').write(
        '# Mapa de menus\n\n> Gerado por `montar_candidatos.py`. Rótulo = texto do mapa que começa com o valor da opção '
        '(melhor esforço).\n' + ('\n'.join(arvore) if arvore else '\n_Nenhum menu encontrado (programa com tela e DECIDE '
                                                                    'que chama outros objetos)._') + '\n')
    por_tec = {}
    for m in inv.metas.values():
        por_tec.setdefault(m.get('tecnologia', '?'), []).append(m.get('tipo', '?'))
    open(os.path.join(out, 'visao-mecanica.md'), 'w', encoding='utf-8').write(''.join([
        '# Visão mecânica do legado\n\n> Gerado por `montar_candidatos.py`. Insumo de `/visao-geral-as-is`.\n\n',
        '## Tecnologias e objetos\n',
        tabela_md(['Tecnologia', 'Objetos', 'Tipos'],
                  [(t, len(v), ', '.join(f'{x}: {v.count(x)}' for x in sorted(set(v)))) for t, v in sorted(por_tec.items())]),
        '\n## Candidatos a caso de uso\n',
        tabela_md(['Tipo', 'Quantidade'], [(t, sum(1 for c in candidatos if c['tipo'] == t))
                                           for t in sorted({c['tipo'] for c in candidatos})]),
        f'\nIntegrações candidatas: {len(linhas_int)}.\n',
        '\n## Objetos com código não alcançados por nenhum candidato\n',
        'Chamados dinamicamente, código morto, ou ponto de entrada que o script não reconheceu.\n\n',
        (', '.join(orfaos) or '_Nenhum._') + '\n']))
    print(f'{len(candidatos)} candidatos a caso de uso, {len(linhas_int)} integrações candidatas, '
          f'{len(orfaos)} objeto(s) não alcançado(s). Saída em {out}')


if __name__ == '__main__':
    main()
