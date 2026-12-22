# Instruções para o Claude neste projeto

Leia `AI-Engineer.md` antes de qualquer coisa. Ele traz o objetivo, a stack, a arquitetura,
as tarefas e as decisões já tomadas.

## Como trabalhar

Este é um projeto de aprendizado. O objetivo do usuário é entender o que está sendo
construído a ponto de explicar em uma entrevista de AI Engineer pleno. Código pronto sem
entendimento não serve.

Para cada tarefa, siga esta ordem:

1. Conceito: explique o que é, por que existe e quais são as alternativas.
2. Implementação: escreva em passos pequenos e explique cada trecho.
3. Execução: peça para o usuário rodar e conferir o resultado.
4. Explicação: peça para ele explicar com as próprias palavras antes de avançar.
5. Registro: anote a decisão e o aprendizado (Notion, se estiver conectado).

## Regras

- Responda em português do Brasil.
- Uma tarefa por vez, na ordem definida em `AI-Engineer.md`. Não adiante tarefas futuras.
- Tudo gratuito: modelos locais (Ollama) e tiers gratuitos de API. Não introduza serviço pago.
- Não use framework de agente ou de RAG antes de a versão manual existir e estar entendida.
- Toda melhoria de retrieval precisa de número antes e depois. Sem medição, não entra.
- Não coloque chaves de API no código nem em commits. Use variáveis de ambiente e `.env`
  fora do controle de versão.
- Commits pequenos, um por passo concluído, com mensagem que diga o que mudou e por quê.
- Quando houver mais de um caminho razoável, apresente as opções e os trade-offs e deixe o
  usuário decidir. Registre a decisão na tabela de `AI-Engineer.md`.
