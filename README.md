# Online Retail II — análise de vendas

- **Área:** análise de dados para negócio.
- **Posicionamento de portfólio:** analista de dados júnior avançado, com práticas intermediárias de SQL e Python.

Projeto de análise de transações de varejo online usando dados públicos da UCI. A base representa uma empresa britânica entre dezembro de 2009 e dezembro de 2011; não representa uma loja da autora.

## Fonte e atribuição

- **Dataset:** [Online Retail II — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii).
- **Referência:** Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository. [DOI: 10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D).
- **Licença:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
- A planilha original tem 1.067.371 linhas e inclui fatura, produto, quantidade, data, preço, cliente e país.

O arquivo original tem cerca de 44 MB e não é incluído no projeto. O script de download obtém a planilha diretamente do UCI. Os identificadores de cliente são usados apenas para contagem e não são publicados no painel.

## Painel publicado

O painel interativo está disponível em [GitHub Pages](https://alineneri.github.io/online-retail-ii-analise-vendas/).

## Perguntas de negócio

- Como receita de vendas, pedidos e unidades variam ao longo do tempo?
- Quais produtos e países concentram maior receita?
- Qual é a frequência de faturas de cancelamento e qual valor está associado a cancelamentos e devoluções?
- Como o ticket médio se altera entre anos?

## Principais resultados

Após remover 5 registros inválidos e 34.335 duplicatas exatas, a análise utiliza 1.033.031 linhas.

| Indicador | Resultado |
| --- | ---: |
| Valor em linhas positivas | £20.476.260,45 |
| Pedidos válidos | 40.077 |
| Unidades vendidas | 11.205.148 |
| Ticket médio registrado | £510,92 |
| Clientes com ID identificado | 5.878 |
| Faturas de cancelamento | 8.292 |
| Valor associado a cancelamentos/devoluções | £1.462.797,75 |

- Novembro de 2011 foi o mês com maior valor registrado (£1.503.866,78).
- O produto com maior receita no ranking de mercadorias foi Regency Cakestand 3 Tier (£330.590,32).
- O Reino Unido teve o maior valor registrado (£17.410.196,12).

Esses valores são descritivos da base histórica. O total de linhas positivas inclui cobranças e ajustes; o valor associado a cancelamentos/devoluções não é um total confirmado de reembolsos.

## Regras de análise

- **Receita de vendas:** soma de quantidade × preço em linhas com quantidade e preço positivos, exceto faturas iniciadas por `C`.
- A receita total pode incluir cobranças não relacionadas a mercadorias, como postagem e ajustes. Esses valores continuam no resumo geral, mas os códigos `M`, `DOT`, `POST`, `AMAZONFEE`, `C2`, `B`, `ADJUST`, `ADJUST2`, `BANK CHARGES`, `D`, `S`, `TEST001`, `TEST002` e os códigos iniciados por `GIFT` ficam fora do ranking de produtos.
- **Pedidos:** faturas distintas que têm pelo menos uma linha de venda válida.
- **Ticket médio:** receita de vendas dividida pelo número de pedidos válidos.
- **Cancelamentos e devoluções:** faturas iniciadas por `C` e/ou linhas com quantidade negativa são contabilizadas separadamente da receita. O valor associado usa o valor absoluto da linha; não é tratado como reembolso confirmado nem subtraído da receita.
- **Clientes identificados:** contagem distinta dos IDs não ausentes. Registros sem ID de cliente são mantidos para as métricas de venda, mas não entram nessa contagem.
- Preços iguais a zero são mantidos na base tratada, mas não contam como receita. Registros com campos essenciais ausentes, quantidade zero ou preço negativo são removidos.
- A análise assume que linhas inteiramente idênticas são duplicatas e as remove após a validação. Como essa decisão afeta os totais, ela deve ser explicada ao apresentar o projeto; as contagens removidas são exibidas pela análise.

Todos os valores monetários permanecem em libras esterlinas (GBP). A fonte não contém custos; portanto, o projeto não calcula lucro ou margem.

## Método

1. Baixar e ler as duas abas do arquivo Excel oficial.
2. Padronizar nomes e tipos de coluna, validar registros e relatar dados ausentes e duplicatas.
3. Carregar as transações tratadas em SQLite em memória.
4. Executar consultas SQL para resumos mensais e anuais, desempenho por produto e desempenho por país. A consulta mensal usa `LAG` para a variação mês a mês.
5. Gerar gráficos e um arquivo agregado para o painel web. O painel não carrega mais de um milhão de linhas no navegador.

## Gráficos

![Receita por mês](graficos/receita_mensal.png)

![Produtos com maior receita](graficos/top_produtos.png)

![Países com maior receita](graficos/top_paises.png)

![Cancelamentos e devoluções](graficos/cancelamentos_devolucoes.png)

## Executar no Windows

No PowerShell, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python download_data.py
python -m unittest -v
python analise_vendas.py
```

O arquivo de origem é salvo em `data/raw/` e ignorado pelo Git. A análise cria `data/dashboard.json` e atualiza os gráficos em `graficos/`.

Para abrir o painel, mantenha o terminal na pasta do projeto e inicie um servidor local:

```powershell
python -m http.server 8000
```

Abra `http://localhost:8000` no navegador. Encerre o servidor com `Ctrl+C`.

## Estrutura

- `download_data.py`: baixa a planilha publicada pela UCI.
- `analise_vendas.py`: preparação, qualidade, SQL, gráficos e dados agregados do painel.
- `sql/`: consultas executadas pela análise.
- `test_analise_vendas.py`: testes de limpeza, métricas e consultas SQL.
- `data/dashboard.json`: agregações usadas pelo painel.
- `index.html`, `styles.css` e `app.js`: painel interativo com filtro por ano, busca de produto e exportação CSV.

## Limitações

Os dados são históricos, referem-se a uma empresa do Reino Unido e não descrevem o mercado atual nem uma loja brasileira. Há IDs de cliente ausentes, valores zerados e registros de cancelamentos/devoluções; as regras adotadas estão documentadas acima. Receita não equivale a lucro, e os resultados observacionais não demonstram causalidade.
