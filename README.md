# Data Pilot

Aplicação de análise de vendas com um painel interativo e uma conversa com os dados.

**Regra do projeto: o Python calcula, a IA explica.** O modelo escolhe qual função chamar, e os números são calculados com pandas.

## Telas

### Painel
![Painel](prints/painel.png)

### Conversa com os dados
![Conversa com os dados](prints/chat.png)

## Funcionalidades

- **Painel:** receita total, pedidos, ticket médio, receita por cliente e receita por mês, com filtro por categoria.
- **Cinco cidades que mais vendem:** gráfico de barras que acompanha o filtro.
- **Conversa com os dados:** perguntas em português, com chamada de ferramentas.

## Como o desafio foi atendido

| Etapa | Implementação | Arquivo |
|---|---|---|
| Preparar o dado | Datas, status padronizado, duplicados, coluna de receita e CSV com `;` e vírgula decimal | `src/preprocess.py` |
| Calcular as métricas | Funções por pergunta de negócio | `src/metrics.py` |
| Montar o painel | Streamlit e Plotly | `src/app.py` |
| Ligar o chat | OpenRouter com `openrouter/free` | `src/llm.py` |
| Usar ferramentas | O modelo pede a função pelo nome e o Python executa | `src/llm.py` |

Receita, pedidos, ticket médio e clientes consideram apenas pedidos concluídos. A taxa de cancelamento considera todos os pedidos.

## Melhorias escolhidas

- **Métrica nova:** receita média por cliente.
- **Gráfico novo:** cinco cidades que mais vendem.
- **Intenção com parâmetro:** consultas por período e categoria.

## Ferramentas do chat

| Função | O que retorna |
|---|---|
| `resumo_vendas` | Receita, pedidos, ticket médio, clientes, receita por cliente e unidades |
| `receita_mensal` | Receita mês a mês |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `top_cidades` | Cinco cidades com maior receita |

Todas aceitam `inicio`, `fim` (AAAA-MM-DD) e `categoria`, opcionais.

## Perguntas de exemplo

- Qual foi a receita total em março de 2025?
- Qual é a taxa de cancelamento?
- Quais cidades mais venderam entre março e junho de 2025?

## Resultados de referência

Com todos os dados de 2025:

| Indicador | Valor |
|---|---|
| Receita total | R$ 653.416,96 |
| Pedidos concluídos | 295 |
| Ticket médio | R$ 2.214,97 |
| Receita por cliente | R$ 6.951,24 |
| Taxa de cancelamento | 41% |

## Como executar

Requer Python 3.11 ou superior. Comandos para PowerShell, na pasta raiz:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
.\.venv\Scripts\python.exe src/preprocess.py
.\.venv\Scripts\python.exe -m streamlit run src/app.py
```

No `.env`, informe sua chave do [OpenRouter](https://openrouter.ai):

```
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

O `.env` está no `.gitignore` e não deve ser enviado ao GitHub.

## Limitações

- O modelo gratuito tem limite de uso e varia de velocidade, então uma resposta pode falhar.
- O modelo redige a resposta e pode errar ao transcrever um número.
- Cada pergunta é independente: o chat não envia o histórico ao modelo.
- Ao trocar de modelo, confira se ele suporta chamada de ferramentas.

## Tecnologias

Python, pandas, Streamlit, Plotly e OpenRouter.

## Créditos

Desenvolvido a partir do projeto base [namaca/data-pilot](https://github.com/namaca/data-pilot).
