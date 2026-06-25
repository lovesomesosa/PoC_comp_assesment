# Схема базы данных

> **Актуальная версия схемы** соответствует моделям в `backend/app/models.py` и миграции `001_initial_migration.py`. Таблицы создаются автоматически через Alembic.

## Таблицы

### `roles`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| name | VARCHAR(50) | 'admin', 'user' |
| description | TEXT | описание роли |

### `users`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| username | VARCHAR(100) | уникальный |
| email | VARCHAR(255) | уникальный |
| password_hash | VARCHAR(255) | bcrypt |
| full_name | VARCHAR(255) | ФИО |
| role_id | INT | FK → roles.id |
| expected_grade | VARCHAR(20) | Junior/Middle/Senior |
| created_at | TIMESTAMP | время создания |
| updated_at | TIMESTAMP | время обновления |

### `etalon_versions`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| version | VARCHAR(20) | уникальный, '2.0.0' |
| meta | JSONB | мета-информация эталона |
| skills | JSONB | полный массив skills |
| created_at | TIMESTAMP | |
| is_active | BOOLEAN | флаг активной версии |

### `assessments`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| user_id | INT | FK → users.id |
| etalon_version_id | INT | FK → etalon_versions.id |
| period_start | DATE | начало периода |
| period_end | DATE | конец периода |
| overall_score | FLOAT | 0..100 |
| status | VARCHAR(20) | pending, completed, error |
| error_message | TEXT | при ошибке |
| evaluated_at | TIMESTAMP | время оценки |
| created_by | INT | FK → users.id (кто запустил) |

### `assessment_skills`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| assessment_id | INT | FK → assessments.id |
| skill_id | VARCHAR(100) | id навыка из эталона |
| skill_name | VARCHAR(255) | название |
| display_name | VARCHAR(255) | отображаемое имя |
| skill_type | VARCHAR(20) | hard/process/soft |
| achieved_level | INT | 0..4 |
| expected_level | INT | ожидаемый уровень |
| skill_score | FLOAT | 0..1 |
| met_expected | INT | кол-во выполненных индикаторов |
| total_expected | INT | всего индикаторов |
| met_next | INT | выполнено на следующем уровне |
| status | VARCHAR(20) | meets / below |

### `indicator_values`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| assessment_id | INT | FK → assessments.id |
| indicator_id | VARCHAR(200) | идентификатор индикатора |
| actual_value | JSONB | фактическое значение |
| met | BOOLEAN | выполнен ли |
| reasoning | TEXT | обоснование (для LLM) |
| evidence_refs | JSONB | список ссылок |
| confidence | FLOAT | 0..1 |
| data_source | VARCHAR(50) | auto/llm/hr |

### `artifacts`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| assessment_id | INT | FK → assessments.id |
| artifact_type | VARCHAR(50) | commit, pr, task, comment |
| external_id | VARCHAR(255) | внешний ID |
| content | TEXT | содержание |
| metadata | JSONB | дополнительные данные |
| retrieved_at | TIMESTAMP | время извлечения |

### `audit_log`
| Колонка | Тип | Описание |
|---------|-----|-----------|
| id | SERIAL | PK |
| user_id | INT | FK → users.id (может быть NULL) |
| action | VARCHAR(100) | создание, обновление, удаление |
| entity_type | VARCHAR(50) | assessment, user, etalon |
| entity_id | INT | ID сущности |
| details | JSONB | доп. данные |
| ip_address | INET | IP пользователя |
| created_at | TIMESTAMP | |

## Отношения

- User → Assessments: один ко многим
- Assessment → AssessmentSkills: один ко многим
- Assessment → IndicatorValues: один ко многим
- Assessment → Artifacts: один ко многим
- User → AuditLog: один ко многим
- EtalonVersion → Assessment: один ко многим