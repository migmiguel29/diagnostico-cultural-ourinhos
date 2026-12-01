# Diagnóstico Cultural de Ourinhos

Dashboard de distribuição e acesso à cultura para dados de **31 respostas de escolas (29 locais distintos)** e **7 iniciativas culturais**, construído com Streamlit.

## Situação: georreferenciado

- `data/escolas.csv` contém **31/31 registros com latitude e longitude**, com os nomes públicos dos estabelecimentos, dados culturais minimizados e indicação da origem geográfica.
- **29 localidades escolares únicas**: duas escolas (EE Dalton Morato Villas Boas e EE Orlando Quagliato) tiveram duas respostas cada. Os indicadores da pesquisa mantêm as 31 respostas.
- O levantamento foi obtido uma vez por TomTom no Google Colab e revisado com registros públicos de escolas. Foram retificadas as correspondências de EE Dr. Ary Corrêa, EE Esmeralda Soares Ferraz, EMEF Salem Abujamra, EMEF Jandira Lacerda Zanoni, EMEF Evani Maioral Ribeiro Carneiro e EE Orlando Quagliato (2 registros).
- O painel **não realiza nenhuma consulta à TomTom, Nominatim, ViaCEP ou outra API de geocodificação** quando é aberto. Coordenadas são carregadas do CSV do GitHub. Somente o mapa-base utiliza mosaicos cartográficos OpenStreetMap.
- Todas as coordenadas são pontos de referência cartográfica prováveis, e não medições topográficas in loco.

## Publicação (Streamlit Community Cloud)

1. Acesse https://share.streamlit.io/ e autorize GitHub.
2. Escolha `migmiguel29/diagnostico-cultural-ourinhos`, branch `main`, arquivo `app.py`, Python `3.12`.
3. Clique em Deploy. **Não é necessário configurar nenhuma chave TomTom nem Secrets para visualizar**.
4. As atualizações posteriores de pontos ou indicadores são feitas por commit no CSV do repositório.

## Principais arquivos

```text
app.py                        Dashboard de leitura e filtros geográficos
data/escolas.csv               31 respostas escolares + coordenadas já gravadas
data/agentes.csv                7 iniciativas culturais
requirements.txt               Dependências instaladas pelo Streamlit Cloud
scripts/                      Ferramentas de preparação, não executadas no dashboard
auditoria_geocodificacao_2026-10-30.md  Registro histórico do processo
```

## Fontes complementares das correções

- [Escolas no Brasil — EE Orlando Quagliato](https://www.escolasnobrasil.com/sudeste/orlando-quagliato-ourinhos)
- [Escolas no Brasil — EE Esmeralda Soares Ferraz](https://www.escolasnobrasil.com/sudeste/esmeralda-soares-ferraz-professora-ourinhos)
- [Escolas no Brasil — EE Ary Corrêa](https://www.escolasnobrasil.com/sudeste/ary-correa-doutor-ourinhos)
- [Escolas no Brasil — EMEF Salem Abujamra](https://www.escolasnobrasil.com/sudeste/salem-abujamra-doutor-emef-ourinhos)
- [Escolas no Brasil — EMEF Jandira Lacerda Zanoni](https://www.escolasnobrasil.com/sudeste/jandira-lacerda-zanoni-profa-emef-ourinhos)
- [Escolas no Brasil — EMEF Evani Maioral Ribeiro Carneiro](https://www.escolasnobrasil.com/sudeste/evani-maioral-ribeiro-carneiro-professor-emef-ourinhos)
- [Secretaria Municipal de Educação de Ourinhos](https://smeourinhos.sp.gov.br/)

## Privacidade

O repositório armazena dados minimizados. Não publicar exportações originais dos formulários, nomes dos responsáveis, seus telefones/e-mails nem chaves da TomTom. Os nomes das escolas identificam instituições públicas, não participantes da pesquisa. As iniciativas culturais sem endereço verificável não recebem pontos artificiais no mapa.

Este levantamento reflete os formulários recebidos, não um censo de todas as escolas e iniciativas do município.

## Ampliação do diagnóstico PMLLLBE — 01/12/2026

As abas originais (Visão geral, Escolas e bibliotecas, Iniciativas culturais, Mapa geográfico e Metodologia e qualidade) foram preservadas, incluindo os 31 registros escolares e seus 29 locais distintos georreferenciados, além das sete iniciativas culturais. Foi adicionada a aba **Diagnóstico ampliado**, com quatro painéis internos:

- **Cruzamentos**: indicadores por fonte, leitura e espaços, mediação, políticas públicas, Fórum Municipal, eixos prioritários e desafios comuns, sempre com denominadores explícitos.
- **Autores e produção**: 22 respostas, temas de escrita, alcance, recursos e fomento.
- **Ações literárias**: 11 respostas da pesquisa de ações e duas do mapeamento complementar, com mediação, gratuidade, periodicidade, espaço e políticas públicas.
- **Bibliotecas complementares**: 14 instituições, entre bibliotecas e salas de leitura, incluindo acesso público, formação de bibliotecário, acervo, renovação e atividades.

O inventário total corresponde a **87 respostas em seis fontes**; não são 87 instituições ou pessoas distintas. Os arquivos Formulário sem título.csv (3).zip e Formulário sem título.csv (4).zip eram duplicatas binárias de fontes já tratadas e **não foram reincorporados**. Uma mesma organização pode aparecer em pesquisas distintas sem que seja considerada automaticamente uma entidade nova. A ação “Entre Livros” consta em duas respostas distintas e não foi fundida sem validação.

Os novos conjuntos minimizados ficam em data/pml_autores.csv, data/pml_acoes_literarias.csv, data/pml_bibliotecas.csv e data/manifesto_integracao.json. O código do painel adicional está em analises_pmlllbe.py. Reimportação controlada: scripts/preparar_integracao_pmlllbe.py, mantendo os arquivos originais da coleta em ambiente autorizado.

**Privacidade:** o repositório é público. Nomes de responsáveis, contatos e autodeclarações pessoais foram excluídos das bases públicas. Foram preservados nomes de bibliotecas e de grupos/iniciativas culturais, sem contatos nem respostas sensíveis dos representantes. Pessoas físicas ligadas à produção autoral são identificadas por pseudônimos. Relatos livres não foram publicados por seu potencial identificador.

**Limitações:** pesquisas têm universos e perguntas diferentes; não calcular prevalência municipal por soma dos registros nem utilizar dados de localização declarada como coordenadas exatas. O mapa original permanece restrito às 31 respostas escolares georreferenciadas. Outros pontos dependem de validação geográfica adicional. Métricas de circulação com faixas/texto não foram somadas como valores exatos.

A versão anterior à integração foi protegida na ramificação backup-antes-integracao-pmlllbe-2026-12-01.
