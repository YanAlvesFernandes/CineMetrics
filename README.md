# CineMetrics 🎬 - Dashboard do Top 500 Filmes

Este projeto é um dashboard analítico interativo elaborado com **Python**, **Streamlit** e **Plotly** para visualizar e extrair insights do dataset contendo os 500 melhores filmes ranqueados pelas notas combinadas de críticos e público.

O dashboard foi projetado com uma interface escura (navy dark) moderna de alta qualidade e com gráficos interativos que respondem aos filtros aplicados em tempo real na barra lateral.

---

## 🚀 Como Executar o Projeto

Você pode rodar a aplicação localmente utilizando um ambiente virtual Python ou através do **Docker** (recomendado para facilitar o deploy sem gerenciar dependências de sistema).

### Opção 1: Utilizando Docker (Deploy Local Rápido)

Certifique-se de ter o Docker instalado em sua máquina.

#### Usando Docker Compose (Recomendado):
Para buildar e rodar o container de forma simples, execute o comando abaixo no terminal da pasta raiz do projeto:
```bash
docker compose up --build
```

#### Usando apenas Dockerfile:
Se preferir usar o comando básico do docker cli:
1. Build da imagem:
   ```bash
   docker build -t cinemetrics-dashboard .
   ```
2. Iniciar o container mapeando a porta 8501:
   ```bash
   docker run -p 8501:8501 cinemetrics-dashboard
   ```

Após a inicialização do container, abra o seu navegador de preferência e acesse:
👉 **[http://localhost:8501](http://localhost:8501)**

---

### Opção 2: Execução Local com Python Virtualenv

Caso queira rodar diretamente no seu ambiente Python local:

1. **Crie e ative um ambiente virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Instale as dependências:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Execute o Streamlit:**
   ```bash
   streamlit run app.py
   ```

Acesse no navegador:
👉 **[http://localhost:8501](http://localhost:8501)**

---

## 📊 Principais Insights Disponibilizados

O dashboard está estruturado em 5 abas de análise que abordam os requisitos do projeto:

1. **🎬 Visão Geral & Busca:** Apresenta KPIs do dataset filtrado e uma seção de busca interativa para detalhar individualmente qualquer filme do Top 500. Mostra a ficha técnica completa, plataformas de streaming disponíveis como tags coloridas, sinopse, conquistas e um gráfico comparativo de notas de cada agregador de forma individualizada.
2. **🏆 Rankings de Notas:** Permite visualizar o ranking dos top filmes baseados na **Média Combinada Dinâmica**. O usuário pode configurar na barra lateral quais agregadores de notas (Flickmetrix, IMDb, Metacritic, Rotten Tomatoes, Letterboxd, Google) quer incluir na fórmula, além de visualizar a correlação entre quantidade de votos e notas.
3. **📅 Análise Temporal:** Gráficos da evolução da nota média e do volume de filmes do top 500 lançados por ano e por década (desde a década de 1920 até 2020), para identificar as "eras de ouro" do cinema.
4. **🏷️ Análise por Gênero:** Revela quais gêneros têm as maiores pontuações médias e quais possuem maior frequência de filmes no Top 500, com suporte a filtros e detalhamento das sinopses do Top 10 de cada gênero.
5. **🥇 Prêmios & Recordes:** Traz as estatísticas de prêmios e indicações de forma visual, destacando recordistas do Oscar, filmes com mais vitórias gerais e um gráfico de dispersão mapeando a relação entre vitórias e indicações.
