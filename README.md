# Dashboard de Análise de Vendas (Pandas + Plotly + Streamlit)

Este projeto constrói um dashboard interativo e simples para explorar o arquivo `retail_sales_dataset.csv`.
O foco é demonstrar conhecimentos básicos de manipulação de dados e visualização.

## Objetivo
Transformar o conjunto de dados em um painel visual moderno, com filtros, métricas e gráficos em português, destacando os principais indicadores de desempenho de vendas.

## O que você verá no dashboard
- Gráfico de barras: Vendas Totais e Quantidade por Categoria de Produto.
- Gráfico de linha: Evolução mensal do Total de Vendas.
- Gráfico de pizza: Distribuição percentual do Total de Vendas por Método de Pagamento.
- Gráfico de barras: Desempenho do Total de Vendas por Dia da Semana.

Todos os títulos, rótulos e legendas estão 100% em português.

## Filtros disponíveis (barra lateral)
- Categoria de Produto.
- Método de Pagamento. Obs.: quando a coluna não existir no CSV original, adicionamos uma coluna com valores fictícios para oferecer mais opções de filtro e deixar o dashboard mais completo.
- Intervalo de Datas.
- Faixa de Valor (Total de Vendas por linha).
- Dia da Semana.

As métricas no topo (Total de Vendas e Número de Transações) se atualizam conforme os filtros.

## Como executar (Windows / PowerShell)
1. Crie e ative um ambiente virtual (opcional, mas recomendado).
2. Atualize o `pip` e instale as dependências.
3. Execute o app Streamlit.

```powershell
# (Opcional) criar venv
python -m venv venv
.\nvenv\Scripts\Activate

# atualizar pip e instalar dependências
python -m pip install --upgrade pip
pip install -r requirements.txt

# executar o dashboard
python -m streamlit run app.py
# (alternativa, se o comando acima já estiver no PATH)
# streamlit run app.py
```

Se o navegador não abrir automaticamente, acesse a URL exibida no terminal.

## Estilo e tema (CSS)
- O projeto inclui um tema do Streamlit em `.streamlit/config.toml` com cores modernas (Indigo + Slate).
- Estilos adicionais em `styles.css` são injetados automaticamente para refinar métricas, separadores, sidebar e fundo com gradiente.

## Storytelling
Imagine que você é analista em uma empresa de varejo. Você recebeu o arquivo `retail_sales_dataset.csv` com transações diárias e precisa responder perguntas-chave:

- Qual a tendência das vendas ao longo do tempo?
- Quais categorias mais vendem (em valor e quantidade)?
- Qual o método de pagamento mais utilizado?
- Quais dias da semana concentram mais vendas?

Com o dashboard, você pode aplicar os filtros (Categoria, Método de Pagamento, Intervalo de Datas, Faixa de Valor e Dia da Semana) e observar:

- Tendência: a linha mensal mostra o comportamento de receita ao longo do tempo. Picos podem indicar sazonalidade ou promoções.
- Categorias campeãs: o gráfico de barras compara, lado a lado, o total de vendas e a quantidade vendida por categoria.
- Pagamentos: a pizza revela a participação de cada forma de pagamento.
- Ritmo semanal: as barras por dia da semana ajudam a organizar equipe e estoque para os dias de maior movimento.

> Dicas de leitura:
> - “Principal tendência de vendas”: observe a inclinação da linha no gráfico mensal. Crescente indica expansão; decrescente sugere retração.
> - “Produto mais vendido”: verifique no gráfico por categoria qual tem maior “Total de Vendas” e qual tem maior “Quantidade”—podem não ser as mesmas.
> - “Método de pagamento mais popular”: confira a maior fatia na pizza de pagamentos.

## Tecnologias
- Pandas: limpeza, transformação e agregações do CSV.
- Plotly: gráficos interativos (barras, linha e pizza) com tema limpo.
- Streamlit: interface web simples, com filtros na barra lateral e métricas no topo.

## Estrutura
- `app.py`: aplicação Streamlit com tratamento de dados (comentado em português), filtros e visualizações (layout 2x2).
- `requirements.txt`: versões das dependências.
- `retail_sales_dataset.csv`: fonte de dados local (mantenha na mesma pasta do app).

## Tratamento dos dados
- A coluna `Date` é convertida para datetime e dela derivamos `Ano`, `Mes`, `AnoMes` e `Dia_Semana` (em português), sem depender das configurações regionais do sistema.
- Valores ausentes são tratados: removemos registros sem `Date` ou `Total Amount`; `Quantity` ausente vira 0.
- A  coluna  `Payment Method` foi adicionada com valores fictícios (ex.: Cartão de Crédito, Cartão de Débito, Dinheiro, Pix, Boleto) para enriquecer os filtros e melhorar a apresentação do painel.

