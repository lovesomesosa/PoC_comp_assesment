# Отчёт об оценке компетенций

| Поле | Значение |
|------|----------|
| **Сотрудник** | dubusster (`DEV-REAL-001`) |
| **Ожидаемый грейд** | Middle |
| **Период оценки** | 2024-03-14 — 2024-05-14 |
| **Дата отчёта** | 2026-06-21 |

---

## Интегральный балл: **40.3 / 100**

```
██████████░░░░░░░░░░░░░░░ 40.3%
```

> **Формула:** `skill_score = min((met_expected + 0.5·met_next) / total_expected, 1.0)`  
> Статус **«meets»** присваивается при `skill_score ≥ 70%`

---

## Сводная таблица навыков

| Навык | Тип | Ожид. уровень | Выполнено | Skill Score | Статус |
|-------|-----|:---:|:---:|:---:|:---:|
| Python | `hard` | 3 (3) | 1/5 | 0.45 | ⚠️ below |
| SQL и реляционные базы данных (PostgreSQL/MySQL) | `hard` | 3 (3) | 2/4 | 0.67 | ⚠️ below |
| Docker | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ low_data |
| REST API Design | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ below |
| Message Brokers (Kafka / RabbitMQ) | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ below |
| Redis / Кэширование | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ below |
| Git | `hard` | 3 (3) | 0/3 | 0.00 | ⚠️ low_data |
| CI/CD | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ low_data |
| Linux | `hard` | 3 (3) | 0/3 | 0.00 | ⚠️ low_data |
| Kubernetes | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ low_data |
| ООП и паттерны проектирования (SOLID, Design Patterns) | `hard` | 3 (3) | 1/3 | 0.50 | ⚠️ below |
| Тестирование (Unit, Integration, E2E) | `hard` | 3 (3) | 1/4 | 0.33 | ⚠️ below |
| Микросервисная архитектура | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ below |
| Code Review и техническая коммуникация | `hard` | 3 (3) | 3/4 | 1.00 | ✅ meets |
| Мониторинг и Observability (Grafana, Prometheus, Logging) | `hard` | 3 (3) | 0/4 | 0.00 | ⚠️ low_data |
| Git Flow / стратегия ветвления | `process` | 3 (3) | 0/6 | 0.00 | ⚠️ low_data |
| Качество коммитов | `process` | 3 (3) | 5/6 | 1.00 | ✅ meets |
| Работа с Pull Request (как автор) | `process` | 3 (3) | 1/7 | 0.50 | ⚠️ low_data |
| Code Review: реакция автора на замечания | `process` | 3 (3) | 1/5 | 0.50 | ⚠️ below |
| Code Review: активность как ревьюер | `process` | 3 (3) | 0/6 | 0.00 | ⚠️ below |
| Своевременность обновления статусов в BPM | `process` | 3 (3) | 1/5 | 1.00 | ⚠️ low_data |
| Соблюдение дедлайнов | `process` | 3 (3) | 3/5 | 1.00 | ✅ meets |
| Качество описания задач в BPM | `process` | 3 (3) | 2/5 | 1.00 | ✅ meets |
| Collaboration and Partnership | `soft` | 2 (2) | 1/6 | 0.33 | ⚠️ below |
| Communication | `soft` | 2 (2) | 0/6 | 0.00 | ⚠️ below |
| Decision Making | `soft` | 2 (2) | 1/6 | 0.17 | ⚠️ below |
| Learning and Professional Development | `soft` | 2 (2) | 1/6 | 0.33 | ⚠️ below |
| Creativity and Innovation | `soft` | 2 (2) | 1/5 | 0.30 | ⚠️ below |
| Leadership and Management | `soft` | 2 (2) | 0/6 | 0.00 | ⚠️ below |

---

## Детальный разбор навыков

### Python (`hard_python`) — 0.45 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **1 / 5** |
| Выполнено (next, бонус ×0.5) | 2 |
| skill\_score | **0.45** |
| Статус | ⚠️ **below** |

> *Использует async/await, Pydantic-модели, dependency injection. Проектирует сервисный слой (services/repositories). Пишет unit и integration тесты (pytest). Использует аннотации типов повсеместно. Оптимизирует запросы (N+1, индексы).*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `py_has_async` | `git_ast` | False | == True | ❌ |
| `py_has_tests_pytest` | `git_files` | True | == True | ✅ |
| `py_has_pydantic` | `git_ast` | False | == True | ❌ |
| `py_type_hints_ratio` | `git_ast` | 30 | ≥ 80 | ❌ |
| `py_arch_comments` | `pr_comments` | — | >= 1 | ❌ |

### SQL и реляционные базы данных (PostgreSQL/MySQL) (`hard_sql_databases`) — 0.67 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **2 / 4** |
| skill\_score | **0.67** |
| Статус | ⚠️ **below** |

> *Использует оконные функции (ROW_NUMBER, LAG, LEAD), CTE, EXPLAIN ANALYZE для анализа планов. Создаёт составные индексы, partial indexes. Знает транзакции, уровни изоляции. Оптимизирует медленные запросы.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `sql_has_window_cte` | `git_ast` | True | == True | ✅ |
| `sql_has_composite_indexes` | `git_commits` | True | == True | ✅ |
| `sql_discusses_perf` | `pr_comments` | — | >= 1 | ❌ |
| `sql_has_partial_indexes` | `git_files` | False | == True | ❌ |

### Docker (`hard_docker`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Оптимизирует образы (multistage build, порядок слоёв, .dockerignore). Настраивает healthcheck, управляет томами и сетями. Знает разницу CMD/ENTRYPOINT. Использует Docker в CI-пайплайне.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `docker_multistage` | `git_files` | — | == True | ❌ |
| `docker_healthcheck` | `git_files` | — | == True | ❌ |
| `docker_dockerignore` | `git_files` | — | == True | ❌ |
| `docker_ci_build` | `ci_files` | — | == True | ❌ |

### REST API Design (`hard_rest_api_design`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

> *Проектирует версионирование API, механизм аутентификации (JWT/OAuth2). Реализует rate limiting, idempotency keys. Документирует контракты API в OpenAPI с примерами. Обеспечивает обратную совместимость при изменениях.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `rest_versioning` | `git_files` | False | == True | ❌ |
| `rest_jwt_or_oauth` | `git_ast` | False | == True | ❌ |
| `rest_contract_tests` | `git_files` | — | == True | ❌ |
| `rest_breaking_change_warning` | `llm_analysis` | False | >= 1 | ❌ |

**LLM-анализ:**

<details>
<summary><code>rest_breaking_change_warning</code> ❌ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** Ни в одном из PR‑описаний или review‑комментариев, связанных с изменением API (добавление upsert, strict параметра, множественных первичных ключей, refactor select и т.д.), нет явного указания на breaking changes. Все изменения представлены как новые функции или рефакторинг без предупреждений о обратной несовместимости.

**Артефакты:** PR#49: description: 'add upsert method', PR#54: description: 'add strict parameter to FastCRUD get method', PR#31: description: 'provide multiple primary key handling', PR#55: description: 'reuse of select method in FastCRUD', PR#28: description: 'add select statement in FastCRUD', review comment PR#49/c0: 'Wouldn't it be better to leverage native SQLAlchemy 2 upset method', review comment PR#31/c5: 'Maybe we should go for a safer (and more explicit) approach here'

</details>

### Message Brokers (Kafka / RabbitMQ) (`hard_message_brokers`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

> *Проектирует схему топиков (партиции, репликация). Реализует dead-letter queue, retry-механизм. Обеспечивает idempotency потребителей. Использует Schema Registry (Avro/Protobuf). Мониторит consumer lag.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `broker_dlq` | `git_files` | False | == True | ❌ |
| `broker_retry` | `git_ast` | False | == True | ❌ |
| `broker_schema_registry` | `git_files` | — | == True | ❌ |
| `broker_consumer_lag_monitoring` | `monitoring` | — | == True | ❌ |

### Redis / Кэширование (`hard_redis_caching`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

> *Использует Redis Pub/Sub для уведомлений. Реализует distributed locks (Redlock). Использует Redis Streams или Sorted Sets для сложных задач (очереди приоритетов, rate limiting, leaderboard). Измеряет cache hit rate.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `redis_pubsub_or_streams` | `git_ast` | False | == True | ❌ |
| `redis_distributed_lock` | `git_ast` | False | == True | ❌ |
| `redis_cache_hit_metric` | `monitoring` | — | == True | ❌ |
| `redis_rate_limiter` | `git_ast` | — | == True | ❌ |

### Git (`hard_git`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 3** |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Использует rebase для поддержания чистой истории. Разрешает сложные конфликты. Активно участвует в code review (комментирует PR коллег). Следует стратегии ветвления (Git Flow / GitHub Flow / Trunk Based).*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `git_rebase_history` | `git_log` | — | >= 70 | ❌ |
| `git_review_comments` | `llm_analysis` | True | >= 5 | ❌ |
| `git_branch_linked_to_issue` | `git_branches` | — | >= 80 | ❌ |

**LLM-анализ:**

<details>
<summary><code>git_review_comments</code> ❌ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** Developer left 6 substantive review comments across PR#49 and PR#31 (c0, c2, c3, c4, c5, c6), exceeding the threshold of 5.

**Артефакты:** PR#49: c0 "Wouldn't it be better to leverage native SQLAlchemy 2 upsert method...", PR#49: c2 "I think this approach will work no matter the backend...", PR#49: c3 "If we use the native upsert on the other hand, we'll definitely have to handle this backend part...", PR#49: c4 "Wondering here if we should also run a get and return it...", PR#31: c5 "Maybe we should go for a safer (and more explicit) approach here...", PR#31: c6 "Could you add type hints and a short description here?"

</details>

### CI/CD (`hard_ci_cd`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Настраивает multi-stage pipeline (build → test → staging → prod). Управляет секретами (Vault, GitHub Secrets). Реализует автоматический деплой (CD). Настраивает кэширование зависимостей в pipeline.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `cicd_multi_stage` | `ci_config` | — | == True | ❌ |
| `cicd_secrets_handling` | `ci_config` | — | == True | ❌ |
| `cicd_auto_deploy` | `ci_config` | — | == True | ❌ |
| `cicd_cache` | `ci_config` | — | == True | ❌ |

### Linux (`hard_linux_admin`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 3** |
| Выполнено (next, бонус ×0.5) | 1 |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Настраивает Nginx как reverse proxy. Понимает сетевые концепции (TCP/IP, DNS, firewall). Анализирует производительность системы (htop, iostat, netstat). Управляет SSH-ключами и настраивает безопасность сервера.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `linux_nginx_config` | `git_files` | — | == True | ❌ |
| `linux_security_hardening` | `git_files` | — | == True | ❌ |
| `linux_network_discussion` | `pr_comments` | — | >= 1 | ❌ |

### Kubernetes (`hard_kubernetes`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Настраивает Ingress, HPA (автoscaling), PersistentVolume. Использует Helm для управления релизами. Настраивает liveness/readiness probes. Отлаживает проблемы (CrashLoopBackOff, OOMKilled).*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `k8s_ingress_hpa` | `git_files` | — | == True | ❌ |
| `k8s_helm_chart` | `git_files` | — | == True | ❌ |
| `k8s_probes` | `git_files` | — | == True | ❌ |
| `k8s_debug_communication` | `llm_analysis` | False | >= 1 | ❌ |

**LLM-анализ:**

<details>
<summary><code>k8s_debug_communication</code> ❌ · уверенность: 96% · источник: GPT-4</summary>

**Обоснование:** Все предоставленные артефакты касаются разработки библиотеки FastCRUD: обсуждения upsert, поддержки составных первичных ключей, параметра strict, метода select и рефакторинга кода. В них нет упоминаний Kubernetes, подов, их падений, логов, анализа причин сбоев или любой связанной с оркестрацией контейнеров тематики. Следовательно, индикатор о том, что в коммуникациях разбираются причины падений подов, не выполняется.

**Артефакты:** PR#49, PR#31, PR#55, PR#54, PR#28, GH-55, GH-54, GH-49, GH-31, GH-28

</details>

### ООП и паттерны проектирования (SOLID, Design Patterns) (`hard_oop_patterns`) — 0.50 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **1 / 3** |
| skill\_score | **0.50** |
| Статус | ⚠️ **below** |

> *Применяет все принципы SOLID осознанно. Использует паттерны: Strategy, Observer, Decorator, Command для решения конкретных задач. Проводит рефакторинг кода коллег с объяснением паттернов. Знает anti-patterns (God Object, Spaghetti Code).*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `oop_pattern_mentions` | `pr_comments` | — | >= 1 | ❌ |
| `oop_refactoring_commits` | `git_commits` | 7 | == True | ✅ |
| `oop_abstract_base_classes` | `git_ast` | False | > 0 | ❌ |

### Тестирование (Unit, Integration, E2E) (`hard_testing`) — 0.33 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **1 / 4** |
| skill\_score | **0.33** |
| Статус | ⚠️ **below** |

> *Применяет TDD или BDD подход. Пишет параметризованные тесты. Использует testcontainers для интеграционных тестов. Настраивает coverage gates в CI (PR не мержится при <70%). Пишет контрактные тесты API.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `test_parametrized` | `git_ast` | 26 | >= 5 | ✅ |
| `test_testcontainers` | `git_files` | False | == True | ❌ |
| `test_coverage_gate` | `ci_config` | — | == True | ❌ |
| `test_contract_tests` | `git_files` | False | == True | ❌ |

### Микросервисная архитектура (`hard_microservices`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

> *Реализует Circuit Breaker, Saga паттерн. Понимает eventual consistency и distributed transactions. Проектирует API Gateway. Использует centralized logging и distributed tracing.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `micro_circuit_breaker` | `git_ast` | — | == True | ❌ |
| `micro_tracing` | `git_files` | — | == True | ❌ |
| `micro_correlation_id` | `git_ast` | False | == True | ❌ |
| `micro_eventual_consistency_discussion` | `llm_analysis` | False | >= 1 | ❌ |

**LLM-анализ:**

<details>
<summary><code>micro_eventual_consistency_discussion</code> ❌ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** В предоставленных артефактах нет упоминаний eventual consistency или компенсирующих транзакций; обсуждения касаются upsert, первичных ключей, строгого get и т.д.

</details>

### Code Review и техническая коммуникация (`hard_code_review_comms`) — 1.00 ✅

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **3 / 4** |
| skill\_score | **1.00** |
| Статус | ✅ **meets** |

> *Проводит качественное ревью (проверяет архитектуру, безопасность, производительность). Пишет конструктивные комментарии с примерами кода. Ведёт технические обсуждения в командных чатах. Документирует технические решения.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `cr_arch_comments_8` | `pr_comments` | — | >= 8 | ❌ |
| `cr_comments_arch_sec_perf` | `llm_analysis` | True | >= 1 | ✅ |
| `cr_technical_docs` | `llm_analysis` | True | == True | ✅ |
| `cr_initiates_discussions` | `llm_analysis` | True | >= 1 | ✅ |

**LLM-анализ:**

<details>
<summary><code>cr_comments_arch_sec_perf</code> ✅ · уверенность: 96% · источник: GPT-4</summary>

**Обоснование:** Several review comments discuss architectural decisions (e.g., using native SQLAlchemy upsert vs manual check, handling multiple primary keys) and performance trade‑offs (e.g., potential performance gains vs added complexity). These satisfy the requirement of at least one comment concerning architecture, security, or performance.

**Артефакты:** PR#49 / c0: Wouldn't it be better to leverage native SQLAlchemy 2 [upsert method]..., PR#49 / c3: If we use the native `upsert` on the other hand, we'll definitely have to handle this backend part. We might get more performance, but we'll need to manage a lot more complexity., PR#31 / c5: Maybe we should go for a safer (and more explicit) approach here... (discusses robust primary‑key type handling)

</details>

<details>
<summary><code>cr_technical_docs</code> ✅ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** Наличие README.md и архитектурных решений (ADR) свидетельствует о наличии собственных технических документов.

**Артефакты:** README.md, ADR

</details>

<details>
<summary><code>cr_initiates_discussions</code> ✅ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** The developer actively starts technical conversations in review comments, asking questions, proposing alternatives, and responding to peers (e.g., PR#49 comments c0‑c4 discussing upsert implementation, PR#31 comments c5‑c6 suggesting code improvements and type hints). These actions show initiation of technical discussions in corporate chat contexts.

**Артефакты:** PR#49, PR#31, PR#55, PR#54, PR#49, PR#28

</details>

### Мониторинг и Observability (Grafana, Prometheus, Logging) (`hard_monitoring`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `hard` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 4** |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Создаёт Grafana-дашборды для своих сервисов. Настраивает алерты (PagerDuty, Slack). Реализует distributed tracing (OpenTelemetry). Анализирует производительность по метрикам (p50, p95, p99 latency).*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `mon_grafana_dashboards` | `git_files` | — | == True | ❌ |
| `mon_alerts` | `git_files` | — | == True | ❌ |
| `mon_opentelemetry` | `git_ast` | — | == True | ❌ |
| `mon_metric_analysis` | `llm_analysis` | False | >= 1 | ❌ |

**LLM-анализ:**

<details>
<summary><code>mon_metric_analysis</code> ❌ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** В предоставленных артефактах нет упоминаний конкретных метрик (например, latency, error rate, QPS, CPU usage) при анализе проблем или обсуждении изменений; все комментарии и описания PR касаются функциональности кода, а не метрик производительности или наблюдаемости.

</details>

### Git Flow / стратегия ветвления (`proc_git_branching`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 6** |
| skill\_score | **0.00** |
| Статус | ⚠️ **low_data** |

> *Строго соблюдает стратегию ветвления. Имена веток содержат ID задачи из BPM. Своевременно удаляет ветки. Использует разные типы веток (feature, fix, hotfix) по назначению. Rebase вместо merge для чистоты истории.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `branch_correct_prefix_ratio_l3` | `git_branches` | 0.0 | ≥ 90 | ❌ |
| `branch_bpm_id_ratio` | `git_branches` | 0.0 | ≥ 80 | ❌ |
| `branch_dead_branches_l3` | `git_branches` | — | == 0 | ❌ |
| `branch_merge_to_deletion_median_hours` | `git_branches` | — | ≤ 24 | ❌ |
| `branch_prefix_types_used` | `git_branches` | — | >= 2 | ❌ |
| `branch_rebase_ratio` | `git_log` | — | ≥ 70 | ❌ |

### Качество коммитов (`proc_commit_quality`) — 1.00 ✅

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **5 / 6** |
| Выполнено (next, бонус ×0.5) | 2 |
| skill\_score | **1.00** |
| Статус | ✅ **meets** |

> *Коммиты атомарны и логичны. Сообщения следуют Conventional Commits (тип: область: описание). Нет WIP в финальных ветках. История позволяет построить осмысленный changelog.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `commit_conventional_ratio` | `git_commits` | 94.9 | ≥ 70 | ✅ |
| `commit_stoplist_ratio_l3` | `git_commits` | 0.0 | == 0 | ✅ |
| `commit_median_files_changed_l3` | `git_diff_stats` | 1 | ≤ 5 | ✅ |
| `commit_large_diff_ratio_l3` | `git_diff_stats` | — | < 5 | ❌ |
| `commit_wip_commits` | `git_commits` | 0 | == 0 | ✅ |
| `commit_subject_length_ratio` | `git_commits` | 87.2 | ≥ 60 | ✅ |

### Работа с Pull Request (как автор) (`proc_pull_request_authoring`) — 0.50 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **1 / 7** |
| skill\_score | **0.50** |
| Статус | ⚠️ **low_data** |

> *Каждый PR: описание по структуре (что / зачем / как проверить), ссылка на задачу, зелёный CI, разумный размер. Автор отвечает на замечания в тот же рабочий день. Draft PR используется для ранней обратной связи.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `pr_description_structured_ratio` | `pull_requests` | — | ≥ 90 | ❌ |
| `pr_bpm_link_ratio_l3` | `pull_requests` | 0.0 | == 100 | ❌ |
| `pr_median_lines_changed_l3` | `pull_requests` | 86 | ≤ 250 | ✅ |
| `pr_large_500_ratio` | `pull_requests` | — | < 10 | ❌ |
| `pr_red_ci_ratio_l3` | `ci_pipeline_status` | — | == 0 | ❌ |
| `pr_author_response_hours_l3` | `llm_analysis` | — | ≤ 4 | ❌ |
| `pr_draft_pr_usage` | `pull_requests` | — | >= 1 | ❌ |

**LLM-анализ:**

<details>
<summary><code>pr_author_response_hours_l3</code> ❌ · уверенность: 20% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts contain only the text of review comments and PR descriptions, but no timestamps or timing information that would allow calculation of the author's response time to each comment. Without timestamps, the median response time cannot be determined, so we cannot confirm whether it is ≤ 4 hours.

**Артефакты:** PR#49, PR#31, PR#55, PR#54, PR#28

</details>

### Code Review: реакция автора на замечания (`proc_code_review_as_author`) — 0.50 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **1 / 5** |
| skill\_score | **0.50** |
| Статус | ⚠️ **below** |

> *Автор явно резолвит каждый комментарий (commit + reply или обоснованный отказ). Оспаривает замечания аргументированно. PR приходит подготовленным — мало циклов ревью.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `cra_response_time_hours_l3` | `pr_comments` | — | ≤ 4 | ❌ |
| `cra_review_cycles_median_l3` | `pr_review_cycles` | — | == 1 | ❌ |
| `cra_ignored_comments_ratio_l3` | `llm_analysis` | False | < 5 | ✅ |
| `cra_first_cycle_merge_ratio` | `pr_reviews` | — | ≥ 40 | ❌ |
| `cra_disagreement_comments_count` | `llm_analysis` | False | >= 1 | ❌ |

**LLM-анализ:**

<details>
<summary><code>cra_ignored_comments_ratio_l3</code> ✅ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** Из 7 комментариев автора в PR#49 и PR#31 только 2 (c1 и c6) не содержат явного ответа или пояснения, что составляет ~29% > 5%.

**Артефакты:** PR#49 / c1: "@dubusster @igorbenav any thoughts gentlemen?", PR#31 / c6: "Could you add type hints and a short description here?"

</details>

<details>
<summary><code>cra_disagreement_comments_count</code> ❌ · уверенность: 80% · источник: GPT-4</summary>

**Обоснование:** В предоставленных артефактах нет видимых ответов автора на ревью-комментарии, которые были бы длиннее 50 символов и не сопровождались коммитом‑исправлением. Все показанные комментарии (например, PR#49/c0‑c4, PR#31/c5‑c6) представляют собой замечания ревьюеров, а ответы автора на них отсутствуют.

**Артефакты:** PR#49, PR#31

</details>

### Code Review: активность как ревьюер (`proc_code_review_as_reviewer`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **0 / 6** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

> *Активный ревьюер: комментарии содержательны (указывают причину + предлагают альтернативу), покрывают архитектуру / безопасность / производительность помимо стиля. Своевременно реагирует на re-review.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `crr_prs_reviewed_count_l3` | `pr_reviews` | 0 | ≥ 6 | ❌ |
| `crr_deep_comments_median` | `llm_analysis` | True | ≥ 3 | ❌ |
| `crr_long_comments_ratio` | `llm_analysis` | True | ≥ 60 | ❌ |
| `crr_first_response_hours_l3` | `pr_reviews` | — | ≤ 4 | ❌ |
| `crr_re_review_response_hours` | `pr_reviews` | — | ≤ 4 | ❌ |
| `crr_bug_arch_found_count` | `pr_reviews` | — | >= 2 | ❌ |

**LLM-анализ:**

<details>
<summary><code>crr_deep_comments_median</code> ❌ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** PR#49 has 4 substantive comments (>50 chars) and PR#31 has 2; median of [2,4] is 3, meeting the threshold ≥3.

**Артефакты:** PR#49: comment: Wouldn't it be better to leverage native SQLAlchemy 2 [upsert method, PR#49: comment: I think this approach will work no matter the backend since we're manually checking whether the row exists, PR#31: comment: Maybe we should go for a safer (and more explicit) approach here, something like:

</details>

<details>
<summary><code>crr_long_comments_ratio</code> ❌ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** Out of 17 total comments (review comments, task comments, PR descriptions), only one comment ('@dubusster @igorbenav any thoughts gentlemen?') is shorter than 50 characters (~42). All other 16 comments exceed 50 characters, giving a ratio of 16/17 ≈ 94% which meets the ≥60% threshold.

**Артефакты:** PR#49/c1: '@dubusster @igorbenav any thoughts gentlemen?', PR#49/c0: 'Wouldn't it be better to leverage native SQLAlchemy 2 [upsert method]...' (clearly >50 chars)

</details>

### Своевременность обновления статусов в BPM (`proc_bpm_status_hygiene`) — 1.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **1 / 5** |
| skill\_score | **1.00** |
| Статус | ⚠️ **low_data** |

> *BPM всегда актуален. Статусы переводятся в день фактического изменения. Блокеры фиксируются с описанием причины. Задачи не провисают.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `bpm_status_transition_delay_hours_l3` | `bpm_task_history` | — | ≤ 2 | ❌ |
| `bpm_stuck_tasks_count_l3` | `bpm_task_history` | 0 | == 0 | ✅ |
| `bpm_merge_to_done_delay_hours_l3` | `bpm_task_history` | — | ≤ 4 | ❌ |
| `bpm_comment_on_stuck_ratio_l3` | `bpm_comments` | — | == 100 | ❌ |
| `bpm_blocker_field_filled_ratio` | `bpm_task_fields` | — | ≥ 80 | ❌ |

### Соблюдение дедлайнов (`proc_deadline_adherence`) — 1.00 ✅

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **3 / 5** |
| Выполнено (next, бонус ×0.5) | 1 |
| skill\_score | **1.00** |
| Статус | ✅ **meets** |

> *Задачи закрываются в срок систематически. Риски сигнализируются заблаговременно (≥ 1 день до дедлайна). Декомпозиция реалистична. Блокеры эскалируются немедленно.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `deadline_late_tasks_ratio_l3` | `bpm_task_history` | 0.0 | < 10 | ✅ |
| `deadline_early_warning_ratio` | `bpm_comments` | 100.0 | ≥ 80 | ✅ |
| `deadline_median_late_hours` | `bpm_task_history` | — | ≤ 4 | ❌ |
| `deadline_estimate_accuracy_ratio_l3` | `bpm_estimates` | — | < 15 | ❌ |
| `deadline_unresolved_blockers` | `bpm_comments` | 0 | == 0 | ✅ |

### Качество описания задач в BPM (`proc_bpm_task_description_quality`) — 1.00 ✅

| Метрика | Значение |
|---------|----------|
| Тип навыка | `process` |
| Ожидаемый уровень | 3 (3) |
| Выполнено (expected) | **2 / 5** |
| skill\_score | **1.00** |
| Статус | ✅ **meets** |

> *Задачи содержат полное описание, DoD, корректные метаданные (приоритет, компонент, оценку), связи с зависимыми задачами. Разработчик обновляет задачи при изменении требований.*

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `task_desc_long_ratio` | `bpm_tasks` | 100.0 | ≥ 80 | ✅ |
| `task_meta_complete_ratio` | `bpm_task_fields` | 100.0 | ≥ 80 | ✅ |
| `task_dod_length_ratio` | `bpm_tasks` | — | ≥ 70 | ❌ |
| `task_link_present_ratio_l3` | `bpm_links` | — | ≥ 60 | ❌ |
| `task_updated_after_clarification_count` | `bpm_task_history` | — | >= 1 | ❌ |

### Collaboration and Partnership (`soft_collaboration`) — 0.33 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `soft` |
| Ожидаемый уровень | 2 (2) |
| Выполнено (expected) | **1 / 6** |
| skill\_score | **0.33** |
| Статус | ⚠️ **below** |

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `CP-M-1` | `llm_analysis` | — | == "yes" | ❌ |
| `CP-M-2` | `llm_analysis` | — | == "yes" | ❌ |
| `CP-M-3` | `llm_analysis` | True | == "yes" | ❌ |
| `CP-M-4` | `llm_analysis` | — | == "yes" | ❌ |
| `CP-M-5` | `llm_analysis` | True | == "yes" | ❌ |
| `CP-M-llm` | `llm_analysis` | True | == True | ✅ |

**LLM-анализ:**

<details>
<summary><code>CP-M-1</code> ❌ · уверенность: 30% · источник: GPT-4</summary>

**Обоснование:** No artifacts show developer initiating synchronization with frontend, QA, or DevOps teams; all PR descriptions, review comments, task comments, and commit messages focus solely on internal code changes without mention of cross-team coordination.

</details>

<details>
<summary><code>CP-M-2</code> ❌ · уверенность: 30% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts consist mainly of technical PR descriptions, code review comments, and task comments that focus on implementation details, refactoring, and feature additions. There is no explicit evidence of the developer explaining technical limitations or trade-offs to non‑technical colleagues such as analysts or managers, nor any discussion of translating constraints for business stakeholders.

**Артефакты:** No explicit explanation of technical limits to non‑technical colleagues found in PR#55, PR#54, PR#49, PR#31, PR#28 or associated review comments

</details>

<details>
<summary><code>CP-M-3</code> ❌ · уверенность: 78% · источник: GPT-4</summary>

**Обоснование:** The developer engages in technical discussions, considers alternative approaches, and responds to feedback. In PR#49, a reviewer questioned using native SQLAlchemy upsert; the developer and others discussed trade-offs, showing willingness to listen and weigh arguments. In PR#31, reviewers suggested a safer implementation and added type hints; the developer acknowledged the feedback (implicitly via the checklist and subsequent updates) and refined the solution. These exchanges demonstrate constructive resolution of disagreements through argumentation, listening, and reaching agreement.

**Артефакты:** PR#49: comment c0 – "Wouldn't it be better to leverage native SQLAlchemy 2 [upsert method]?", PR#49: comment c1 – "@dubusster @igorbenav any thoughts gentlemen?", PR#31: comment c5 – suggestion for safer approach with explicit type handling, PR#31: comment c6 – request for type hints and short description

</details>

<details>
<summary><code>CP-M-4</code> ❌ · уверенность: 30% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts contain no explicit mention of onboarding new developers, answering their questions, or helping them understand the codebase without irritation. While there are review comments and discussions (e.g., PR#49 and PR#31) showing collaboration and code review participation, none demonstrate mentoring or onboarding activities specific to newcomers.

**Артефакты:** PR#49: comment thread where @dubusster @igorbenav are asked for thoughts, PR#31: review comments suggesting code improvements and requesting type hints

</details>

<details>
<summary><code>CP-M-5</code> ❌ · уверенность: 86% · источник: GPT-4</summary>

**Обоснование:** The developer consistently shows awareness of how changes affect other parts of the system and other teams. In PR#54 they added a `strict` parameter to the `get` method but kept its default as `False` to preserve existing behaviour, explicitly noting they did not want to disturb current usage. In PR#49 they engaged in a review discussion about whether to use native SQLAlchemy upsert, weighing backend compatibility, performance, and complexity, and considered providing separate handlers for different databases. In PR#31 reviewers suggested a safer, more explicit approach for handling primary key types, and the developer acknowledged the feedback, indicating willingness to improve the solution for broader usability. These examples demonstrate that decisions are made with consideration of downstream consumers and API stability, not just the immediate service.

**Артефакты:** PR#54: added strict parameter with default false to not disturb current behaviour, PR#49: review discussion about native SQLAlchemy upsert, backend compatibility, and performance trade‑offs, PR#31: reviewer comments proposing safer primary‑key type handling and developer’s acknowledgment, PR#55: refactor reusing existing `select` method to reduce duplication without breaking existing flow

</details>

<details>
<summary><code>CP-M-llm</code> ✅ · уверенность: 80% · источник: GPT-4</summary>

**Обоснование:** The developer actively engages with teammates in PR discussions, tags colleagues for input, and considers alternative approaches (e.g., PR#49 comments where they ask @dubusster @igorbenav for thoughts and discuss trade‑offs). This shows initiative in coordination and resolving design contradictions at the task level without escalation, indicating understanding of others' goals and building working relationships.

**Артефакты:** PR#49 / c0, PR#49 / c1, PR#31 / c5, PR#31 / c6

</details>

### Communication (`soft_communication`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `soft` |
| Ожидаемый уровень | 2 (2) |
| Выполнено (expected) | **0 / 6** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `CM-M-1` | `llm_analysis` | — | == "yes" | ❌ |
| `CM-M-2` | `llm_analysis` | — | == "yes" | ❌ |
| `CM-M-3` | `llm_analysis` | True | == "yes" | ❌ |
| `CM-M-4` | `llm_analysis` | True | == "yes" | ❌ |
| `CM-M-5` | `llm_analysis` | False | == "yes" | ❌ |
| `CM-M-llm` | `llm_analysis` | False | == True | ❌ |

**LLM-анализ:**

<details>
<summary><code>CM-M-1</code> ❌ · уверенность: 20% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts consist only of PR descriptions, review comments, task comments, and commit messages. No ADR, README, wiki, or other technical documentation excerpts are present to assess whether a new developer could understand the context and solution without additional questions. Since there is no evidence of technical documentation quality, we cannot confirm the indicator is met.

**Артефакты:** No ADR/README/wiki content found in the supplied artifacts

</details>

<details>
<summary><code>CM-M-2</code> ❌ · уверенность: 30% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts (PR descriptions, commit messages, review comments, task comments) demonstrate strong written communication skills—clear explanations of changes, rationale, and testing—but they contain no information about the developer's ability to deliver an unprepared tech talk or internal demo. Oral presentation ability cannot be inferred from written artifacts alone, so we cannot confirm the indicator.

**Артефакты:** PR#55: refactor: :recycle: reuse of select method in FastCRUD, PR#54: feat: :sparkles: add strict parameter to FastCRUD `get` method, PR#49: feat: ✨ add upsert method in FastCRUD class, PR#31: feat: ✨ add multiple primary keys support, PR#28: feat: :sparkles: add select statement in FastCRUD

</details>

<details>
<summary><code>CM-M-3</code> ❌ · уверенность: 95% · источник: GPT-4</summary>

**Обоснование:** Code review comments consistently include explanations for suggestions, not just directives. Examples: PR#49/c0 explains why leveraging native SQLAlchemy upsert may be justified; PR#49/c2 explains why the current approach works across backends; PR#49/c3 discusses trade‑offs of native upsert; PR#49/c4 notes the impact of an extra GET query; PR#31/c5 proposes a safer approach with rationale; PR#31/c6 asks for type hints with a clear purpose. No comments were found that merely said 'перепиши' without justification.

**Артефакты:** PR#49/c0: Wouldn't it be better to leverage native SQLAlchemy 2 upsert method..., PR#49/c2: I think this approach will work no matter the backend since we're manually checking whether the row exists..., PR#49/c3: If we use the native upsert on the other hand, we'll definitely have to handle this backend part..., PR#49/c4: Wondering here if we should also run a get and return it, we currently don't do it with update..., PR#31/c5: Maybe we should go for a safer (and more explicit) approach here..., PR#31/c6: Could you add type hints and a short description here? The code itself is self-documenting...

</details>

<details>
<summary><code>CM-M-4</code> ❌ · уверенность: 86% · источник: GPT-4</summary>

**Обоснование:** Разработчик активно поднимает потенциальные проблемы и предлагает решения, не дожидаясь критических моментов. В PR#54 он добавил параметр `strict` к методу `get`, чтобы явно сигнализировать о случаях, когда фильтр возвращает несколько записей, тем самым предотвращая вводящее в заблуждение поведение. В PR#49 он инициировал дискуссию о использовании нативного upsert в SQLAlchemy, выслушал замечания оbackend‑специфичности и сложности, что показывает готовность обсуждать риски без излишней паники. Аналогично, в PR#31 ревьюеры предложили более безопасный подход к обработке составных первичных ключей, и разработчик вовлёкся в обсуждение, рассматривая улучшения. Эти примеры демонстрируют своевременное escalation проблем и сбалансированную реакцию.

**Артефакты:** PR#54: Description about adding `strict` parameter to avoid misleading results when multiple rows match, PR#49: Review comment c0 discussing native SQLAlchemy upsert, backend concerns and complexity, PR#31: Review comment c5 suggesting safer approach for primary key type handling

</details>

<details>
<summary><code>CM-M-5</code> ❌ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** Все предоставленные артефакты (описания PR, комментарии к ревью, коммиты и задачи) сосредоточены на технических деталях изменений: повторное использование метода select, добавление параметра strict, реализация upsert, поддержка составных первичных ключей и т.д. В них отсутствуют формулировки, связывающие технические решения с бизнес-последствиями (например, сроки, влияние на надёжность, снижение количества багов, ускорение выхода функций). Нет упоминаний встреч с product/бизнесом или обсуждения влияния на продуктовые метрики. Следовательно, разработчик не демонстрирует привычку излагать технические решения через бизнес-влияние.

**Артефакты:** PR#55: refactor: :recycle: reuse of select method in FastCRUD, PR#54: feat: :sparkles: add strict parameter to FastCRUD `get` method, PR#49: feat: ✨ add upsert method in FastCRUD class, PR#31: feat: ✨ add multiple primary keys support, PR#28: feat: :sparkles: add select statement in FastCRUD

</details>

<details>
<summary><code>CM-M-llm</code> ❌ · уверенность: 70% · источник: GPT-4</summary>

**Обоснование:** The developer consistently writes clear, technical PR descriptions and engages in structured technical discussions (e.g., review comments on PR#49 and PR#31 showing reasoned debate and suggestions). However, there is no evidence of adapting the same information for a non‑technical audience (e.g., user‑focused documentation, explanations to product stakeholders). Thus the criterion of audience‑adapted communication is not fully satisfied.

**Артефакты:** PR#55, PR#54, PR#49, PR#31, PR#28, PR#49/c0, PR#49/c1, PR#31/c5, PR#31/c6

</details>

### Decision Making (`soft_decision_making`) — 0.17 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `soft` |
| Ожидаемый уровень | 2 (2) |
| Выполнено (expected) | **1 / 6** |
| skill\_score | **0.17** |
| Статус | ⚠️ **below** |

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `DM-M-1` | `llm_analysis` | False | == "yes" | ❌ |
| `DM-M-2` | `llm_analysis` | False | == "yes" | ❌ |
| `DM-M-3` | `llm_analysis` | True | == "yes" | ❌ |
| `DM-M-4` | `llm_analysis` | True | == "yes" | ❌ |
| `DM-M-5` | `llm_analysis` | True | == "yes" | ❌ |
| `DM-M-llm` | `llm_analysis` | True | == True | ✅ |

**LLM-анализ:**

<details>
<summary><code>DM-M-1</code> ❌ · уверенность: 60% · источник: GPT-4</summary>

**Обоснование:** The developer's PR descriptions focus on what was changed and why, but none explicitly list alternative solutions or decision criteria before choosing the implemented approach. While review comments (e.g., PR#49/c0 suggesting native SQLAlchemy upsert, PR#31/c5 proposing a safer explicit method) discuss alternatives, the developer does not document having considered or compared those options in the PR description, checklist, or commit messages. Thus, the indicator of explicitly formulating alternatives and criteria is not satisfied.

**Артефакты:** PR#49: review comment c0 – "Wouldn't it be better to leverage native SQLAlchemy 2 upsert method?", PR#31: review comment c5 – "Maybe we should go for a safer (and more explicit) approach here...", PR#54: description – adds strict parameter without mentioning alternatives, PR#55: description – refactor to reuse select method without alternative discussion, PR#28: description – adds select method without alternative discussion

</details>

<details>
<summary><code>DM-M-2</code> ❌ · уверенность: 82% · источник: GPT-4</summary>

**Обоснование:** The developer provides clear PR descriptions explaining what was changed and why (e.g., PR#55 refactor to reuse select method, PR#54 adding strict parameter to avoid misleading results, PR#49 adding upsert method). However, none of the artifacts mention recording these decisions in an Architecture Decision Record (ADR) or any equivalent decision‑log format. There are no links to ADR files, no separate decision documentation, and no explicit statement that the rationale is being stored for future reference beyond the PR description. Therefore, the indicator that key technical decisions are documented in an ADR or analogue is not satisfied.

**Артефакты:** PR#55: refactor: :recycle: reuse of select method in FastCRUD, PR#54: feat: :sparkles: add strict parameter to FastCRUD `get` method, PR#49: feat: ✨ add upsert method in FastCRUD class, PR#31: feat: ✨ add multiple primary keys support, PR#28: feat: :sparkles: add select statement in FastCRUD

</details>

<details>
<summary><code>DM-M-3</code> ❌ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** В описании PR#54 разработчик явно указывает компромисс: добавлен параметр `strict` для обнаружения множественных результатов, но оставлен по умолчанию `False`, чтобы не нарушать существующее поведение («strict is by default on False to not disturb current behaviour»). Это четкое указание того, что приобретаем (возможность строгой проверки) и что теряем/рискуем (потенциальное изменение поведения при изменении значения по умолчанию).

**Артефакты:** PR#54: This PR aims to add a parameter `strict` to FastCRUD `get` method. … strict is by default on False to not disturb current behaviour 😄

</details>

<details>
<summary><code>DM-M-4</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** Разработчик регулярно вводит новые функции, несмотря на отсутствие идеального решения: в PR#54 добавил параметр strict к get‑методу, осознавая, что текущее поведение может вводить в заблуждение, но не стал ждать полной доработки API; в PR#49 реализовал собственный upsert, обсуждая в комментариях, что идеального backend‑agnostic конструкта в SQLAlchemy пока нет, но решил продолжить с текущим подходом, оставив возможность будущей ревизии; в PR#31 при реализации поддержки составных первичных ключей учёл замечания ревью о более безопасном подходе, но всё же двинулся вперёд, демонстрируя готовность iterировать решение по мере получения обратной связи. Эти примеры показывают принятие решений при неполной информации без блокировки, а также открытость к корректировкам при появлении новых данных.

**Артефакты:** PR#54: add strict parameter to FastCRUD `get` method, PR#49: add upsert method in FastCRUD class (discussion about native SQLAlchemy upsert), PR#31: add multiple primary keys support (review comment suggesting safer approach)

</details>

<details>
<summary><code>DM-M-5</code> ❌ · уверенность: 80% · источник: GPT-4</summary>

**Обоснование:** The developer consistently shows ownership of decisions: in PR#54 they added a `strict` parameter to prevent silent misleading results and included tests to cover the new behavior; in PR#31 they acknowledged the current implementation is 'a bit hacky' and suggested improvements, indicating they accept responsibility for code quality; in PR#49 they engaged in a detailed discussion about trade-offs of their upsert approach versus native SQLAlchemy upsert, demonstrating they consider consequences and alternatives rather than deflecting blame. These examples reflect accountability for the outcomes of their technical choices.

**Артефакты:** PR#54: description adds strict parameter to avoid misleading results and includes tests, PR#31: review comment notes the code is 'a bit hacky' and suggests improvement, PR#49: review discussion weighs native upsert vs manual approach, showing consideration of consequences

</details>

<details>
<summary><code>DM-M-llm</code> ✅ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** The developer consistently makes independent technical decisions (e.g., adding a strict parameter to get, implementing upsert, adding select and multi‑PK support), documents the rationale and trade‑offs in PR descriptions, and engages with review feedback to take responsibility for outcomes (addressing concerns about backend‑agnostic upsert, suggesting safer approaches for PK handling).

**Артефакты:** PR#55, PR#54, PR#49, PR#31, PR#28, PR#49/c0, PR#49/c1, PR#49/c2, PR#49/c3, PR#31/c5, PR#31/c6

</details>

### Learning and Professional Development (`soft_learning`) — 0.33 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `soft` |
| Ожидаемый уровень | 2 (2) |
| Выполнено (expected) | **1 / 6** |
| Выполнено (next, бонус ×0.5) | 1 |
| skill\_score | **0.33** |
| Статус | ⚠️ **below** |

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `LPD-M-1` | `llm_analysis` | — | == "yes" | ❌ |
| `LPD-M-2` | `llm_analysis` | True | == "yes" | ❌ |
| `LPD-M-3` | `llm_analysis` | False | == "yes" | ❌ |
| `LPD-M-4` | `llm_analysis` | — | == "yes" | ❌ |
| `LPD-M-5` | `llm_analysis` | True | == "yes" | ❌ |
| `LPD-M-llm` | `llm_analysis` | True | == True | ✅ |

**LLM-анализ:**

<details>
<summary><code>LPD-M-1</code> ❌ · уверенность: 30% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts contain only descriptions of code changes, review comments, and task updates. None of them mention a structured development plan agreed with a team lead, specific goals, deadlines, or measurable outcomes. Without explicit evidence of such a plan, we cannot affirm the indicator.

**Артефакты:** PR#55: refactor: reuse of select method in FastCRUD, PR#54: feat: add strict parameter to FastCRUD `get` method, PR#49: feat: add upsert method in FastCRUD class, PR#31: feat: add multiple primary keys support, PR#28: feat: add select statement in FastCRUD

</details>

<details>
<summary><code>LPD-M-2</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** Разработчик последовательно изучал новые возможности FastCRUD и сразу применял их в продукте. После добавления метода `select` в PR#28 он в PR#55 рефакторил существующие методы (`get`, `get_multi`, `get_multi_by_cursor`) для использования этого `select`, тем самым перенося знания о новом паттерне в код. В PR#54 он изучил проблему неявного возврата первой записи при дубликатах и реализовал параметр `strict`, применяя полученное знание о более строгой фильтрации. В PR#49, после знакомства с паттерном upsert, он добавил метод `upsert` в FastCRUD, а в PR#31, изучив поддержку составных первичных ключей, внедрил её в эндпоинты и базовый CRUD. Каждый PR сопровождается тестами и описанием, подтверждающим, что новые знания были непосредственно внесены в продукт.

**Артефакты:** PR#55: refactor: :recycle: reuse of select method in FastCRUD, PR#28: feat: :sparkles: add select statement in FastCRUD, PR#54: feat: :sparkles: add strict parameter to FastCRUD `get` method, PR#49: feat: ✨ add upsert method in FastCRUD class, PR#31: feat: ✨ add multiple primary keys support

</details>

<details>
<summary><code>LPD-M-3</code> ❌ · уверенность: 80% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts contain only code-related contributions (PRs adding features, refactors, upsert, strict parameter, multiple PK support) and review comments discussing implementation details. There is no mention of conducting internal tech talks, writing internal articles, or creating guides that the team reads and uses.

**Артефакты:** No evidence of tech talks or internal articles found in PR#55, PR#54, PR#49, PR#31, PR#28 descriptions or review comments

</details>

<details>
<summary><code>LPD-M-4</code> ❌ · уверенность: 30% · источник: GPT-4</summary>

**Обоснование:** В предоставленных артефактах нет явных примеров, где разработчик оставляет конструктивную обратную связь junior-коллегам по их коду или решениям. Все доступные комментарии к code review (например, на PR#49 и PR#31) представляют собой технические дискуссии о реализации функций, но не указывают на то, что комментарии адресованы менее опытным коллегам или носят наставнический характер. Нет упоминаний о менторской обратной связи, систематических ревью junior-кода или инициативной помощи новичкам.

**Артефакты:** PR#49: review comments (technical discussion about upsert implementation), PR#31: review comments (suggestions about code safety and type hints), GH-55, GH-54, GH-49, GH-31, GH-28: task descriptions contain only PR summaries, no feedback to juniors

</details>

<details>
<summary><code>LPD-M-5</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** The developer repeatedly proposes new features or changes, explains the motivation, anticipates drawbacks, and defends their approach in review discussions. In PR#54 they argue that a `strict` flag is needed to avoid silently returning the first duplicate record, providing a clear use‑case and example. In PR#49 they advocate for a manual upsert implementation, responding to reviewer concerns about backend‑agnostic SQLAlchemy upsert by explaining why their approach works across databases and discussing trade‑offs. In PR#31 they defend the current monkey‑patch solution for multiple primary keys, acknowledge its hackiness, and suggest concrete improvements (e.g., extracting a `_get_python_type` helper) while still advocating for the change. These instances show the developer forming and arguing their own viewpoint on the team's technological evolution.

**Артефакты:** PR#54: description explains why strict parameter is needed to avoid misleading results, PR#49: review comment c0/questions about native SQLAlchemy upsert and developer's response defending manual approach, PR#31: review comment c5/c6 suggesting safer approach and developer's acknowledgment plus proposal for refactor, PR#55: refactor rationale shows initiative to improve code reuse, PR#31: description outlines vision for multiple primary key support in endpoint creator

</details>

<details>
<summary><code>LPD-M-llm</code> ✅ · уверенность: 90% · источник: GPT-4</summary>

**Обоснование:** The developer consistently adds new features and refactors code (PR#55 reuse of select method, PR#54 strict parameter, PR#49 upsert, PR#31 multiple PK support, PR#28 select method), demonstrating systematic learning and application of new knowledge to improve the product. They also actively share knowledge through detailed PR descriptions, checklists, added tests, and constructive review comments (e.g., PR#49/c0‑c4 discussing upsert implementation, PR#31/c5‑c6 suggesting safer code and type hints), showing mentoring and documentation practices.

**Артефакты:** PR#55, PR#54, PR#49, PR#31, PR#28, PR#49/c0, PR#49/c1, PR#49/c2, PR#49/c3, PR#49/c4, PR#31/c5, PR#31/c6, GH-55, GH-54, GH-49, GH-31, GH-28

</details>

### Creativity and Innovation (`soft_creativity`) — 0.30 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `soft` |
| Ожидаемый уровень | 2 (2) |
| Выполнено (expected) | **1 / 5** |
| Выполнено (next, бонус ×0.5) | 1 |
| skill\_score | **0.30** |
| Статус | ⚠️ **below** |

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `CI-M-1` | `llm_analysis` | True | == "yes" | ❌ |
| `CI-M-2` | `llm_analysis` | False | == "yes" | ❌ |
| `CI-M-3` | `llm_analysis` | True | == "yes" | ❌ |
| `CI-M-4` | `llm_analysis` | True | == "yes" | ❌ |
| `CI-M-llm` | `llm_analysis` | True | == True | ✅ |

**LLM-анализ:**

<details>
<summary><code>CI-M-1</code> ❌ · уверенность: 96% · источник: GPT-4</summary>

**Обоснование:** The developer initiated several technical improvements that were implemented and delivered measurable benefits. PR#54 added a `strict` parameter to the `get` method, preventing silent incorrect results when multiple rows match a filter, thereby improving data integrity. PR#49 introduced an `upsert` method, reducing boilerplate code for create-or-update operations and simplifying API usage. PR#55 refactored existing code to reuse the `select` method, eliminating duplication and improving maintainability. PR#31 added support for multiple primary keys, expanding the library's applicability to more complex schemas. Each PR includes tests, passes CI, and was merged, indicating that the changes were implemented and yielded measurable results such as fewer bugs, less repetitive code, and broader functionality.

**Артефакты:** PR#54: feat: add strict parameter to FastCRUD `get` method, PR#49: feat: add upsert method in FastCRUD class, PR#55: refactor: reuse of select method in FastCRUD, PR#31: feat: add multiple primary keys support, PR#28: feat: add select statement in FastCRUD

</details>

<details>
<summary><code>CI-M-2</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** The provided artifacts show the developer introducing internal improvements (e.g., adding a select method, strict parameter, upsert method, multi‑primary‑key support) but none of the PR descriptions, comments, or task notes reference external sources such as conferences, articles, or open‑source projects, nor do they justify the applicability of externally‑derived tools or patterns to the project context.

**Артефакты:** PR#55: refactor: reuse of select method in FastCRUD, PR#54: feat: add strict parameter to FastCRUD `get` method, PR#49: feat: add upsert method in FastCRUD class, PR#31: feat: add multiple primary keys support, PR#28: feat: add select statement in FastCRUD

</details>

<details>
<summary><code>CI-M-3</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** The developer consistently introduces features that address non-obvious edge cases and considers alternative implementations. Examples: PR#54 adds a `strict` parameter to the `get` method to surface hidden duplicate‑row issues; PR#49 implements an `upsert` method while discussing trade‑offs with native SQLAlchemy upsert and backend‑specific handling; PR#31 adds multiple primary‑key support and incorporates review suggestions for safer type handling and helper functions; PR#28 adds a raw `select` method to reduce boilerplate. Review comments show the developer evaluating multiple approaches (e.g., native upsert vs manual check‑then‑update, explicit type‑fallback logic) and proposing improvements, indicating a habit of proposing non‑standard, thoughtful solutions.

**Артефакты:** PR#54: feat: add strict parameter to FastCRUD `get` method, PR#49: feat: add upsert method in FastCRUD class, PR#31: feat: add multiple primary keys support, PR#28: feat: add select statement in FastCRUD, Review comment PR#49/c0: discussion of native SQLAlchemy upsert, Review comment PR#31/c5: suggestion for safer type handling and helper function

</details>

<details>
<summary><code>CI-M-4</code> ❌ · уверенность: 86% · источник: GPT-4</summary>

**Обоснование:** The developer demonstrates critical evaluation of proposed innovations by weighing alternatives and consciously deciding when a new solution is unnecessary or overly complex. In PR#49 (adding an upsert method), a reviewer suggested using SQLAlchemy 2's native upsert construct (comment c0). The developer responded with a thoughtful analysis of trade-offs: they acknowledged the potential performance benefit but noted the added backend‑specific complexity and concluded that the current manual‑check approach is justified for now (comments c2 and c3). This shows the ability to assess whether an innovation is excessive for the current context and to reject it when appropriate. Similar reflective discussion appears in PR#31 where alternative safer implementations were proposed (comment c5), indicating the developer considers multiple approaches before committing to a change.

**Артефакты:** PR#49: comment c0: Wouldn't it be better to leverage native SQLAlchemy 2 [upsert method]?, PR#49: comment c2: I think this approach will work no matter the backend since we're manually checking whether the row exists..., PR#49: comment c3: If we use the native `upsert` on the other hand, we'll definitely have to handle this backend part..., PR#31: comment c5: Maybe we should go for a safer (and more explicit) approach here...

</details>

<details>
<summary><code>CI-M-llm</code> ✅ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** The developer consistently initiates improvements that go beyond the immediate task: adding a `strict` parameter to the `get` method (PR#54) to prevent silent misuse, implementing an `upsert` method (PR#49) to reduce boilerplate, adding support for multiple primary keys (PR#31) and a raw `select` method (PR#28) to enable advanced queries, and refactoring to reuse the `select` method across the codebase (PR#55). In review comments they actively discuss alternative approaches, defend their design choices, and suggest further enhancements (e.g., PR#49/c0‑c4, PR#31/c5‑c6), demonstrating reasoned advocacy of their ideas. These behaviors satisfy the Middle-level criteria for Creativity and Innovation.

**Артефакты:** PR#55, PR#54, PR#49, PR#31, PR#28, PR#49/c0, PR#49/c1, PR#49/c2, PR#49/c3, PR#49/c4, PR#31/c5, PR#31/c6

</details>

### Leadership and Management (`soft_leadership`) — 0.00 ⚠️

| Метрика | Значение |
|---------|----------|
| Тип навыка | `soft` |
| Ожидаемый уровень | 2 (2) |
| Выполнено (expected) | **0 / 6** |
| skill\_score | **0.00** |
| Статус | ⚠️ **below** |

**Индикаторы ожидаемого уровня:**

| Индикатор | Источник данных | Факт | Условие | Статус |
|-----------|-----------------|:----:|:-------:|:------:|
| `LM-M-1` | `llm_analysis` | True | == "yes" | ❌ |
| `LM-M-2` | `llm_analysis` | True | == "yes" | ❌ |
| `LM-M-3` | `llm_analysis` | True | == "yes" | ❌ |
| `LM-M-4` | `llm_analysis` | True | == "yes" | ❌ |
| `LM-M-5` | `llm_analysis` | True | == "yes" | ❌ |
| `LM-M-llm` | `llm_analysis` | False | == True | ❌ |

**LLM-анализ:**

<details>
<summary><code>LM-M-1</code> ❌ · уверенность: 80% · источник: GPT-4</summary>

**Обоснование:** The developer initiated and drove multiple end-to-end features: added upsert method (PR#49), strict parameter to get (PR#54), multiple primary key support (PR#31), select statement capability (PR#28), and refactored existing code to reuse select (PR#55). For each PR they provided detailed descriptions, wrote tests, updated documentation, addressed review comments, and ensured all checks passed. This demonstrates ownership of the components from design through implementation, testing, and iteration, indicating they took responsibility for the results and coordinated the work (via review discussions) even if explicit deployment coordination is not shown.

**Артефакты:** PR#49: feat: ✨ add upsert method in FastCRUD class, PR#54: feat: :sparkles: add strict parameter to FastCRUD `get` method, PR#31: feat: ✨ add multiple primary keys support, PR#28: feat: :sparkles: add select statement in FastCRUD, PR#55: refactor: :recycle: reuse of select method in FastCRUD

</details>

<details>
<summary><code>LM-M-2</code> ❌ · уверенность: 86% · источник: GPT-4</summary>

**Обоснование:** The developer leaves detailed, actionable comments on peers' pull requests that go beyond simple approval. For example, on PR#49 they suggest leveraging SQLAlchemy 2's native upsert, discuss backend‑specific considerations, and ask for input from teammates (@dubusster @igorbenav). On PR#31 they propose a safer, more explicit approach for handling primary‑key types, refactor the code into a helper function, and request type hints and a short description. These comments show constructive feedback on technical approaches, code clarity, and professional growth (encouraging better practices and knowledge sharing).

**Артефакты:** PR#49: comment c0 – suggests using native SQLAlchemy 2 upsert and discusses backend‑specific handling, PR#49: comment c1 – asks teammates for thoughts, inviting discussion, PR#31: comment c5 – proposes a safer, more explicit approach and refactor into a helper function, PR#31: comment c6 – requests type hints and a short description to improve readability

</details>

<details>
<summary><code>LM-M-3</code> ❌ · уверенность: 60% · источник: GPT-4</summary>

**Обоснование:** The developer engages in technical discussions during code review, addressing disagreements about implementation choices without involving a team lead. In PR#49, reviewers questioned the upsert approach and suggested using native SQLAlchemy upsert; the developer considered the trade‑offs (backend compatibility, complexity) and retained the current solution after discussion. In PR#31, reviewers proposed a safer refactor with a helper function and type hints; the developer acknowledged the feedback and the conversation continued in the review thread. These interactions show conflict resolution at the task/PR level, with no evidence of escalation to a team lead.

**Артефакты:** PR#49: comment c0 – Wouldn't it be better to leverage native SQLAlchemy 2 upsert method?, PR#49: comment c1 – @dubusster @igorbenav any thoughts gentlemen?, PR#31: comment c5 – Maybe we should go for a safer (and more explicit) approach here..., PR#31: comment c6 – Could you add type hints and a short description here?

</details>

<details>
<summary><code>LM-M-4</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** The developer consistently demonstrates high standards that serve as a reference for junior contributors: PR descriptions are detailed, include motivation, usage examples, and clear checklists; they add comprehensive tests and documentation for new features (e.g., PR#54 strict parameter, PR#49 upsert, PR#31 multiple PK support); they actively engage in code review discussions, considering alternative approaches and proposing improvements (see PR#49 comments about native SQLAlchemy upsert and PR#31 comments suggesting safer type handling); they refactor existing code to reduce duplication and improve reuse (PR#55 reusing the select method). These behaviors show ownership, initiative, and knowledge sharing, making their work a benchmark for juniors.

**Артефакты:** PR#54: feat: add strict parameter to FastCRUD `get` method, PR#49: feat: add upsert method in FastCRUD class (review comments c0‑c4), PR#31: feat: add multiple primary keys support (review comments c5‑c6), PR#55: refactor: reuse of select method in FastCRUD

</details>

<details>
<summary><code>LM-M-5</code> ❌ · уверенность: 92% · источник: GPT-4</summary>

**Обоснование:** The developer consistently initiates changes that improve the shared codebase and takes responsibility for their impact beyond personal contributions. Examples include: PR#55 refactoring to reuse the `select` method across `get`, `get_multi`, and `get_multi_by_cursor` to eliminate duplication, showing ownership of team-wide code quality; PR#54 adding a `strict` parameter with comprehensive tests and documentation to prevent misleading results for teammates; PR#49 implementing an `upsert` method and actively discussing backend‑agnostic alternatives in review comments, indicating consideration of broader team needs; PR#31 adding multiple primary‑key support, responding to review suggestions with concrete code improvements, and ensuring tests cover both SQLModel and SQLAlchemy. These actions demonstrate initiative, ownership of team outcomes, and knowledge sharing.

**Артефакты:** PR#55: refactor: reuse of select method in FastCRUD, PR#54: feat: add strict parameter to FastCRUD `get` method, PR#49: feat: add upsert method in FastCRUD class, PR#31: feat: add multiple primary keys support, Review comments on PR#49 discussing native SQLAlchemy upsert, Review comments on PR#31 suggesting safer type handling

</details>

<details>
<summary><code>LM-M-llm</code> ❌ · уверенность: 70% · источник: GPT-4</summary>

**Обоснование:** The developer consistently initiates and delivers individual contributions (e.g., adding features like strict parameter, upsert, multiple primary key support, refactoring, and select method). However, there is no evidence in the provided artifacts that they took leadership of a specific initiative involving others, organized work for a small group, motivated peers through example or expertise, or began developing other team members. Their interactions are limited to responding to review comments and collaborating on their own PRs, which demonstrates technical competence but not the leadership and management behaviors expected at the Middle level.

**Артефакты:** PR#55, PR#54, PR#49, PR#31, PR#28, PR#49/c0, PR#49/c1, PR#49/c2, PR#49/c3, PR#49/c4, PR#31/c5, PR#31/c6

</details>

---

## Рекомендации

Навыки, требующие развития (отсортированы по приоритету):

### REST API Design — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/4 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`rest_versioning`** _(источник: git_files)_  
  Факт: `False`, требуется: `== True`
  > Есть /api/v1/ и /api/v2/ с backward-compatible изменениями

- **`rest_jwt_or_oauth`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Реализован JWT или OAuth2 (middleware/dependency)

- **`rest_contract_tests`** _(источник: git_files)_  
  Факт: `—`, требуется: `== True`
  > Есть тесты на контракт API (схемы запросов/ответов)

- **`rest_breaking_change_warning`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `>= 1`
  > В PR при изменении API указывает на breaking changes

### Message Brokers (Kafka / RabbitMQ) — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/4 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`broker_dlq`** _(источник: git_files)_  
  Факт: `False`, требуется: `== True`
  > Есть конфигурация DLQ (dead-letter topic/queue) в коде

- **`broker_retry`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Есть retry-логика с экспоненциальным backoff

- **`broker_schema_registry`** _(источник: git_files)_  
  Факт: `—`, требуется: `== True`
  > Используется Avro/Protobuf схема для сообщений

- **`broker_consumer_lag_monitoring`** _(источник: monitoring)_  
  Факт: `—`, требуется: `== True`
  > В Grafana/мониторинге настроен consumer lag alert

### Redis / Кэширование — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/4 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`redis_pubsub_or_streams`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Есть использование Redis Pub/Sub, Streams или Sorted Sets (ZADD/ZRANGE)

- **`redis_distributed_lock`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Реализован distributed lock через SET NX EX

- **`redis_cache_hit_metric`** _(источник: monitoring)_  
  Факт: `—`, требуется: `== True`
  > В мониторинге есть метрика cache hit/miss rate

- **`redis_rate_limiter`** _(источник: git_ast)_  
  Факт: `—`, требуется: `== True`
  > Реализован rate limiter через Redis

### Микросервисная архитектура — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/4 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`micro_circuit_breaker`** _(источник: git_ast)_  
  Факт: `—`, требуется: `== True`
  > Есть реализация circuit breaker (tenacity, resilience4j)

- **`micro_tracing`** _(источник: git_files)_  
  Факт: `—`, требуется: `== True`
  > Настроен OpenTelemetry или Jaeger для трейсинга

- **`micro_correlation_id`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Логи содержат correlation_id для сквозного трейсинга

- **`micro_eventual_consistency_discussion`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `>= 1`
  > В PR обсуждает eventual consistency и компенсирующие транзакции

### Code Review: активность как ревьюер — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/6 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`crr_prs_reviewed_count_l3`** _(источник: pr_reviews)_  
  Факт: `0`, требуется: `≥ 6`
  > Количество PR проревьюированных за месяц

- **`crr_deep_comments_median`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `≥ 3`
  > Медиана содержательных комментариев (> 50 символов) на 1 PR

- **`crr_long_comments_ratio`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `≥ 60`
  > Доля комментариев длиннее 50 символов

- **`crr_first_response_hours_l3`** _(источник: pr_reviews)_  
  Факт: `—`, требуется: `≤ 4`
  > Медиана времени от назначения до первого ответа

- **`crr_re_review_response_hours`** _(источник: pr_reviews)_  
  Факт: `—`, требуется: `≤ 4`
  > Медиана времени от re-review запроса до ответа

- **`crr_bug_arch_found_count`** _(источник: pr_reviews)_  
  Факт: `—`, требуется: `>= 2`
  > Количество ревью, в которых найден баг или архитектурная проблема (Request Changes с описанием > 100 символов)

### Communication — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/6 индикаторов выполнено на ожидаемом уровне 2)

Невыполненные индикаторы:

- **`CM-M-1`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Техническая документация (ADR, README, wiki) написана так, что новый разработчик понимает контекст и решение без дополнительных расспросов?

- **`CM-M-2`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Умеет провести tech talk или внутреннее демо на 15–30 минут без подготовки по материалу, который знает хорошо?

- **`CM-M-3`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Комментарии в code review содержат объяснение причины замечания, а не только указание на проблему («здесь лучше использовать X, потому что Y» vs «перепиши»)?

- **`CM-M-4`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Эскалирует проблемы вовремя — не замалчивает до дедлайна, но и не создаёт панику из мелких рисков?

- **`CM-M-5`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== "yes"`
  > На встречах с product/бизнесом формулирует технические решения через бизнес-последствия («это займёт 2 недели, потому что иначе через 3 месяца упадёт надёжность»), а не через технические детали?

- **`CM-M-llm`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== True`
  > Артефакты разработчика демонстрируют компетенцию «Communication» на уровне Middle: Адаптирует коммуникацию под аудиторию: по-разному объясняет одно и то же техническому и нетехническому слушателю. Ведёт технические дискуссии структурированно. Пишет документацию, полезную для других.

### Leadership and Management — 🔴 **Высокий приоритет**

skill\_score = **0.00** (0/6 индикаторов выполнено на ожидаемом уровне 2)

Невыполненные индикаторы:

- **`LM-M-1`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Брал ownership над целым компонентом или фичей (от планирования до деплоя) — координировал участников, принимал решения, отвечал за результат?

- **`LM-M-2`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Даёт конструктивную обратную связь коллегам — не только в code review, но и по подходам к работе, коммуникации, профессиональному росту?

- **`LM-M-3`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Разрешает конфликты в команде на уровне задач без эскалации к тимлиду (разногласия по реализации, приоритизации, подходу)?

- **`LM-M-4`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Мотивирует через пример: его стандарты работы становятся ориентиром для junior разработчиков?

- **`LM-M-5`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Берёт ответственность за результат команды в зоне своей инициативы — не только за свою часть кода?

- **`LM-M-llm`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== True`
  > Артефакты разработчика демонстрируют компетенцию «Leadership and Management» на уровне Middle: Берёт лидерство в рамках конкретной инициативы или компонента. Организует работу небольшой группы. Мотивирует через пример и экспертизу. Начинает развивать других.

### Decision Making — 🔴 **Высокий приоритет**

skill\_score = **0.17** (1/6 индикаторов выполнено на ожидаемом уровне 2)

Невыполненные индикаторы:

- **`DM-M-1`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== "yes"`
  > Перед выбором технического решения явно формулирует альтернативы и критерии выбора (а не просто делает как привык)?

- **`DM-M-2`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== "yes"`
  > Документирует ключевые технические решения в ADR или аналоге, чтобы команда понимала контекст спустя месяцы?

- **`DM-M-3`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Явно называет trade-offs принятого решения (что теряем, что приобретаем) при коммуникации с командой?

- **`DM-M-4`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Принимает решения в условиях неполной информации, не блокируясь до появления «идеального» момента, и ревизирует решение при поступлении новых данных?

- **`DM-M-5`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Берёт ответственность за последствия своих решений — не перекладывает на обстоятельства или других, когда что-то пошло не так?

### Creativity and Innovation — 🔴 **Высокий приоритет**

skill\_score = **0.30** (1/5 индикаторов выполнено на ожидаемом уровне 2)

Невыполненные индикаторы:

- **`CI-M-1`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Инициировал хотя бы одно техническое улучшение за последние 6 месяцев, которое было реализовано и принесло измеримый результат?

- **`CI-M-2`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== "yes"`
  > Привносит в команду новые инструменты, паттерны или практики из внешних источников (конференции, статьи, open source) с обоснованием применимости к контексту проекта?

- **`CI-M-3`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Предлагает нестандартные решения сложных задач — те, что не лежат на поверхности и требуют изменения устоявшегося подхода?

- **`CI-M-4`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Умеет оценить инновацию критически — понимает, когда новое решение избыточно для текущего контекста, и отказывается от него осознанно?

### Тестирование (Unit, Integration, E2E) — 🔴 **Высокий приоритет**

skill\_score = **0.33** (1/4 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`test_testcontainers`** _(источник: git_files)_  
  Факт: `False`, требуется: `== True`
  > Используется testcontainers или docker-compose в тестах

- **`test_coverage_gate`** _(источник: ci_config)_  
  Факт: `—`, требуется: `== True`
  > В CI настроен coverage gate (fail if coverage < 70%)

- **`test_contract_tests`** _(источник: git_files)_  
  Факт: `False`, требуется: `== True`
  > Есть тесты на API контракты (schemathesis, pact)

### Collaboration and Partnership — 🔴 **Высокий приоритет**

skill\_score = **0.33** (1/6 индикаторов выполнено на ожидаемом уровне 2)

Невыполненные индикаторы:

- **`CP-M-1`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Самостоятельно инициирует синхронизацию с соседними командами (фронтенд, QA, DevOps) при появлении зависимостей — не ждёт, пока тимлид организует встречу?

- **`CP-M-2`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Умеет объяснить технические ограничения нетехническим коллегам (аналитикам, менеджерам) без упрощения до потери смысла?

- **`CP-M-3`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Конструктивно разрешает разногласия с коллегами по техническим решениям — приводит аргументы, слушает контраргументы, приходит к договорённости?

- **`CP-M-4`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Участвует в онбординге новых разработчиков: отвечает на вопросы, помогает разобраться в кодовой базе без раздражения?

- **`CP-M-5`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Принимает решения с учётом интересов смежных команд, а не только своего сервиса (например, не ломает контракты API без предупреждения)?

### Learning and Professional Development — 🔴 **Высокий приоритет**

skill\_score = **0.33** (1/6 индикаторов выполнено на ожидаемом уровне 2)

Невыполненные индикаторы:

- **`LPD-M-1`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Имеет структурированный план развития, согласованный с тимлидом, с конкретными целями, сроками и измеримыми результатами?

- **`LPD-M-2`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Переносит знания из обучения непосредственно в продукт: после изучения нового инструмента или паттерна предлагает и реализует его применение в проекте?

- **`LPD-M-3`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `== "yes"`
  > Проводит внутренние tech talks, пишет внутренние статьи или гайды, которые команда реально читает и использует?

- **`LPD-M-4`** _(источник: llm_analysis)_  
  Факт: `—`, требуется: `== "yes"`
  > Даёт конструктивную обратную связь junior-коллегам по их коду и решениям — систематически, а не только когда попросят?

- **`LPD-M-5`** _(источник: llm_analysis)_  
  Факт: `True`, требуется: `== "yes"`
  > Формирует собственную точку зрения на развитие технологического стека команды и аргументированно её отстаивает?

### Python — 🟡 **Средний приоритет**

skill\_score = **0.45** (1/5 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`py_has_async`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Есть async def в коде сервисов

- **`py_has_pydantic`** _(источник: git_ast)_  
  Факт: `False`, требуется: `== True`
  > Есть Pydantic-схемы (BaseModel) отдельно от ORM-моделей

- **`py_type_hints_ratio`** _(источник: git_ast)_  
  Факт: `30`, требуется: `≥ 80`
  > Аннотации типов в сигнатурах функций ≥80% методов

- **`py_arch_comments`** _(источник: pr_comments)_  
  Факт: `—`, требуется: `>= 1`
  > В PR-комментариях обсуждает архитектурные решения (service layer, DI)

### ООП и паттерны проектирования (SOLID, Design Patterns) — 🟡 **Средний приоритет**

skill\_score = **0.50** (1/3 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`oop_pattern_mentions`** _(источник: pr_comments)_  
  Факт: `—`, требуется: `>= 1`
  > В PR-комментариях называет конкретные паттерны и принципы с обоснованием

- **`oop_abstract_base_classes`** _(источник: git_ast)_  
  Факт: `False`, требуется: `> 0`
  > Есть abstract base classes / Protocol в коде для соблюдения OCP/DIP

### Code Review: реакция автора на замечания — 🟡 **Средний приоритет**

skill\_score = **0.50** (1/5 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`cra_response_time_hours_l3`** _(источник: pr_comments)_  
  Факт: `—`, требуется: `≤ 4`
  > Медиана времени от review-комментария до коммита-исправления

- **`cra_review_cycles_median_l3`** _(источник: pr_review_cycles)_  
  Факт: `—`, требуется: `== 1`
  > Медиана циклов ревью на PR

- **`cra_first_cycle_merge_ratio`** _(источник: pr_reviews)_  
  Факт: `—`, требуется: `≥ 40`
  > Доля PR, объединённых с первого цикла ревью

- **`cra_disagreement_comments_count`** _(источник: llm_analysis)_  
  Факт: `False`, требуется: `>= 1`
  > Количество аргументированных возражений на замечания (ответ > 50 символов без коммита-исправления)

### SQL и реляционные базы данных (PostgreSQL/MySQL) — 🟡 **Средний приоритет**

skill\_score = **0.67** (2/4 индикаторов выполнено на ожидаемом уровне 3)

Невыполненные индикаторы:

- **`sql_discusses_perf`** _(источник: pr_comments)_  
  Факт: `—`, требуется: `>= 1`
  > В PR или чатах обсуждает N+1, планы запросов, уровни изоляции

- **`sql_has_partial_indexes`** _(источник: git_files)_  
  Факт: `False`, требуется: `== True`
  > Есть миграции с partial/functional indexes

---

*Отчёт сгенерирован автоматически · дата оценки: `2026-06-21T23:23:50Z`*