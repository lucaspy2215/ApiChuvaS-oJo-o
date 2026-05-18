# Chuvas de Campina Grande — Dashboard Interativo

Dashboard de análise histórica de precipitação pluviométrica de **Campina Grande, Paraíba**, desenvolvido com Python e Streamlit. O projeto consome dados reais de uma API meteorológica, processa as informações com Pandas e exibe visualizações interativas com Plotly — tudo com um tema visual inspirado no **São João**, a maior festa junina do mundo.

---

## Tecnologias e Aprendizados

### Python
Linguagem principal do projeto. Usada para orquestrar a busca de dados, transformações e renderização da interface.

### Streamlit
Framework que transforma scripts Python em aplicações web interativas sem necessidade de HTML, CSS ou JavaScript nativos. Aprendizado central: separação de responsabilidades entre lógica (`app.py`) e visual (`static/`, `templates/`).

### Pandas
Biblioteca de análise de dados. Utilizada para:
- Limpeza e tratamento de valores ausentes (`fillna`, `ffill`)
- Criação de colunas derivadas (ano, mês, booleanos de chuva)
- Agregações mensais, anuais e por mês junino (`groupby`, `agg`)

### Plotly
Biblioteca de visualização interativa. Os gráficos permitem zoom, hover com detalhes e download de imagem. Tipos usados:
- `go.Bar` — precipitação mensal por ano
- `go.Scatter` com área — evolução anual
- `go.Heatmap` — mapa de calor mês × ano
- `go.Box` — distribuição estatística por mês

### Open-Meteo Archive API
API gratuita e sem autenticação para dados meteorológicos históricos. Endpoint utilizado:

```
https://archive-api.open-meteo.com/v1/archive
```

Parâmetros principais:
| Parâmetro | Valor |
|---|---|
| `latitude` | -7.2306 |
| `longitude` | -35.8811 |
| `daily` | precipitation_sum, rain_sum, temperature_2m_max/min |
| `timezone` | America/Fortaleza |

A resposta JSON é convertida diretamente para um `DataFrame` do Pandas.

### Arquitetura do Projeto

```
app/
├── app.py                  # Entrada principal — lógica e layout
├── src/
│   ├── carregamento.py     # Requisição à API Open-Meteo
│   ├── limpeza.py          # Tratamento e agregação dos dados
│   └── graficos.py         # Gráficos Plotly com tema São João
├── static/
│   ├── style_light.css     # Tema claro
│   ├── style_dark.css      # Tema escuro (overrides)
│   └── icon_chuva.png      # Ícone da aba do navegador
├── templates/
│   ├── Hero.html           # Cabeçalho com bandeirinhas animadas
│   ├── Sidebar.html        # Cabeçalho da sidebar
│   ├── saojao.html         # Citação temática
│   ├── embaixo.html        # Rodapé com GitHub e LinkedIn
│   └── divisor.html        # Linha separadora
└── utils/
    └── loader.py           # Lê CSS e HTML externos
```

---

## Como Rodar

```bash
# 1. Clone o repositório
git clone https://github.com/lucaspy2215/ApiChuvaS-oJo-o/tree/main/app
cd https://github.com/lucaspy2215/ApiChuvaS-oJo-o/tree/main/app

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute o dashboard
streamlit run app/app.py
```

---

## Autor

**Lucas Rocha de Farias**
Campina Grande — PB, Brasil

[![GitHub](https://img.shields.io/badge/GitHub-lucaspy2215-2C5F8A?style=flat&logo=github)](https://github.com/lucaspy2215)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-lucas--rocha-0077B5?style=flat&logo=linkedin)](https://www.linkedin.com/in/lucas-rocha-de-farias-88b837364/)