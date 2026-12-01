"""Ampliação do Diagnóstico Cultural — PMLLLBE de Ourinhos.

Módulo ADITIVO: conserva o painel de 31 escolas, sete iniciativas e o mapa,
sem geocodificar em tempo real, e usa somente dados de pesquisa minimizados.
"""
from pathlib import Path
import re
import unicodedata

import pandas as pd
import plotly.express as px
import streamlit as st

RAIZ = Path(__file__).resolve().parent
BASES = RAIZ / "data"
AZUL = '#0E9FA8'
CORES = ['#0E9FA8', '#F16F52', '#7B55D8', '#F2B64C', '#1688BF', '#D64E91']


def carregar_csv(nome):
    return pd.read_csv(BASES / nome, dtype=str, keep_default_na=False, encoding='utf-8-sig')


def simplificar(s):
    s = unicodedata.normalize('NFKD', str(s or '').strip()).lower()
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'\s+', ' ', s)


def positivo(value):
    return simplificar(value) == 'sim'


def count_yes(df, campo):
    return int(df[campo].map(positivo).sum())


def percentual(parte, total):
    return f'{parte / total * 100:.1f}%' if total else '—'


def chart_contagens(df, col, titulo, legenda='Respostas', limite=14):
    if df.empty or col not in df:
        st.info('Nenhuma resposta na seleção.')
        return
    c = df[col].astype(str).str.strip()
    c = c.where(c.ne(''), 'Não informado')
    agg = c.value_counts().head(limite).rename_axis('Categoria').reset_index(name=legenda)
    fig = px.bar(agg.iloc[::-1], x=legenda, y='Categoria', text=legenda,
                 orientation='h', color='Categoria', color_discrete_sequence=CORES)
    fig.update_traces(textposition='outside', cliponaxis=False)
    fig.update_layout(title=titulo, margin=dict(t=45, l=10, r=25, b=18),
                      height=max(290, 115 + len(agg)*40), showlegend=False,
                      plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',font_color='#254868')
    fig.update_yaxes(title=None)
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, use_container_width=True)


def multiescolha(df, campo, titulo, tamanho=12):
    if df.empty:
        return
    counts = (df[campo].astype(str).str.split(';').explode().astype(str).str.strip())
    counts = counts[counts.ne('')].value_counts().head(tamanho)
    if counts.empty:
        st.info('Sem respostas para este recorte.')
        return
    d=counts.rename_axis('Tema').reset_index(name='Menções').iloc[::-1]
    fig=px.bar(d,x='Menções',y='Tema',orientation='h',text='Menções',color='Tema',color_discrete_sequence=CORES)
    fig.update_layout(title=titulo,height=max(330,140+len(d)*33),margin=dict(t=45,l=0,r=30,b=20),showlegend=False,
                      plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',font_color='#254868')
    fig.update_traces(textposition='outside',cliponaxis=False)
    fig.update_yaxes(title=None)
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig,use_container_width=True)
    st.caption('Múltiplas escolhas: a soma de menções pode ultrapassar o número de respondentes.')


def graf_comparativo_por_fonte(dados, titulo):
    t = pd.DataFrame(dados)
    fig=px.bar(t, x='Indicador', y='Percentual', color='Pesquisa', barmode='group',
               text='Rótulo', color_discrete_sequence=CORES,
               hover_data=['n', 'denominador'])
    fig.update_layout(title=titulo, height=440, margin=dict(l=5,r=10,t=55,b=140),
                      legend=dict(orientation='h', yanchor='bottom', y=1.01, xanchor='left',x=0))
    fig.update_yaxes(title='% de respostas na fonte', range=[0,110])
    fig.update_xaxes(tickangle=-25,title=None)
    fig.update_traces(textposition='outside')
    st.plotly_chart(fig,use_container_width=True)


def montar_comparacoes(escolas, agentes, autores, acoes, bibliotecas):
    st.subheader('Análise integrada das seis fontes de pesquisa')
    st.info('As fontes observam públicos diferentes: escolas, organizações, pessoas produtoras, ações e bibliotecas. Não se somam respostas como se fossem pessoas ou equipamentos únicos. As porcentagens abaixo usam o denominador de cada pesquisa.')
    a,b,c,d,e=st.columns(5)
    a.metric('Respostas escolares',len(escolas))
    b.metric('Iniciativas culturais',len(agentes))
    c.metric('Produção autoral',len(autores))
    d.metric('Ações literárias',len(acoes))
    e.metric('Bibliotecas / salas',len(bibliotecas))
    st.caption('87 respostas em seis fontes (31 + 7 + 22 + 11 + 2 + 14). Há organizações presentes em mais de um questionário; não são 87 instituições distintas.')

    t1,t2=st.columns(2)
    with t1:
        st.markdown('**Oferta de espaços e atividades de leitura**')
        escolas_n=int(escolas['espaco_leitura'].isin(['Biblioteca','Sala de Leitura']).sum())
        projetos_n=int(escolas['projetos_leitura'].eq('Sim').sum())
        st.metric('Escolas com biblioteca ou sala de leitura',f'{escolas_n}/{len(escolas)}')
        st.metric('Escolas com projeto de leitura',f'{projetos_n}/{len(escolas)}')
        st.metric('Bibliotecas/salas abertas ao público geral',f'{int(bibliotecas.acesso_publico.str.contains("Publico em geral",case=False,na=False).sum())}/{len(bibliotecas)}')
    with t2:
        st.markdown('**Participação e mediação cultural**')
        st.metric('Ações literárias gratuitas',f'{int(acoes.gratuitas.str.contains("todas as atividades são gratuitas",case=False,na=False).sum())}/{len(acoes)}')
        st.metric('Ações com mediação de leitura',f'{count_yes(acoes,"mediacao")}/{len(acoes)}')
        interesse = count_yes(agentes, 'integrar_forum') + count_yes(autores,'integrar_forum')
        st.metric('Respostas favoráveis ao Fórum (2 pesquisas)',f'{interesse}/{len(agentes)+len(autores)}')

    graficos=[]
    def incluir(pesquisa, nome, n, total):
        graficos.append({'Pesquisa':pesquisa,'Indicador':nome, 'Percentual':round(100*n/total,1) if total else 0,
                         'Rótulo':f'{n}/{total}','n':n,'denominador':total})
    incluir('Escolas','Atividades de leitura',projetos_n,len(escolas))
    incluir('Bibliotecas','Atividades de leitura',count_yes(bibliotecas,'promocao_leitura'),len(bibliotecas))
    incluir('Ações literárias','Abertas ao público',int(acoes.abertas.str.contains('Sim, todas',case=False,na=False).sum()),len(acoes))
    incluir('Bibliotecas','Abertas ao público',int(bibliotecas.acesso_publico.str.contains('Publico em geral',case=False,na=False).sum()),len(bibliotecas))
    incluir('Iniciativas culturais','Interesse no Fórum',count_yes(agentes,'integrar_forum'),len(agentes))
    incluir('Produção autoral','Interesse no Fórum',count_yes(autores,'integrar_forum'),len(autores))
    graf_comparativo_por_fonte(graficos,'Indicadores selecionados — proporção dentro de cada fonte')
    st.caption('A comparação é descritiva e contextual; respostas obtidas por perguntas diferentes não medem necessariamente o mesmo conceito.')

    st.subheader('Prioridades para o Plano Municipal')
    fontes=[('Iniciativas culturais',agentes),('Produção autoral',autores)]
    freq=[]
    for nome,df in fontes:
        for texto in df.eixos_prioritarios:
            for eixo in str(texto).split(';'):
                eixo=eixo.strip()
                if eixo:freq.append({'Fonte':nome,'Eixo':eixo})
    if freq:
        df=pd.DataFrame(freq)
        tabela=df.groupby(['Eixo','Fonte']).size().reset_index(name='Menções')
        ordenacao=tabela.groupby('Eixo')['Menções'].sum().nlargest(12).index
        tabela=tabela[tabela.Eixo.isin(ordenacao)]
        fig=px.bar(tabela,x='Menções',y='Eixo',color='Fonte',barmode='group',orientation='h',
                   color_discrete_sequence=CORES)
        fig.update_layout(height=max(360,55+len(ordenacao)*39),margin=dict(t=30,l=5,r=8,b=10),legend=dict(orientation='h'))
        fig.update_yaxes(title=None)
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig,use_container_width=True)
        st.caption('N=29 respostas (7 iniciativas + 22 autores). Uma pessoa ou organização pode selecionar vários eixos e responder mais de um formulário.')

    st.subheader('Desafios comuns declarados')
    nomes=[('financeiro','Recursos financeiros','desafio_recursos_financeiros'),
           ('espaco','Espaço físico','desafio_espaco_fisico'),
           ('aquisicao_livros','Aquisição de livros','desafio_aquisicao_livros'),
           ('equipamentos','Equipamentos','desafio_equipamentos'),
           ('formacao','Formação','desafio_formacao_profissionais'),
           ('divulgacao','Divulgação','desafio_divulgacao'),
           ('participacao','Participação do público','desafio_participacao_publico'),
           ('acessibilidade','Acessibilidade','desafio_acessibilidade'),
           ('captacao','Captação de recursos','desafio_captacao_recursos'),
           ('parcerias','Parcerias','desafio_parcerias')]
    desafios=[]
    for k,rotulo,antigo in nomes:
        for label,df,col in [('Iniciativas culturais',agentes,antigo),('Produção autoral',autores,'desafio_'+k)]:
            if col not in df.columns:continue
            serie=df[col].map(simplificar)
            elegiveis=serie[serie.ne('')]
            altos=elegiveis.isin(['grande','muito grande']).sum()
            desafios.append({'Pesquisa':label,'Desafio':rotulo,'Ocorrências':int(altos),
                              'Válidos':len(elegiveis),'% de respostas válidas':round(100*altos/len(elegiveis),1) if len(elegiveis) else 0})
    tab=pd.DataFrame(desafios)
    if not tab.empty:
        fig=px.bar(tab,x='% de respostas válidas',y='Desafio',color='Pesquisa',orientation='h',
                   barmode='group',color_discrete_sequence=CORES,hover_data=['Ocorrências','Válidos'])
        fig.update_layout(height=500,margin=dict(l=8,r=10,t=25,b=20),legend=dict(orientation='h'))
        fig.update_xaxes(range=[0,105])
        fig.update_yaxes(title=None)
        st.plotly_chart(fig,use_container_width=True)
        st.caption('Percentual dos que classificaram cada desafio como Grande ou Muito grande, entre os que responderam à pergunta em cada formulário.')

    st.subheader('Questões territoriais e encaminhamentos')
    st.markdown('**Distribuição espacial conhecida:** 31 respostas escolares já possuem latitude/longitude (29 locais distintos). As 14 bibliotecas, 13 ações literárias e 22 respostas de produção autoral **não receberam coordenadas automaticamente**: nomes de locais, endereços e regiões exigem padronização e validação para que novos pontos não sejam inventados.')
    st.markdown('**Cruzamentos futuros prioritários:** bibliotecas acessíveis ao público × oferta de clubes de leitura por bairro; circulação do acervo × perfil de atendimento; produção autoral × interesse em parcerias; frequência das atividades × apoio institucional; acessibilidade dos espaços × públicos atendidos. Esses cruzamentos exigem identificadores territoriais, datas e coleta padronizada para serem interpretáveis.')
    st.caption('Painel exploratório, não amostra probabilística. Correlações entre fontes não implicam causalidade ou cobertura total do município.')


def painel_autores(autores):
    st.subheader('Produção autoral e editorial')
    a,b,c,d=st.columns(4)
    a.metric('Respostas',len(autores))
    b.metric('Pessoas físicas',int(autores.natureza.str.contains('Pessoa Física',case=False,regex=False).sum()))
    c.metric('Interesse no Fórum',f'{count_yes(autores,"integrar_forum")}/{len(autores)}')
    d.metric('Atuação esporádica',int(autores.frequencia.str.contains('Esporadicamente',case=False,na=False).sum()))
    a,b=st.columns(2)
    with a:chart_contagens(autores,'alcance_publico','Alcance declarado da produção')
    with b:chart_contagens(autores,'frequencia','Frequência da produção/atividade')
    a,b=st.columns(2)
    with a:multiescolha(autores,'tema_producao','Temáticas de escrita e produção')
    with b:multiescolha(autores,'recursos_acessibilidade','Recursos de acessibilidade declarados')
    st.subheader('Recursos e acesso ao fomento')
    a,b=st.columns(2)
    with a:chart_contagens(autores,'acervo','Acervo dos participantes')
    with b:chart_contagens(autores,'fomento_anterior','Acesso anterior a mecanismos de fomento')
    with st.expander('Ver registros minimizados de produção autoral'):
        st.dataframe(autores[['identificacao','natureza','tema_producao','alcance_publico','frequencia','integrar_forum']],
                     use_container_width=True,hide_index=True)
    st.caption('Identificações pessoais foram substituídas por códigos. Não são publicados contatos, declarações raciais, gênero nem respostas textuais livres que possam identificar respondentes.')


def painel_acoes(acoes):
    st.subheader('Ações e coletivos literários')
    a,b,c,d=st.columns(4)
    a.metric('Respostas de ações',len(acoes))
    b.metric('Atividades gratuitas',int(acoes.gratuitas.str.contains('Sim, todas',case=False,na=False).sum()))
    c.metric('Atividades abertas',int(acoes.abertas.str.contains('Sim, todas',case=False,na=False).sum()))
    d.metric('Mediação de leitura',count_yes(acoes,'mediacao'))
    st.caption('11 respostas do formulário de ações + 2 do mapeamento complementar. Nomes parecidos podem designar a mesma iniciativa; nenhuma fusão automática foi efetuada.')
    a,b=st.columns(2)
    with a:chart_contagens(acoes,'natureza','Natureza da ação literária')
    with b:chart_contagens(acoes,'periodicidade','Periodicidade das atividades')
    a,b=st.columns(2)
    with a:chart_contagens(acoes,'espaco_fixo','Possui espaço fixo?')
    with b:chart_contagens(acoes,'formato','Formato declarado')
    a,b=st.columns(2)
    with a:chart_contagens(acoes,'politica_publica','Vínculos com políticas públicas')
    with b:chart_contagens(acoes,'recebeu_recursos','Histórico de recursos públicos')
    notas=acoes[['nota_acesso_livros','nota_dificuldade']].apply(pd.to_numeric,errors='coerce')
    st.subheader('Percepções de acesso aos livros')
    st.caption('As duas escalas têm sentidos diferentes conforme o questionário. São mostradas separadamente, sem combiná-las em um único índice.')
    n1=notas.nota_acesso_livros.count();n2=notas.nota_dificuldade.count()
    m1=notas.nota_acesso_livros.mean();m2=notas.nota_dificuldade.mean()
    x,y=st.columns(2)
    x.metric('Nota média de acesso (1 a 10)',f'{m1:.1f}' if n1 else 'N/D',f'{n1} respostas')
    y.metric('Nota média da avaliação de dificuldade',f'{m2:.1f}' if n2 else 'N/D',f'{n2} respostas')
    st.caption('A interpretação da nota de dificuldade depende do enunciado original: maior nota pode significar menor dificuldade, não necessariamente demanda maior.')
    with st.expander('Tabela de iniciativas e atividades declaradas'):
        st.dataframe(acoes[['nome_acao','origem','natureza','cidade_atuacao','espaco_fixo','gratuitas','abertas','periodicidade','mediacao','recebeu_recursos']],
                     use_container_width=True,hide_index=True)
    duplicadas=acoes.nome_chave.value_counts()
    repetidas=duplicadas[duplicadas.gt(1)]
    if not repetidas.empty:
        st.warning(f'Nomes de ações repetidos dentro das respostas: {", ".join(repetidas.index)}. São respostas diferentes e precisam de validação institucional antes de serem tratadas como estabelecimentos únicos.')
    st.caption('Não foram incorporadas coordenadas nem endereços pontuais das atividades. A cidade declarada nem sempre é Ourinhos; isso aparece na tabela.')


def painel_bibliotecas(bibliotecas,escolas):
    st.subheader('Bibliotecas e espaços de leitura — levantamento complementar')
    a,b,c,d=st.columns(4)
    a.metric('Instituições respondentes',len(bibliotecas))
    b.metric('Bibliotecas',int(bibliotecas.tipo_equipamento.eq('Biblioteca').sum()))
    c.metric('Acesso ao público geral',int(bibliotecas.acesso_publico.str.contains('Publico em geral',case=False,na=False).sum()))
    d.metric('Com bibliotecário formado',count_yes(bibliotecas,'bibliotecario'))
    st.caption('Levantamento novo com 14 instituições, não incluídas automaticamente entre as 31 respostas escolares. É necessário conferir eventual sobreposição de estabelecimentos.')
    a,b=st.columns(2)
    with a:chart_contagens(bibliotecas,'categoria_espaco','Perfil institucional do espaço')
    with b:chart_contagens(bibliotecas,'acesso_publico','Quem pode utilizar os espaços')
    a,b=st.columns(2)
    with a:chart_contagens(bibliotecas,'renovacao','Periodicidade de renovação do acervo')
    with b:chart_contagens(bibliotecas,'proporcao_fisico_virtual','Acervo físico / virtual')
    a,b=st.columns(2)
    with a:chart_contagens(bibliotecas,'diversidade_acervo','Composição do acervo')
    with b:chart_contagens(bibliotecas,'promocao_leitura','Atividades de promoção da leitura')
    st.subheader('Acervo e circulação: limites de comparabilidade')
    qt=pd.to_numeric(bibliotecas.acervo_num.replace('',pd.NA),errors='coerce')
    em=pd.to_numeric(bibliotecas.emprestimos_mensais_num.replace('',pd.NA),errors='coerce')
    a,b=st.columns(2)
    a.metric('Acervos com quantidade numérica inequívoca',f'{qt.count()}/{len(bibliotecas)}')
    b.metric('Empréstimos mensais numéricos inequívocos',f'{em.count()}/{len(bibliotecas)}')
    st.caption('Os campos originais contêm faixas, unidades e estimativas heterogêneas. Não é metodologicamente correto somá-los ou comparar empréstimos mensais com as faixas semanais do formulário escolar sem harmonização.')
    st.subheader('Possíveis ligações com a base escolar')
    st.write(f'A pesquisa escolar anterior declara biblioteca ou sala de leitura em {int(escolas.espaco_leitura.isin(["Biblioteca", "Sala de Leitura"]).sum())} de {len(escolas)} respostas; o novo levantamento inclui equipamentos culturais, comunitários, escolas privadas e ensino superior. As duas fontes medem universos distintos.')
    with st.expander('Conferir instituições e as respostas estruturadas'):
        st.dataframe(bibliotecas[['instituicao','tipo_equipamento','bibliotecario','acesso_publico','promocao_leitura','acervo_texto','emprestimos_mensais_texto','renovacao']],
                     use_container_width=True,hide_index=True)
    st.caption('Não há endereços completos confiáveis em todos os formulários deste lote. Não adicionamos marcadores geográficos novos sem validação.')


def painel_ampliado(escolas,agentes):
    """Chamar dentro de uma aba adicional, sem alterar as abas legadas."""
    try:
        autores=carregar_csv('pml_autores.csv')
        acoes=carregar_csv('pml_acoes_literarias.csv')
        bibliotecas=carregar_csv('pml_bibliotecas.csv')
    except (OSError,ValueError) as exc:
        st.error(f'Uma base complementar não pôde ser carregada: {exc}. Os indicadores anteriores continuam preservados.')
        return
    st.markdown("""
<div style="border-radius:15px;padding:18px 22px;margin-bottom:16px;color:#FFFFFF;
background:linear-gradient(110deg,#0D8796 0%,#5B57BD 72%,#C8569A 100%);
box-shadow:0 8px 22px rgba(56,76,137,.13)">
  <div style="font-size:12px;letter-spacing:.1em;font-weight:700;opacity:.88">PMLLLBE · OURINHOS · 2026</div>
  <div style="font-size:22px;font-weight:750;margin-top:5px">✨ Novas perspectivas para o planejamento cultural</div>
  <div style="font-size:14px;margin-top:5px;opacity:.95">Produção autoral, ações de leitura, bibliotecas e cruzamentos com as pesquisas já existentes.</div>
</div>
""", unsafe_allow_html=True)
    st.caption('Integração 01/12/2026 · dados pessoais de responsáveis e contatos excluídos · fontes e denominadores preservados')
    abas=st.tabs(['📊 Cruzamentos','✍️ Autores e produção','🎙️ Ações literárias','📚 Bibliotecas complementares'])
    with abas[0]: montar_comparacoes(escolas,agentes,autores,acoes,bibliotecas)
    with abas[1]: painel_autores(autores)
    with abas[2]: painel_acoes(acoes)
    with abas[3]: painel_bibliotecas(bibliotecas,escolas)
