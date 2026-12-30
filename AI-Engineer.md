# AI Engineer: projeto de portfólio

Documento de contexto do projeto. Ele resume o que foi decidido até aqui e o que vem a seguir.
A versão completa, com tarefas e status, está no Notion:
https://app.notion.com/p/43e473ac65ac80688d86f5a8bf609420

## Objetivo

Aplicar na prática LLM, RAG, MCP, harness, skills, rules e memória, construindo um produto
real para portfólio, e chegar pronto para entrevistas de AI Engineer de nível pleno.

Restrição: tudo gratuito (modelos locais e tiers gratuitos de API).

## O produto

Um assistente de conhecimento e operações para empresas. Ele responde perguntas sobre
documentação interna com citações e executa ações por meio de ferramentas.

É um único produto que evolui em cinco desafios, e não cinco projetos separados.

A base de conhecimento é um recorte do GitLab Handbook, o manual interno público da GitLab,
fazendo o papel de "empresa": as seções de segurança e de pessoas, 459 arquivos Markdown
fixados em um commit e baixados por `scripts/fetch_corpus.sh`.

## Stack

| Camada      | Escolha                              | Motivo                                   |
|-------------|--------------------------------------|------------------------------------------|
| Linguagem   | Python                               | Pedido na maioria das vagas de AI Engineer |
| API         | FastAPI assíncrono + Pydantic        | Padrão nas vagas, com streaming nativo   |
| Dados       | Postgres + pgvector + busca textual  | Um banco só para a busca híbrida         |
| Agente      | Loop próprio, depois LangGraph       | Entender o que o framework esconde       |
| Ferramentas | Servidor MCP em Python               | Ações em sistemas externos               |
| Modelos     | Interface única com fallback         | Ollama local e APIs gratuitas            |
| Qualidade   | pytest + dataset próprio + tracing   | Evals rodando a cada mudança             |
| Interface   | Chat simples; React depois           | Cobre TypeScript se necessário           |

## Arquitetura

1. Cliente envia a pergunta para a API.
2. API FastAPI cuida de autenticação e streaming e chama o orquestrador.
3. Orquestrador do agente controla o loop, o contexto e a memória. Ele usa três módulos:
   - Retrieval: busca híbrida com rerank sobre o Postgres com pgvector. O banco é
     alimentado pelo pipeline de ingestão (parse, chunk, embed).
   - Ferramentas (MCP): ações em sistemas externos.
   - Gateway de LLM: escolhe o modelo e troca de provedor quando um falha.
4. Evals e tracing medem todas as camadas.

## Os cinco desafios

1. RAG com retrieval mensurável (em andamento)
2. Evals e observabilidade
3. Agente com harness próprio e MCP
4. Engenharia de contexto e memória
5. Produção: confiabilidade, custo e segurança

## Desafio 1: RAG com retrieval mensurável

Objetivo: um serviço que responde perguntas sobre uma base de documentos, cita as fontes e
prova com números que a busca híbrida supera a busca vetorial simples.

Pronto quando:

- A API responde com citações e recusa o que não está nas fontes.
- Existe um conjunto de 30 a 50 perguntas de teste com a fonte esperada.
- O README mostra a tabela de métricas antes e depois.

Tarefas, nesta ordem:

1. Ambiente e esqueleto do projeto
2. Corpus e schema do banco
3. Pipeline de ingestão
4. Busca vetorial simples (baseline)
5. Geração com citações
6. Dataset de avaliação e métricas (recall@k e MRR)
7. Busca híbrida (textual + vetorial com Reciprocal Rank Fusion)
8. Reranking com modelo local
9. API com streaming
10. README com arquitetura e métricas

A tarefa 6 vem antes das melhorias de propósito: sem o baseline medido, as tarefas 7 e 8
não geram os números de antes e depois.

## Métricas acompanhadas desde o primeiro dia

- Latência p95 por requisição
- Tempo até o primeiro token
- Recall@k do retrieval
- Tokens por resposta

## Decisões já tomadas

| Data       | Decisão                                  | Descartado                  | Motivo                                              |
|------------|------------------------------------------|-----------------------------|-----------------------------------------------------|
| 2026-12-22 | Python como linguagem principal          | TypeScript                  | Pedido na maioria das vagas; ecossistema mais completo |
| 2026-12-22 | Postgres com pgvector                    | Banco vetorial dedicado     | Um banco só para busca vetorial e textual           |
| 2026-12-22 | Loop de agente próprio antes de LangGraph | Começar direto no framework | Entender o que o framework esconde                  |
| 2026-12-22 | Um produto em cinco etapas               | Cinco projetos separados    | Profundidade vale mais do que várias demos rasas    |
| 2026-12-22 | uv com Python 3.12 para o ambiente       | venv + pip; Poetry          | Uma ferramenta para versão do Python, ambiente e lock |
| 2026-12-22 | Layout src (`src/knowledge_agent/`)      | Layout plano (`app/` na raiz) | API, testes e scripts importam o pacote do mesmo jeito |
| 2026-12-23 | Chat local com `qwen3:4b`                | `gemma3:4b`; `llama3.2:3b`  | Cabe em 16 GB de RAM e suporta chamada de ferramentas |
| 2026-12-23 | Embeddings com `bge-m3` (1024 dimensões) | `nomic-embed-text`; `embeddinggemma` | Multilíngue: pergunta em português, documento em inglês |
| 2026-12-23 | SDK oficial `ollama` para chamar os modelos | HTTP direto com `httpx`     | Aprender o caminho usado nas empresas; cliente assíncrono pronto |
| 2026-12-23 | `asyncpg` como driver do Postgres        | `psycopg` 3; SQLAlchemy     | Driver assíncrono comum em serviços FastAPI; SQL escrito à mão |
| 2026-12-23 | `pydantic-settings` para a configuração  | `python-dotenv` puro        | Padrão em projetos FastAPI; valida o `.env` e esconde a senha em logs |
| 2026-12-23 | Corpus: GitLab Handbook, seções de segurança e pessoas | Docs do FastAPI, do Laravel e do Kubernetes | É o manual interno de uma empresa real, o caso de uso mais comum de RAG |
| 2026-12-23 | Alembic para migrações, com SQL escrito à mão | Arquivos SQL com script próprio; dbmate | Ferramenta padrão em projetos Python; o SQL continua visível |
| 2026-12-23 | Metadados dos chunks em colunas tipadas  | Coluna JSONB livre          | Uma fonte só, com campos conhecidos; campo novo entra por migração |
| 2026-12-23 | Índice vetorial HNSW com distância de cosseno | IVFFlat; busca exata sem índice | Padrão com pgvector e pode ser criado com a tabela vazia |
| 2026-12-23 | Ingestão pula páginas com menos de 200 caracteres e as pastas `readmes` | Indexar os 459 arquivos | Páginas vazias poluem a busca; os READMEs são páginas pessoais de funcionários |
| 2026-12-23 | Chunking por títulos, máximo de 1500 caracteres, sem sobreposição | Tamanho fixo; sobreposição entre chunks | Respeita a estrutura do Handbook; tamanho e sobreposição serão testados com o eval da tarefa 6 |
| 2026-12-23 | Embedding do chunk inclui o `heading_path` antes do texto, em lotes de 32 | Embedding só do texto | Dá contexto a trechos que sozinhos são ambíguos; escolha sem medição, a comparar com "só o texto" no eval da tarefa 6 |
| 2026-12-23 | Biblioteca `pgvector` (Python) para enviar e ler vetores com asyncpg | Converter a lista em texto e usar `::vector` no SQL | Pacote oficial do pgvector; a busca vetorial da tarefa 4 usa o mesmo caminho |
| 2026-12-23 | Gravação em uma transação por documento | Uma transação para a ingestão inteira | Documento e chunks entram juntos ou não entram; uma falha não desfaz o que já foi gravado |
| 2026-12-23 | Ingestão incremental com hash SHA-256 do título e do conteúdo de cada documento | Apagar tudo e recarregar; substituir todos os documentos a cada execução | Só refaz o embedding do que mudou: a segunda execução cai de 3 minutos para menos de 1 segundo; `--force` recarrega tudo quando o chunking muda |
| 2026-12-24 | Chat local com `qwen3.5:4b` e raciocínio desligado, no lugar do `qwen3:4b` | `qwen3:4b`; `qwen2.5:7b`; `llama3.2:3b` | No teste de 10 perguntas com fontes acertou as 10 (6 respostas com citação, 4 recusas), com mediana de 9 s; o `qwen3:4b` gastava o limite de tokens raciocinando e deixou 2 respostas vazias |
| 2026-12-24 | Citações como marcadores `[n]` no texto, extraídos por expressão regular | Resposta em JSON estruturado | Funciona com streaming (tarefa 9) e os modelos testados já acertaram o formato; o código precisa validar se o número citado existe |
| 2026-12-28 | Dataset de avaliação escrito à mão: 46 perguntas a partir de páginas sorteadas do corpus | Perguntas geradas pelo modelo | Pergunta gerada repete o vocabulário do chunk e infla os números, principalmente os da busca textual da tarefa 7 |
| 2026-12-28 | Fonte esperada anotada por documento (`source_path`) | Por chunk; por documento e seção | A anotação sobrevive ao re-chunking, o que permite comparar tamanhos de chunk; se o recall@5 do baseline passar de 0,95, refinar para documento e seção |
| 2026-12-28 | Fonte esperada anotada por documento e seção; o acerto por seção é a métrica principal | Só por documento; acrescentar perguntas difíceis | Por documento o baseline deu recall@5 de 0,978 e não sobrava espaço para medir melhorias; por seção deu 0,935, com recall@1 de 0,783 |
| 2026-12-28 | Busca textual nativa do Postgres, com OR entre os termos da pergunta e `ts_rank` normalizado pelo tamanho do chunk | AND entre os termos (`websearch_to_tsquery`); `ts_rank_cd`; extensão de BM25 | Medido nas 46 perguntas, recall@5 por seção: AND dá 0,239 e não devolve nada em 33 perguntas; OR com `ts_rank` normalizado dá 0,565; OR com `ts_rank_cd` dá 0,304 |
| 2026-12-28 | A busca vetorial continua sendo o padrão; a busca híbrida com RRF fica no código como modo opcional | Adotar a híbrida como padrão; acrescentar perguntas com siglas e identificadores e medir de novo; trocar o `ts_rank` por BM25 com uma extensão | Medido nas 46 perguntas, por seção: a híbrida dá recall@5 de 0,891 e MRR de 0,731, contra 0,935 e 0,860 da vetorial. A busca textual não acha nenhuma seção em posição melhor que a vetorial. O dataset não tem perguntas com código ou sigla rara, então o resultado vale para estas perguntas |
| 2026-12-29 | Reranker `BAAI/bge-reranker-v2-m3` rodando no processo Python com `sentence-transformers`, em meia precisão, sobre 20 candidatos da busca vetorial | `gte-multilingual-reranker-base`; `qwen3.5:4b` como reranker; build não oficial do Ollama com rota de reranking | O Ollama 0.40.25 não tem rota de reranking; o modelo é multilíngue e da mesma família do `bge-m3`. Em meia precisão o reranking leva 0,5 s por pergunta contra 2,5 s em precisão cheia, com os mesmos números de qualidade |
| 2026-12-29 | Reranking ligado por padrão em `ask.py`, `search.py` e `evaluate.py` | Manter desligado, como modo opcional | Por seção, nas 46 perguntas: recall@5 de 0,978 contra 0,935 da vetorial e recall@10 de 1,000 contra 0,978; recall@1 de 0,761 contra 0,783 e MRR igual (0,861 contra 0,860). A busca passa de 54 ms para 565 ms por pergunta (p50), pouco perto dos 8 a 20 s da geração. Evidência fraca: o saldo é de 2 perguntas |
| 2026-12-29 | API em FastAPI com streaming por Server-Sent Events: `POST /ask` envia os eventos `sources`, `token` e `done` | NDJSON (um JSON por linha); WebSocket | SSE é o formato das APIs da OpenAI e da Anthropic, é nativo no FastAPI e cada evento tem um tipo. As fontes recuperadas vão antes do texto porque a busca termina em 0,6 s; as citadas só são conhecidas no fim |
| 2026-12-29 | Latência e tokens registrados em uma linha de log JSON por requisição, sem o texto da pergunta; os mesmos números vão no evento `done` | Gravar em tabela no Postgres; registrar também o texto da pergunta | É o mínimo que a tarefa pede; a tabela e os traces ficam para o desafio 2. A pergunta pode conter dado pessoal, então o log guarda só o tamanho dela |

## Próximo passo

Tarefa 1 concluída em 2026-12-23: `uv run python scripts/healthcheck.py` confirma que o banco
responde e que os modelos geram resposta.

Tarefa 2 concluída em 2026-12-23: `uv run alembic upgrade head` cria o schema do zero e
`uv run pytest` insere e lê um documento de teste.

Tarefa 3 concluída em 2026-12-23: `uv run python scripts/ingest.py` grava 363 documentos e
4213 chunks com embeddings, e rodar de novo mantém os mesmos números sem refazer nada.

Tarefa 4 concluída em 2026-12-23: `uv run python scripts/search.py "pergunta"` devolve os k
chunks mais próximos, com pontuação, caminho dos títulos e URL de origem.

Tarefa 5 concluída em 2026-12-28: `uv run python scripts/ask.py "pergunta"` responde com
citações `[n]` e a lista das fontes citadas, e recusa o que não está nas fontes.

Tarefa 6 concluída em 2026-12-28: `uv run python scripts/evaluate.py` roda as 46 perguntas de
`evals/questions.jsonl` na busca vetorial e imprime recall@k e MRR. Baseline por seção:
recall@1 de 0,783, recall@5 de 0,935 e MRR@10 de 0,860. Por documento: recall@5 de 0,978.

Tarefa 7 concluída em 2026-12-28: `uv run python scripts/evaluate.py --mode hybrid` mede a
busca híbrida (textual + vetorial, fundidas com Reciprocal Rank Fusion). Ela ficou abaixo do
baseline: por seção, recall@5 de 0,891 e MRR@10 de 0,731. A busca vetorial continua sendo o
padrão e a híbrida fica como modo opcional (`--mode hybrid` em `search.py` e `evaluate.py`).

Tarefa 8 concluída em 2026-12-29: a busca padrão passou a ser a vetorial com reranking
(`bge-reranker-v2-m3` sobre 20 candidatos). Por seção, recall@5 de 0,978 e MRR@10 de 0,861,
com latência de 565 ms por pergunta (p50). `uv run python scripts/evaluate.py --mode vector`
mede o baseline sem reranking.

Tarefa 9 concluída em 2026-12-29: `uv run uvicorn knowledge_agent.api:app` sobe a API, e
`POST /ask` transmite por Server-Sent Events as fontes, a resposta em pedaços e um fechamento
com as fontes citadas, a latência e os tokens. Nas 46 perguntas, uma por vez: tempo até o
primeiro token de 1,5 s (p50) e 2,3 s (p95); tempo total de 4,7 s (p50) e 11,1 s (p95).

Tarefa 10: README com arquitetura e métricas.

- Escrever o resumo do problema e da solução
- Incluir o diagrama de arquitetura
- Incluir a tabela de métricas antes e depois
- Listar as decisões tomadas e as alternativas descartadas
- Gravar um vídeo curto de demonstração

Pronto quando: alguém que nunca viu o projeto entende em dois minutos o que ele faz e quais
resultados alcançou.
