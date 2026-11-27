---
id: infraestrutura-engenharia-backend-parte-01
lang: pt-BR
slug: da-infraestrutura-a-engenharia-de-backend-parte-01
title: "Da infraestrutura à engenharia de backend — Parte 01: Arquitetura de software e evolução arquitetural"
description: "Uma abordagem prática sobre arquitetura modular, separação de responsabilidades e evolução para microserviços."
status: draft
created_at: 2026-11-27
updated_at: 2026-11-27
tags: [arquitetura-de-software, backend, microservicos, infraestrutura]
---

# Da infraestrutura à engenharia de backend — Parte 01: Arquitetura de software e evolução arquitetural

*Uma abordagem prática sobre arquitetura modular, separação de responsabilidades e evolução para microserviços, conectando desenvolvimento backend, infraestrutura, redes e sistemas financeiros.*

## 1. Introdução

Recentemente, durante uma entrevista técnica para uma oportunidade de desenvolvimento backend, tive a oportunidade de refletir sobre minha trajetória profissional e sobre como minha experiência em infraestrutura, redes, automação e DevOps tem contribuído para a construção de aplicações mais robustas.

As perguntas abordaram temas como arquitetura de software, FastAPI, PostgreSQL, processamento assíncrono, CI/CD, testes automatizados e observabilidade.

Mais do que avaliar o conhecimento sobre determinadas ferramentas, a conversa trouxe uma questão importante:

**Como transformar conhecimentos de infraestrutura e automação em soluções de software sustentáveis, resilientes e preparadas para produção?**

A partir dessa reflexão, decidi desenvolver uma série de artigos técnicos, compartilhando conceitos, decisões arquiteturais, implementações e aprendizados de três projetos que venho desenvolvendo:

- **InfraPulse:** plataforma de monitoramento HTTP e HTTPS.
- **JC SocialFlow AI:** plataforma de automação multicanal de conteúdo digital, atualmente em desenvolvimento local.
- **JC IA Video:** projeto de geração local de vídeos utilizando inteligência artificial.

Embora esses projetos possuam objetivos diferentes, compartilham desafios relacionados à integração de componentes, gerenciamento de recursos, confiabilidade e evolução arquitetural.

Ao longo desta série, também apresentarei como aplicaria essas competências caso estivesse desenvolvendo soluções para os setores financeiro, de redes e de telecomunicações, considerando suas particularidades e seus desafios operacionais.

Nesta primeira parte, abordarei a arquitetura de software, a separação de responsabilidades e as estratégias que venho adotando para construir aplicações preparadas para evoluir.

## 2. De scripts de automação a sistemas estruturados

Scripts Python são excelentes ferramentas para automatizar tarefas operacionais. Entretanto, conforme uma solução cresce, surgem necessidades que vão além da execução de uma tarefa isolada:

- Controle de concorrência.
- Persistência de dados.
- Tratamento de falhas.
- Exposição de APIs.
- Rastreabilidade.
- Escalabilidade.
- Manutenibilidade.

Essa evolução está presente no desenvolvimento do **InfraPulse**.

O projeto utiliza Python, FastAPI, PostgreSQL e um worker independente para executar verificações de disponibilidade de serviços HTTP e HTTPS.

Sua arquitetura pode ser representada a seguir:

```mermaid
flowchart LR
    Browser[Browser] --> UI[React dashboard / Nginx]
    UI --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    Worker[Monitoring worker] --> DB
    Worker --> Targets[Monitored HTTP services]
    API --> Collector[OpenTelemetry Collector]
    Worker --> Collector
    Collector --> Tempo[Tempo]
    Prometheus --> API
    Prometheus --> Worker
    Prometheus --> Alertmanager
    Grafana --> Prometheus
    Grafana --> Tempo
```

A API concentra as responsabilidades relacionadas ao transporte HTTP, validação de contratos e acesso aos serviços da aplicação.

O worker concentra a execução das verificações de disponibilidade.

Um trecho da composição do worker demonstra essa separação:

```python
await WorkerScheduler(
    settings,
    SQLMonitoringStore(engine),
    HTTPChecker(settings),
    metrics,
    telemetry,
).run(stop)
```

*Fonte: `worker.py`, InfraPulse.*

A decisão de manter o worker independente está registrada em uma Architecture Decision Record (ADR).

Entre suas justificativas está evitar a duplicação de schedulers caso a API seja executada com múltiplos processos Uvicorn.

Essa decisão demonstra que a arquitetura de uma aplicação precisa considerar não apenas sua organização lógica, mas também seu comportamento durante a execução.

## 3. Arquitetura orientada à evolução

No JC SocialFlow AI, adotei uma estratégia de monólito modular com workers independentes, concebida desde o início para permitir uma evolução gradual em direção a uma arquitetura de microserviços.

A arquitetura prevê fronteiras entre diferentes domínios, incluindo identidade, conteúdo, mídia, integrações e publicação.

```mermaid
flowchart TD
    A[FastAPI] --> B[Identidade]
    A --> C[Conteúdo]
    A --> D[Publicação]
    B --> E[(PostgreSQL)]
    C --> E
    D --> E
    D --> F[Redis]
    F --> G[Workers Celery]
    G --> H[Conectores externos]
```

O diagrama representa a arquitetura-alvo do projeto.

Na fase inicial de implementação, desenvolvi a fundação backend, os componentes de identidade, persistência, auditoria e um worker com tarefa diagnóstica.

Os domínios de conteúdo, mídia e publicação fazem parte das próximas etapas de desenvolvimento.

Minha estratégia consiste em iniciar com uma arquitetura monolítica modular, mantendo fronteiras bem definidas, baixo acoplamento e contratos entre os domínios.

Dessa forma, pretendo estabelecer os pontos de extensão necessários para que determinados módulos possam ser extraídos futuramente e transformados em serviços independentes.

```mermaid
flowchart LR
    A[Monólito modular] --> B[Fronteiras de domínio]
    B --> C[Contratos e interfaces]
    C --> D[Extração gradual]
    D --> E[Microserviços independentes]
```

A ideia é reduzir a complexidade operacional no início do desenvolvimento, sem comprometer a capacidade de evolução arquitetural.

Conforme o sistema crescer, pretendo avaliar quais componentes apresentam necessidades específicas de escalabilidade, isolamento de falhas ou implantação independente.

Essa transição também exigirá decisões sobre propriedade dos dados, comunicação entre serviços, consistência distribuída e observabilidade.

O objetivo é construir uma arquitetura preparada para evoluir, em vez de precisar reconstruí-la quando surgirem novas demandas.

## 4. Como aplicaria essa arquitetura ao setor financeiro

Caso estivesse desenvolvendo uma plataforma de processamento de pagamentos, começaria identificando os principais domínios da aplicação:

- Identidade e autorização.
- Contas e clientes.
- Pagamentos.
- Integrações bancárias.
- Conciliação.
- Auditoria.

Inicialmente, avaliaria a adoção de um monólito modular, estabelecendo contratos entre esses domínios e preservando a integridade das operações financeiras.

Separaria o processamento de atividades demoradas, como conciliação e determinadas integrações externas, utilizando workers independentes.

Conforme o volume de operações crescesse, avaliaria a extração dos componentes que apresentassem necessidades específicas de escalabilidade, isolamento ou disponibilidade.

Minha preocupação seria garantir que a evolução arquitetural não comprometesse a consistência dos dados e a rastreabilidade das operações.

## 5. Como aplicaria essa arquitetura a redes e telecomunicações

Caso estivesse desenvolvendo uma plataforma de gerenciamento de redes, organizaria a arquitetura em domínios como:

- Inventário de equipamentos.
- Gerenciamento de interfaces.
- Coleta de telemetria.
- Monitoramento de disponibilidade.
- Provisionamento de configurações.
- Gerenciamento de eventos.

Utilizaria uma API para centralizar as operações de gerenciamento e workers independentes para executar atividades que dependessem da comunicação com equipamentos.

```mermaid
flowchart TD
    A[API de gerenciamento] --> B[Inventário]
    A --> C[Monitoramento]
    A --> D[Provisionamento]
    B --> E[(PostgreSQL)]
    C --> F[Fila de tarefas]
    D --> F
    F --> G[Workers de coleta]
    F --> H[Workers de configuração]
    G --> I[Equipamentos de rede]
    H --> I
```

Minha intenção seria transformar atividades tradicionalmente executadas por scripts isolados em operações gerenciáveis, rastreáveis e sujeitas a políticas de execução.

O desafio deixaria de ser apenas consultar ou configurar um equipamento e passaria a ser gerenciar todo o ciclo de vida dessas operações.

## 6. Conclusão

O desenvolvimento do InfraPulse e do JC SocialFlow AI tem reforçado minha percepção de que decisões arquiteturais precisam considerar tanto a organização do código quanto o comportamento operacional da aplicação.

No InfraPulse, a separação entre API e worker permite estabelecer responsabilidades independentes para o gerenciamento dos serviços e a execução das verificações de disponibilidade.

No JC SocialFlow AI, a adoção de um monólito modular com workers independentes representa uma estratégia para controlar a complexidade inicial e estabelecer condições para uma futura evolução em direção a microserviços.

Nos setores financeiro e de telecomunicações, aplicaria princípios semelhantes, adaptando as decisões arquiteturais aos requisitos de consistência, disponibilidade, rastreabilidade e segurança de cada domínio.

Minha experiência com infraestrutura, redes e automação tem contribuído diretamente para essa visão de engenharia de backend.

Mais do que desenvolver aplicações funcionais, meu objetivo é construir soluções cuja arquitetura permita compreender, operar, manter e evoluir seus componentes de maneira controlada.

## 7. Próximos artigos da série

1. **Arquitetura de software e evolução arquitetural — artigo atual.**
2. FastAPI e APIs REST resilientes.
3. PostgreSQL: integridade de dados e performance.
4. Processamento assíncrono e gerenciamento de recursos.
5. CI/CD, DevSecOps e NetDevOps.
6. Testes automatizados e confiabilidade de sistemas.
7. Observabilidade e trade-offs de engenharia.

Na próxima parte, abordarei como venho utilizando FastAPI, separação de responsabilidades, gerenciamento de dependências e contratos REST, além de estratégias de segurança e resiliência para integrações externas.

## Projetos

- [InfraPulse — GitHub](https://github.com/jacivaldocarvalho/jc-infrapulse)
- **JC SocialFlow AI** — atualmente em desenvolvimento local.
- [JC IA Video — Demonstração](https://www.youtube.com/shorts/SrLoz3rJNZc)
