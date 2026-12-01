"""Prepara agregáveis PMLLLBE, preservando somente categorias sem identificadores pessoais.
Não usa serviços externos; não substitui as bases já publicadas.
"""
import csv
import hashlib
import io
import json
import re
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path('/mnt/data')
OUT = ROOT / 'pmlllbe_work'
DADOS = OUT / 'data'
DADOS.mkdir(parents=True, exist_ok=True)
SOURCES = {
    'autores': ROOT / 'Cópia de Formulário sem título.csv.zip',
    'acoes': ROOT / 'Formulário sem título.csv (2).zip',
    'mapeamento': ROOT / 'Mapeamento Plano Municipal do Livro, Leitura, Literaturas, Bibliotecas e Escrita - Ourinhos_SP.csv.zip',
    'bibliotecas': ROOT / 'Coleta de informações para o PMLLLBE - Plano Municipal do Livro, Leitura, Literatura, Bibliotecas e Escrita de Ourinhos.csv.zip',
    'escolas_antigo': ROOT / 'Formulário sem título.csv (1).zip',
    'agentes_antigo': ROOT / 'Formulário sem título.csv.zip',
    'escolas_copia': ROOT / 'Formulário sem título.csv (4).zip',
    'agentes_copia': ROOT / 'Formulário sem título.csv (3).zip',
}


def origem(key):
    with zipfile.ZipFile(SOURCES[key]) as archive:
        names = [n for n in archive.namelist() if n.lower().endswith('.csv')]
        assert len(names) == 1, key
        raw = archive.read(names[0])
    result = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    assert len(set(map(len, result))) == 1, (key, list(map(len, result)))
    return raw, result[0], result[1:]


def txt(value, maxlen=170):
    value = re.sub(r'\s+', ' ', str(value or '')).strip()
    return value[:maxlen]


def normal(text):
    value = unicodedata.normalize('NFKD', str(text or '')).lower()
    value = ''.join(c for c in value if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', ' ', value).strip()


def codigo(source, row):
    value = source + '\u241f' + row[0] + '\u241f' + row[1]
    return hashlib.sha256(value.encode()).hexdigest()[:12]


def safe_group(s, idx):
    x = txt(s, 90)
    if not x or re.search(r'\b(?:\(?14\)?\s*9\d{4}|@|https?://)\b', x, re.I):
        return f'Iniciativa {idx:02d}'
    return x


def to_count(value):
    v = normal(value)
    # campos com faixa, limiar ou estimativa não são números exatos.
    if re.search(r'\b(?:mais|menos|ate|aproximad|cerca|entre|media)\b', v):
        return ''
    m = re.fullmatch(r'\s*([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+)\s*(?:livros|volumes|exemplares)?\s*', str(value).strip(), re.I)
    return str(int(m.group(1).replace('.', ''))) if m else ''


def score(v):
    s=str(v).strip()
    return s if s.isdigit() and 1 <= int(s) <= 10 else ''


def write_csv(name, rows):
    assert rows
    keys = list(rows[0]); assert all(list(row)==keys for row in rows)
    p = DADOS / name
    with p.open('w', encoding='utf-8-sig', newline='') as file:
        w=csv.DictWriter(file,fieldnames=keys, lineterminator='\n')
        w.writeheader();w.writerows(rows)
    return str(p)


raw, _, autores_rows=origem('autores')
desafios=['financeiro','espaco','aquisicao_livros','equipamentos','formacao','divulgacao','participacao','acessibilidade','captacao','parcerias']
avaliacoes=['acesso_livro','incentivo_leitura','programacao_literaria','autores_locais','mediadores','bibliotecas','acessibilidade_cultural','politicas_publicas']
autores=[]
for i,r in enumerate(autores_rows,1):
    # O formulário associa perfil, CNPJ, produção e eventualmente temas sensíveis ao respondente.
    # Não publicar o nome de pessoas naturais; conservar nomes institucionais inequivocamente coletivos.
    tipo=txt(r[11],80)
    candidato=txt(r[1],90)
    entidade=candidato if (normal(tipo) in {'empresa','politica publica'} and candidato and (len(candidato.split()) <= 2 or any(k in normal(candidato) for k in ['caps','instituto','grupo','coletivo','editora','centro','associacao','biblioteca','municipal','empresa']))) else ''
    obj={
        'id':'AUT-'+codigo('autores',r),
        'identificacao':entidade or f'Participante {i:02d}',
        'natureza':tipo,
        'bairro_regiao':txt(r[8],90),
        'cnpj':txt(r[10],20),
        'tempo_atividade':txt(r[12],80),
        'tema_producao':txt(r[13],220),
        'publicos_atendidos':txt(r[14],200),
        'alcance_publico':txt(r[15],80),
        'frequencia':txt(r[16],80),
        'acoes_inclusao':txt(r[17],180),
        'recursos_acessibilidade':txt(r[18],180),
        'recursos_producao':txt(r[19],180),
        'acervo':txt(r[20],70),
        'fomento_anterior':txt(r[21],160),
        **{f'desafio_{k}':txt(r[22+j],55) for j,k in enumerate(desafios)},
        **{f'avaliacao_{k}':txt(r[32+j],60) for j,k in enumerate(avaliacoes)},
        'eixos_prioritarios':txt(r[40],240),
        'continuar_plano':txt(r[41],15),
        'integrar_forum':txt(r[42],15)
    }
    autores.append(obj)


def make_action(r, source, i):
    shift = 0 if source == 'acoes' else 2
    i4 = (4 if source == 'acoes' else 6)
    natureza_i=(5 if source == 'acoes' else 7)
    name_i=(6 if source == 'acoes' else 8)
    ano_i=(7 if source == 'acoes' else 9)
    cidade_i=(8 if source == 'acoes' else 10)
    fixo_i=(9 if source == 'acoes' else 11)
    audiencia_i=(12 if source == 'acoes' else 14)
    faixa_i=(13 if source == 'acoes' else 15)
    perfil_i=(14 if source == 'acoes' else 16)
    free_i=(15 if source == 'acoes' else 17)
    open_i=(16 if source == 'acoes' else 18)
    period_i=(18 if source == 'acoes' else 20)
    dur_i=(19 if source == 'acoes' else 21)
    form_i=(20 if source == 'acoes' else 22)
    mediacao_i=(21 if source == 'acoes' else 23)
    ferramentas_i=(23 if source == 'acoes' else 25)
    nota_i=(24 if source == 'acoes' else 26)
    dificuldade_i=(25 if source == 'acoes' else 27)
    politica_i=(28 if source == 'acoes' else 30)
    fomento_i=(29 if source == 'acoes' else 31)
    nome=safe_group(r[name_i],i)
    return {
        'id':'ALI-'+codigo(source,r),
        'origem':'Ações literárias' if source=='acoes' else 'Mapeamento complementar',
        'nome_acao':nome,
        'nome_chave':normal(nome),
        'natureza':txt(r[natureza_i],110),
        'ano_criacao':txt(r[ano_i],18),
        'cidade_atuacao':txt(r[cidade_i],80),
        'organizadores':txt(r[i4],20),
        'espaco_fixo':txt(r[fixo_i],30),
        'publico_medio':txt(r[audiencia_i],100),
        'faixa_etaria_publico':txt(r[faixa_i],160),
        'perfil_publico':txt(r[perfil_i],260),
        'gratuitas':txt(r[free_i],110),
        'abertas':txt(r[open_i],140),
        'periodicidade':txt(r[period_i],90),
        'duracao':txt(r[dur_i],85),
        'formato':txt(r[form_i],45),
        'mediacao':txt(r[mediacao_i],20),
        'ferramentas':txt(r[ferramentas_i],160),
        'nota_acesso_livros':score(r[nota_i]),
        'nota_dificuldade':score(r[dificuldade_i]),
        'politica_publica':txt(r[politica_i],160),
        'recebeu_recursos':txt(r[fomento_i],180),
    }

_,_,acoes_raw=origem('acoes'); _,_,map_raw=origem('mapeamento')
acoes=[make_action(r,'acoes',i) for i,r in enumerate(acoes_raw,1)]+[
    make_action(r,'mapeamento',i+len(acoes_raw)) for i,r in enumerate(map_raw,1)
]

_,_,bibliotecas_raw=origem('bibliotecas')
bibliotecas=[]
for i,r in enumerate(bibliotecas_raw,1):
    nome=txt(r[2],120)
    tipo=normal(nome)
    categoria = (
        'Biblioteca pública municipal' if any(x in tipo for x in ['biblioteca municipal','biblioteca do ceu','biblioteca clarice']) else
        'Instituição de ensino superior' if any(x in tipo for x in ['universidade','unesp','faculdade','unifio','fatec']) else
        'Instituição de educação básica' if any(x in tipo for x in ['colegio','escola','etec']) else
        'Equipamento comunitário/cultural'
    )
    bibliotecas.append({
        'id':'BIB-'+codigo('bibliotecas',r),
        'instituicao':nome,
        'categoria_espaco':categoria,
        'tipo_equipamento':txt(r[5],65),
        'bibliotecario':txt(r[6],30),
        'acesso_publico':txt(r[8],90),
        'emprestimos_mensais_texto':txt(r[9],100),
        'emprestimos_mensais_num':to_count(r[9]),
        'promocao_leitura':txt(r[10],12),
        'acervo_texto':txt(r[12],100),
        'acervo_num':to_count(r[12]),
        'renovacao':txt(r[13],110),
        'proporcao_fisico_virtual':txt(r[14],110),
        'diversidade_acervo':txt(r[15],200),
        'frequencia_emprestimos':txt(r[16],130),
        'infraestrutura':txt(r[17],250),
    })

files=[write_csv('pml_autores.csv',autores),write_csv('pml_acoes_literarias.csv',acoes),write_csv('pml_bibliotecas.csv',bibliotecas)]
assert len(autores)==22 and len(acoes)==13 and len(bibliotecas)==14
hashes={k:hashlib.sha256(origem(k)[0]).hexdigest() for k in SOURCES}
assert hashes['escolas_antigo']==hashes['escolas_copia'] and hashes['agentes_antigo']==hashes['agentes_copia']
manifest = {
    'versao':'2026-12-01',
    'descricao':'Integração incremental de questionários PMLLLBE de Ourinhos; sem reimportar cópias idênticas.',
    'fontes':[
        {'nome':'escolas_originais','respostas':31,'status':'mantida sem alteração','sha256':hashes['escolas_antigo']},
        {'nome':'iniciativas_culturais_originais','respostas':7,'status':'mantida sem alteração','sha256':hashes['agentes_antigo']},
        {'nome':'autores_produtores','respostas':22,'status':'nova','sha256':hashes['autores']},
        {'nome':'acoes_literarias','respostas':11,'status':'nova','sha256':hashes['acoes']},
        {'nome':'mapeamento_complementar','respostas':2,'status':'nova','sha256':hashes['mapeamento']},
        {'nome':'bibliotecas_pml','respostas':14,'status':'nova','sha256':hashes['bibliotecas']},
    ],
    'duplicatas_de_arquivo_ignoradas':[
        {'arquivo':'Formulário sem título.csv (3).zip','igual_a':'Formulário sem título.csv.zip','sha256':hashes['agentes_copia']},
        {'arquivo':'Formulário sem título.csv (4).zip','igual_a':'Formulário sem título.csv (1).zip','sha256':hashes['escolas_copia']},
    ],
    'contagens': {'formulario_respostas_total':87,'escolas_respostas':31,'iniciativas_respostas':7,'autores_respostas':22,'acoes_respostas':13,'bibliotecas_respostas':14},
    'sem_merge_entre_formularios':True,
    'observacoes':[
        'Respostas não representam estabelecimentos ou pessoas únicos entre questionários.',
        'Ações literárias possuem nome Entre Livros em duas respostas com informações diferentes; preservar ambas e indicar duplicidade possível.',
        'Biblioteca Tristão de Athayde e Bordado e Prosa são nomes potencialmente correlacionáveis a iniciativas culturais originais; correspondência precisa de validação, sem somar como novas instituições distintas.',
        'Nomes e contatos dos responsáveis não são publicados. Respostas individuais de autodeclaração racial/gênero são omitidas.',
        'Sem coordenadas verificadas nos novos questionários: georreferenciar novas instituições apenas com referência autorizada.',
        'Dados publicados são respostas auto-declaradas e não constituem censo municipal.'
    ]
}
(DADOS/'manifesto_integracao.json').write_text(json.dumps(manifest, ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

print('Arquivos:')
for file in files + [str(DADOS/'manifesto_integracao.json')]:print(file,Path(file).stat().st_size)
print('Indicadores:')
print(' autores fomento forum',sum(x['integrar_forum'].lower()=='sim' for x in autores))
print('acoes gratuitas:',sum('sim' in normal(x['gratuitas']) for x in acoes))
print('acoes abertas:',sum('sim' in normal(x['abertas']) for x in acoes))
print('acoes com mediacao:',sum(normal(x['mediacao'])=='sim' for x in acoes))
print('bibliotecas publico geral:',sum(normal(x['acesso_publico'])=='publico em geral' for x in bibliotecas))
print('bibliotecas tecnico:',sum(normal(x['bibliotecario'])=='sim' for x in bibliotecas))
print('autores tipo PF:',sum(normal(x['natureza'])=='pessoa fisica' for x in autores))
