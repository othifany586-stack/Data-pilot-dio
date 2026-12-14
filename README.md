# Data Pilot

Dashboard interativo de análise de vendas com Python, Pandas, Streamlit e Plotly, integrado a um assistente de IA via OpenRouter.

## Funcionalidades
- Limpeza e padronização dos dados de vendas.
- Indicadores de receita, pedidos concluídos, ticket médio, clientes únicos e taxa de cancelamento.
- Filtro por categoria.
- Gráficos de receita mensal e receita por cidade.
- Chat que consulta ferramentas Python para responder perguntas sobre os dados.

## Como executar
1. Instale Python 3.10 ou superior.
2. Crie e ative um ambiente virtual.
3. Instale as dependências: `pip install -r requirements.txt`.
4. Copie `.env.example` para `.env` e adicione sua chave OpenRouter em `OPENROUTER_API_KEY`.
5. Execute: `streamlit run app.py`.

O arquivo `.env` contém segredo e não deve ser enviado ao GitHub. O arquivo `sales.csv` é uma base demonstrativa fictícia.

## Testes
Execute `pytest`.
