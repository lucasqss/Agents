#!/usr/bin/env python3
"""Confere a especificação do as-is (subfase 1.7), sem LLM.

Uso:
    python3 conferir_especificacoes.py <pasta-legado> <pasta-inventario> <pasta-1.7>
        [--regras CAMINHO] [--plantuml plantuml.jar]

<pasta-1.7> é entregaveis/fase-1-analise-legado/1.7-especificacao-as-is, com:
  catalogo-casos-uso.csv, catalogo-integracoes.csv, casos-uso/UC-nn-*.md, ciclo-vida/*.md,
  visao-geral-as-is.md (opcional).
--regras: padrão ../1.5-regras/catalogo-regras.csv a partir da pasta 1.7.

Confere:
  - toda citação [OBJETO Lnnn] ou [OBJETO Lnnn-mmm] aponta para um objeto extraído e para linhas
    que existem no fonte; o trecho entre crases na mesma linha aparece nas linhas citadas;
  - o fonte não mudou depois da extração (hash do meta.json);
  - RN-nnn existe no catálogo de regras; UC-nn existe no catálogo de casos de uso;
    INT-nnn existe no catálogo de integrações; C-nnn e I-nnn existem nos candidatos;
  - todo candidato C-nnn está na coluna "candidatos" de algum caso de uso (o descartado também,
    com status "descartado" e o motivo em "observacao"); o mesmo para I-nnn e as integrações;
  - todo caso de uso não descartado tem o arquivo casos-uso/UC-nn-*.md, com o título "# UC-nn";
  - os títulos obrigatórios do modelo estão presentes; cada passo numerado do fluxo principal
    cita objeto e linha, ou diz que é fora do sistema;
  - blocos @startuml/@enduml balanceados; com --plantuml, a sintaxe de cada bloco (java -jar);
  - não sobrou texto do modelo (NOME DO CASO DE USO, OBJETO Lnnn, UC-nn, RN-nnn...).

Atualiza a coluna status dos catálogos (rascunho/conferido/refazer -> conferido ou refazer;
validado e descartado ficam como estão) e grava conferencia-especificacoes.md na pasta 1.7.
"""
import argparse
import csv
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'cobol-jcl-analise', 'scripts'))
from extrair_cobol import Fonte, SEP  # noqa: E402
from conferir_fichas import norm, contem, CRASE  # noqa: E402

CIT = re.compile(r'\[([A-Z0-9#@$][A-Z0-9#@$_.-]*)\s+L(\d+)(?:\s*-\s*L?(\d+))?\]')
IDS = {
    'RN': re.compile(r'\bRN-(\d{3,})\b'),
    'UC': re.compile(r'\bUC-(\d{2,})\b'),
    'INT': re.compile(r'\bINT-(\d{3,})\b'),
    'C': re.compile(r'(?<![A-Z0-9-])C-(\d{3,})\b'),
    'I': re.compile(r'(?<![A-Z0-9-])I-(\d{3,})\b'),
}
SOBRAS = ('NOME DO CASO DE USO', 'NOME-DA-ENTIDADE', 'OBJETO Lnnn', 'UC-nn', 'RN-nnn', 'INT-nnn',
          'C-nnn', 'COMO PREENCHER')
TITULOS_UC = ['Identificação', 'Objetivo', 'Pré-condições', 'Pós-condições', 'Fluxo principal',
              'Fluxos alternativos', 'Fluxos de exceção', 'Regras de negócio', 'Dados', 'Integrações',
              'Diagrama de sequência', 'Perguntas abertas', 'Rastreabilidade']
TITULOS_CV = ['Onde o estado fica', 'Estados', 'Transições', 'Diagrama de estados', 'Perguntas abertas']
FORA = re.compile(r'fora do sistema|event storming|manual', re.I)
STATUS_AUTO = ('', 'rascunho', 'conferido', 'refazer')


def col(cab, prefixo):
    for c in cab:
        if c.split('(')[0].strip() == prefixo:
            return c
    return None


def ler_csv(caminho):
    if not os.path.exists(caminho):
        return None, []
    with open(caminho, encoding='utf-8') as f:
        r = csv.DictReader(f, delimiter=SEP)
        return r.fieldnames, list(r)


def gravar_csv(caminho, cab, linhas):
    with open(caminho, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cab, delimiter=SEP, lineterminator='\n')
        w.writeheader()
        w.writerows(linhas)


def ids_csv(caminho):
    cab, linhas = ler_csv(caminho)
    if cab is None:
        return None
    c = col(cab, 'id')
    return {l[c].strip() for l in linhas if l.get(c)}


class Fontes:
    """Fontes do legado por objeto, a partir de extracao/<OBJ>/meta.json."""

    def __init__(self, legado, inv):
        self.legado, self.inv, self.cache = legado, inv, {}

    def get(self, obj):
        if obj in self.cache:
            return self.cache[obj]
        meta_p = os.path.join(self.inv, 'extracao', obj, 'meta.json')
        r = None
        if os.path.exists(meta_p):
            meta = json.load(open(meta_p, encoding='utf-8'))
            caminho = os.path.join(self.legado, meta['fonte'])
            if os.path.exists(caminho):
                f = Fonte(caminho, meta.get('formato'))
                r = (f, f.hash == meta.get('hash'))
            else:
                r = ('sem-fonte', False)
        self.cache[obj] = r
        return r

    def objetos(self):
        return {os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(self.inv, 'extracao', '*', 'meta.json'))}


def sem_comentarios(texto):
    return re.sub(r'<!--.*?-->', '', texto, flags=re.S)


def conferir_doc(caminho, fontes, conhecidos, titulos, eh_uc, jar):
    erros, avisos, citados = [], [], {k: set() for k in IDS}
    texto = sem_comentarios(open(caminho, encoding='utf-8').read())
    linhas = texto.split('\n')
    presentes = {l[3:].strip().lower() for l in linhas if l.startswith('## ')}
    for t in titulos:
        if t.lower() not in presentes:
            erros.append(f'falta o título "## {t}"')
    for s in SOBRAS:
        if re.search(r'(?<![A-Za-z0-9-])' + re.escape(s) + r'(?![A-Za-z0-9])', texto):
            erros.append(f'texto do modelo não substituído ({s})')
    secao, dentro_uml, abertos, blocos, atual = '', False, 0, [], []
    for k, l in enumerate(linhas, 1):
        ref = f'linha {k}'
        if l.startswith('## '):
            secao = l[3:].strip().lower()
        s = l.strip()
        if s.startswith('@startuml'):
            if dentro_uml:
                erros.append(f'{ref}: @startuml dentro de outro bloco')
            dentro_uml, abertos, atual = True, abertos + 1, [l]
            continue
        if s.startswith('@enduml'):
            if not dentro_uml:
                erros.append(f'{ref}: @enduml sem @startuml')
            else:
                atual.append(l)
                blocos.append('\n'.join(atual))
            dentro_uml = False
            continue
        if dentro_uml:
            atual.append(l)
            if eh_uc:
                m = re.match(r'\s*participant\s+"([^"\\]+)', l)
                if m:
                    nome = m.group(1).split()[0] if m.group(1).split() else ''
                    if re.fullmatch(r'[A-Z0-9#@$-]+', nome) and fontes and nome not in fontes.objetos():
                        avisos.append(f'{ref}: participante {nome} não é objeto extraído')
        for tipo, rx in IDS.items():
            citados[tipo].update(f'{tipo}-{n}' for n in rx.findall(l))
        cits = CIT.findall(l)
        if eh_uc and secao == 'fluxo principal' and re.match(r'\s*\d+\.\s', l) and not cits and not FORA.search(l):
            erros.append(f'{ref}: passo sem [OBJETO Lnnn] nem "fora do sistema": "{s[:70]}"')
        blocos_txt = []
        for obj, a, b in cits:
            a, b = int(a), int(b or a)
            r = fontes.get(obj)
            if r is None:
                erros.append(f'{ref}: [{obj} L{a}] objeto sem extração (rode os extratores)')
                continue
            f, ok = r
            if f == 'sem-fonte':
                erros.append(f'{ref}: fonte de {obj} não encontrado em legado/')
                continue
            if not ok:
                erros.append(f'{ref}: o fonte de {obj} mudou depois da extração; rode o extrator de novo')
            if a < 1 or b > f.n() or b < a:
                erros.append(f'{ref}: [{obj} L{a}{"-" + str(b) if b != a else ""}] fora do fonte (1-{f.n()})')
                continue
            blocos_txt.append(' '.join(norm(f.visivel(i)) for i in range(a, b + 1)))
        if blocos_txt and not dentro_uml:
            for trecho in CRASE.findall(l):
                if not any(contem(bt, trecho) for bt in blocos_txt):
                    erros.append(f'{ref}: trecho `{trecho[:60]}` não está nas linhas citadas')
    if dentro_uml:
        erros.append('@startuml sem @enduml')
    if titulos and any('diagrama' in t.lower() for t in titulos) and not abertos:
        erros.append('sem diagrama PlantUML (@startuml ... @enduml)')
    for tipo, achados in citados.items():
        base = conhecidos.get(tipo)
        if base is None:
            if achados:
                erros.append(f'{tipo}: catálogo não encontrado, mas o documento cita {", ".join(sorted(achados)[:5])}')
            continue
        for x in sorted(achados - base):
            erros.append(f'{x} não existe no catálogo')
    if jar and blocos:
        erros += checar_plantuml(blocos, jar)
    return erros, avisos, citados


def checar_plantuml(blocos, jar):
    if not shutil.which('java') or not os.path.exists(jar):
        return []
    erros = []
    with tempfile.TemporaryDirectory() as d:
        for i, b in enumerate(blocos, 1):
            p = os.path.join(d, f'b{i}.puml')
            open(p, 'w', encoding='utf-8').write(b + '\n')
            r = subprocess.run(['java', '-Djava.awt.headless=true', '-jar', jar, '-checkonly', p],
                               capture_output=True, text=True)
            if r.returncode != 0:
                msg = (r.stdout + r.stderr).strip().splitlines()
                erros.append(f'PlantUML bloco {i}: sintaxe inválida ({" ".join(msg[-2:])[:150]})')
    return erros


def arquivo_uc(pasta, uc):
    achados = glob.glob(os.path.join(pasta, 'casos-uso', f'{uc}-*.md')) + glob.glob(os.path.join(pasta, 'casos-uso', f'{uc}.md'))
    return sorted(achados)[0] if achados else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('legado')
    ap.add_argument('inventario')
    ap.add_argument('pasta')
    ap.add_argument('--regras')
    ap.add_argument('--plantuml', metavar='JAR')
    a = ap.parse_args()
    pasta, inv = a.pasta, a.inventario
    regras = a.regras or os.path.join(pasta, '..', '1.5-regras', 'catalogo-regras.csv')
    p_uc, p_int = os.path.join(pasta, 'catalogo-casos-uso.csv'), os.path.join(pasta, 'catalogo-integracoes.csv')
    cab_uc, ucs = ler_csv(p_uc)
    if cab_uc is None:
        sys.exit(f'{p_uc} não encontrado: copie modelos/catalogo-casos-uso.csv para a pasta 1.7.')
    cab_int, ints = ler_csv(p_int)
    conhecidos = {
        'RN': ids_csv(regras),
        'UC': ids_csv(p_uc),
        'INT': ids_csv(p_int),
        'C': ids_csv(os.path.join(inv, 'candidatos-casos-uso.csv')),
        'I': ids_csv(os.path.join(inv, 'candidatos-integracoes.csv')),
    }
    fontes = Fontes(a.legado, inv)
    rel = ['# Conferência da especificação do as-is\n\n',
           '> Gerado por `conferir_especificacoes.py`. Item com erro volta para quem o escreveu (status "refazer").\n\n']
    geral = []

    # catálogo de casos de uso
    c_id, c_st, c_cand, c_obs = (col(cab_uc, x) for x in ('id', 'status', 'candidatos', 'observacao'))
    cobertos = set()
    resumo = {}
    com_erro = 0
    for row in ucs:
        uc = row[c_id].strip()
        st = (row.get(c_st) or '').strip()
        erros, avisos = [], []
        cands = set(re.findall(r'C-\d{3,}', row.get(c_cand) or ''))
        cobertos |= cands
        if conhecidos['C'] is not None:
            erros += [f'candidato {c} não existe em candidatos-casos-uso.csv' for c in sorted(cands - conhecidos['C'])]
        if st == 'descartado':
            if not (row.get(c_obs) or '').strip():
                erros.append('descartado sem motivo na coluna observacao')
        else:
            arq = arquivo_uc(pasta, uc)
            if not arq:
                erros.append(f'falta casos-uso/{uc}-<nome>.md')
            else:
                primeira = next((l for l in open(arq, encoding='utf-8') if l.startswith('# ')), '')
                if not primeira.startswith(f'# {uc}'):
                    erros.append(f'{os.path.basename(arq)}: o título deve começar com "# {uc}"')
                e2, av2, _ = conferir_doc(arq, fontes, conhecidos, TITULOS_UC, True, a.plantuml)
                erros += [f'{os.path.basename(arq)} {e}' for e in e2]
                avisos += [f'{os.path.basename(arq)} {e}' for e in av2]
        if st in STATUS_AUTO:
            row[c_st] = 'refazer' if erros else 'conferido'
        elif st == 'validado' and erros:
            avisos.append('validado, mas com erros: corrija e valide de novo')
        resumo[row[c_st]] = resumo.get(row[c_st], 0) + 1
        com_erro += bool(erros)
        rel.append(f'## {uc}: {row[c_st]}\n\n')
        rel.append(''.join(f'- {e}\n' for e in erros) or '- sem erros\n')
        rel.append(''.join(f'- aviso: {e}\n' for e in avisos))
        rel.append('\n')
    if conhecidos['C'] is not None:
        for c in sorted(conhecidos['C'] - cobertos):
            geral.append(f'candidato {c} sem caso de uso nem descarte no catálogo')

    # catálogo de integrações
    if cab_int is not None:
        i_id, i_st, i_cand, i_obs = (col(cab_int, x) for x in ('id', 'status', 'candidatos', 'observacao'))
        cob_i = set()
        for row in ints:
            erros = []
            cands = set(re.findall(r'I-\d{3,}', row.get(i_cand) or ''))
            cob_i |= cands
            if conhecidos['I'] is not None:
                erros += [f'candidato {c} não existe em candidatos-integracoes.csv' for c in sorted(cands - conhecidos['I'])]
            for uc in re.findall(r'UC-\d{2,}', row.get(col(cab_int, 'casos_uso')) or ''):
                if uc not in (conhecidos['UC'] or set()):
                    erros.append(f'{uc} não existe no catálogo de casos de uso')
            st = (row.get(i_st) or '').strip() if i_st else ''
            if st == 'descartado' and not (row.get(i_obs) or '').strip():
                erros.append('descartado sem motivo na coluna observacao')
            if i_st and st in STATUS_AUTO:
                row[i_st] = 'refazer' if erros else 'conferido'
            com_erro += bool(erros)
            if erros:
                rel.append(f'## {row[i_id]}: integração\n\n' + ''.join(f'- {e}\n' for e in erros) + '\n')
        if conhecidos['I'] is not None:
            for c in sorted(conhecidos['I'] - cob_i):
                geral.append(f'candidato de integração {c} sem linha no catálogo de integrações')
        gravar_csv(p_int, cab_int, ints)
    elif conhecidos['I']:
        geral.append('catalogo-integracoes.csv não encontrado')

    # ciclos de vida e visão geral
    docs = [(p, TITULOS_CV) for p in sorted(glob.glob(os.path.join(pasta, 'ciclo-vida', '*.md')))]
    vg = os.path.join(pasta, 'visao-geral-as-is.md')
    if os.path.exists(vg):
        docs.append((vg, []))
    for p, titulos in docs:
        erros, avisos, _ = conferir_doc(p, fontes, conhecidos, titulos, False, a.plantuml)
        nome = os.path.relpath(p, pasta)
        rel.append(f'## {nome}: {"refazer" if erros else "conferido"}\n\n')
        rel.append(''.join(f'- {e}\n' for e in erros) or '- sem erros\n')
        rel.append(''.join(f'- aviso: {e}\n' for e in avisos) + '\n')
        com_erro += bool(erros)
        if erros:
            resumo['documentos com erro'] = resumo.get('documentos com erro', 0) + 1

    gravar_csv(p_uc, cab_uc, ucs)
    if geral:
        rel.insert(2, '## Cobertura\n\n' + ''.join(f'- {e}\n' for e in geral) + '\n')
    open(os.path.join(pasta, 'conferencia-especificacoes.md'), 'w', encoding='utf-8').write(''.join(rel))
    print(' · '.join(f'{k}: {v}' for k, v in sorted(resumo.items())) +
          f' · cobertura: {len(geral)} pendência(s). Detalhes em {os.path.join(pasta, "conferencia-especificacoes.md")}')
    sys.exit(1 if geral or com_erro else 0)


if __name__ == '__main__':
    main()
