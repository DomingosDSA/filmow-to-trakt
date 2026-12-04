# Filmow to Trakt

**Português** | [English](README.en.md)

![Python](https://img.shields.io/badge/python-3.12%2B-blue)

Um web scraper simples que extrai os filmes assistidos de um perfil público do Filmow e gera um arquivo CSV pronto para ser importado no Trakt.

O Filmow não oferece uma API pública, então a raspagem das páginas de filmes assistidos é uma alternativa para recuperar seu histórico e migrá-lo para outro serviço.

> **Datas em que os filmes foram assistidos e avaliados:** O Filmow não informa quando cada filme foi assistido. O script usa a data e a hora atuais no momento em que gera os arquivos, então todos os filmes serão importados no Trakt como assistidos e avaliados nessa mesma data e hora.

> **Atenção:** O formato de importação do Trakt usado neste projeto exige um IMDb ID, mas a maioria das APIs gratuitas de IMDb estão desatualizadas, e as demais são pagas. O script procura os IMDb IDs através da página correspondente do filme no [TheTVDB](https://www.thetvdb.com/). Não é perfeito, mas funciona para a grande maioria dos títulos. Em um teste com uma biblioteca de 600 filmes, cerca de **5%** não pôde ser encontrado dessa forma. Os que não forem encontrados são incluidos em um log no fim da execução do script para serem adicionados manualmente caso necessário.

---

## Visão geral

1. Acessa `https://filmow.com/usuario/<username>/filmes/ja-vi/` e percorre todas as suas páginas.
2. Extrai os dados do filme e a sua avaliação em cada página.
3. Converte a avaliação do Filmow da escala de 1 a 5 estrelas para a escala de 1 a 10 do Trakt (`estrelas × 2`).
4. Busca cada filme no TheTVDB para encontrar o seu IMDb ID.
5. Grava os arquivos JSON/CSV intermediários e o `trakt.csv` final.

## Funcionamento

- Percorre todas as páginas da sua lista de filmes **assistidos** no Filmow.
- Visita cada página de filme e extrai os títulos em português e inglês, o ano de lançamento, os títulos alternativos, a URL do Filmow e a sua avaliação pessoal (quando disponível).
- Busca o IMDb ID de cada filme no TheTVDB, tentando primeiro o título em inglês e depois os títulos alternativos e o título em português.
- Gera arquivos JSON e CSV com os dados extraídos.
- Gera um arquivo `trakt.csv` pronto para importação, contendo apenas os filmes cujo IMDb ID foi encontrado. Os valores de `watched_at` e `rated_at` são definidos com a data e a hora em que o script é executado.
- Grava um log com os filmes que não puderam ser encontrados.

## Requisitos

- **Python 3.12 ou superior**
- `beautifulsoup4` (>= 4.12.0)
- `httpx` (>= 0.27.0)
- `lxml` (>= 5.0.0)
- `python-dotenv` (>= 1.0.0)

Todas as dependências estão listadas em `requirements.txt` e são instaladas na próxima etapa.

A busca de IMDb pausa 2 segundos entre os filmes, então uma biblioteca grande leva um tempo. Como referência, um perfil com 600 filmes levou em torno de 15 minutos para finalizar todo o processo.

## Instalação

### 1. Baixe o repositório

Usando Git:

```bash
git clone https://github.com/DomingosDSA/filmow-to-trakt.git
cd filmow-to-trakt
```

Ou, na página do GitHub, clique em **Code → Download ZIP**, extraia o arquivo e abra um terminal dentro da pasta extraída.

### 2. Crie e ative um ambiente virtual

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

> Se o PowerShell bloquear o script de ativação, permita a execução apenas para a sessão atual com `Set-ExecutionPolicy -Scope Process Bypass` e execute o comando de ativação novamente.

**Windows (Prompt de Comando)**

```bat
python -m venv venv
venv\Scripts\activate.bat
```

**Se o `pip` não estiver disponível após ativar o ambiente virtual**

Inicialize-o com:

```bash
python3 -m ensurepip --upgrade
```

No Windows, use:

```powershell
python -m ensurepip --upgrade
```

Depois, verifique a instalação com `python -m pip --version` (ou `python3 -m pip --version`). Se o `ensurepip` também estiver ausente no Linux, instale o pacote de ambiente virtual da sua distribuição — por exemplo, `sudo apt install python3-venv` no Debian/Ubuntu — e recrie o ambiente virtual.

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure seu usuário do Filmow

Abra o arquivo `.env` e substitua o valor de exemplo pelo seu usuário do Filmow:

```env
USERNAME="seu-usuario-do-filmow"
```

Use o nome de usuário que aparece na URL do seu perfil, por exemplo `https://filmow.com/usuario/<username>/`.

> **O arquivo `.env` pode estar oculto.** Arquivos que começam com ponto ficam ocultos por padrão na maioria dos gerenciadores de arquivos:
>
> - **Windows:** Explorador de Arquivos → **Exibir** → **Mostrar** → **Itens ocultos**
> - **macOS:** pressione <kbd>Cmd</kbd> + <kbd>Shift</kbd> + <kbd>.</kbd>
> - **Linux (GNOME Files):** pressione <kbd>Ctrl</kbd> + <kbd>H</kbd>
>
> Se o arquivo não estiver lá, crie um arquivo chamado `.env` ao lado de `main.py` com a linha mostrada acima.

### 5. Execute o script

**Linux / macOS**

```bash
python3 main.py
```

**Windows**

```powershell
python main.py
```

Aguarde até que o script imprima a mensagem final **Job Done!**. Os arquivos gerados ficarão dentro da pasta `output/`.

## Arquivos de saída

Todos os arquivos são gravados na pasta `output/`, com o prefixo do seu usuário do Filmow:

| Arquivo | Conteúdo |
| --- | --- |
| `output/<username>-movies.json` | Todos os filmes raspados, antes da busca de IMDb (o campo `imdb_id` é `null`). |
| `output/<username>-movies.csv` | Os mesmos dados em formato CSV. |
| `output/<username>-movies-imdb.json` | Os mesmos filmes após a busca de IMDb, incluindo o `imdb_id` encontrado (`null` quando não encontrado). |
| `output/<username>-not-found.txt` | Os filmes que não puderam ser associados a um IMDb ID. |
| `output/<username>-trakt.csv` | O arquivo final para importar no Trakt. Contém apenas os filmes com IMDb ID e está pronto para envio — não precisa ser editado. |

### Exemplo de `movies-imdb.json`

```json
[
  {
    "title_pt": "Matrix",
    "title_en": "The Matrix",
    "year": "1999",
    "alt_titles": [["Matrix", "Brasil"]],
    "user_rating": 10,
    "filmow_url": "https://filmow.com/...",
    "imdb_id": "tt0133093"
  }
]
```

### Exemplo de `trakt.csv`

```csv
imdb_id,type,watched_at,watchlisted_at,rating,rated_at
tt0133093,movie,2026-12-03T14:30:00Z,,10,2026-12-03T14:30:00Z
tt0109830,movie,2026-12-03T14:30:00Z,,,2026-12-03T14:30:00Z
```

## Importando no Trakt

1. Entre no [Trakt](https://trakt.tv/) pelo navegador.
2. Acesse [Configurações → Dados](https://trakt.tv/settings/data).
3. Abra a seção **Import** e escolha a opção **CSV**.
4. Envie o arquivo `output/<username>-trakt.csv`.
5. Revise o resumo da importação. O Trakt ignora filmes que você já assistiu ou avaliou, então importar novamente não duplica o seu histórico.

## Observações e limitações

- **As datas usam a data e a hora atuais.** O Filmow não informa quando cada filme foi assistido, então `watched_at` e `rated_at` recebem a data e a hora em que o CSV foi gerado. Ao importar, todos os filmes aparecerão no Trakt como assistidos e avaliados nesse mesmo momento.
- **Apenas filmes encontrados são importados.** Filmes sem IMDb ID ficam listados em `<username>-not-found.txt` e são ignorados no `trakt.csv`. Você pode adicioná-los manualmente no Trakt, se quiser.
- **As avaliações são convertidas automaticamente.** Uma avaliação de 5 estrelas no Filmow vira 10 no Trakt, 4 estrelas viram 8, e assim por diante.
- **Apenas filmes são exportados.** Séries e episódios não são suportados.
- **Não há suporte a retomada.** Se o script for interrompido, execute-o novamente desde o início.
- **A busca de IMDb pode falhar** para títulos ambíguos, lançamentos localizados ou páginas que mudaram no TheTVDB. O log de não encontrados é o lugar para verificar.
- **O scraper depende do HTML do Filmow.** Se o Filmow mudar a estrutura das páginas, a extração pode parar de funcionar.

## Solução de problemas

**`ModuleNotFoundError: No module named 'bs4'` (ou similar)**

O ambiente virtual não está ativo ou as dependências não foram instaladas. Ative-o e execute:

```bash
pip install -r requirements.txt
```

**Timeouts ou erros HTTP 403**

O Filmow pode estar limitando a taxa de requisições. Abra `filmow_extractor.py` e descomente o atraso nesta linha:

```python
# time.sleep(3) # Uncomment this if you are facing timeouts.
```

Depois, execute o script novamente.

**Nenhum filme encontrado**

- Confira o nome de usuário no `.env`.
- Certifique-se de que sua lista de filmes assistidos no Filmow está pública.
- Confirme se a URL do seu perfil corresponde a `https://filmow.com/usuario/<username>/filmes/ja-vi/`.

**O nome de usuário errado é usado no Windows**

O Windows já define uma variável de ambiente de sistema chamada `USERNAME`, e o `python-dotenv` não sobrescreve variáveis que já existem. Se o script ignorar o valor do `.env`, limpe essa variável apenas para a sessão atual do terminal antes de executar:

```powershell
Remove-Item Env:USERNAME
python main.py
```

Ou, no Prompt de Comando:

```bat
set USERNAME=
python main.py
```

**Alguns filmes estão faltando no `trakt.csv`**

Verifique `<username>-not-found.txt`. Esses títulos não puderam ser associados a um IMDb ID pelo TheTVDB e precisam ser adicionados manualmente no Trakt.

## Estrutura do projeto

```text
filmow-to-trakt/
├── .env                  # Seu usuário do Filmow
├── .gitignore
├── README.md             # Versão em português (padrão)
├── README.en.md          # Versão em inglês
├── filmow_extractor.py   # Raspa as páginas de filmes assistidos do Filmow
├── imdb.py               # Descobre os IMDb IDs pelo TheTVDB
├── main.py               # Ponto de entrada
├── movie.py              # Modelo de dados do filme
├── requirements.txt
├── trakt.py              # Monta o CSV do Trakt
├── utils.py              # Funções auxiliares de raspagem e formatação
└── output/               # Arquivos gerados
    └── ignore.txt
```

## Aviso legal

Este projeto é destinado ao uso pessoal, para exportar o seu próprio histórico de filmes assistidos. Ele não é afiliado ao Filmow, ao TheTVDB ou ao Trakt. Use com responsabilidade e de acordo com os termos de serviço dos sites envolvidos. A raspagem depende da estrutura das páginas, então o script pode parar de funcionar se esses sites mudarem.
