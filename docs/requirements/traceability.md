# Связь требований с задачами

Номера совпадают с бэклогом GitHub. В [восьми сценариях](user-stories.md) разобрана часть историй. Ссылки на макеты и сервисы показывают промежуточный результат. Полный сценарий через браузер ещё требует проверки.

| История | SRS | Задача | Подтверждённый результат |
|---|---|---|---|
| US-01 · Регистрация | ФТ-1 | [#11](https://github.com/GaymerVkomp/student--project-manager/issues/11) | Реализация не подтверждена |
| US-02 · Вход | ФТ-2 | [#12](https://github.com/GaymerVkomp/student--project-manager/issues/12) | Экран входа [cabcbaa](https://github.com/GaymerVkomp/student--project-manager/commit/cabcbaa19669052003eaed35439ef0cf8ae6167d) |
| US-03 · Профиль | ФТ-3 | [#13](https://github.com/GaymerVkomp/student--project-manager/issues/13) | Реализация не подтверждена |
| US-04 · Создание проекта | ФТ-4 | [#14](https://github.com/GaymerVkomp/student--project-manager/issues/14) | Создание в памяти [33f22ec](https://github.com/GaymerVkomp/student--project-manager/commit/33f22eca4d013f4f7b9b9719478d224d43683ece) |
| US-05 · Редактирование проекта | ФТ-5 | [#15](https://github.com/GaymerVkomp/student--project-manager/issues/15) | Реализация не подтверждена |
| US-06 · Список проектов | ФТ-6 | [#16](https://github.com/GaymerVkomp/student--project-manager/issues/16) | Экран [5abb60f](https://github.com/GaymerVkomp/student--project-manager/commit/5abb60f8eb1a00345b0303a8ded3f797fec261bd) и список в памяти [33f22ec](https://github.com/GaymerVkomp/student--project-manager/commit/33f22eca4d013f4f7b9b9719478d224d43683ece) |
| US-07 · Приглашение участника | ФТ-7 | [#17](https://github.com/GaymerVkomp/student--project-manager/issues/17) | Реализация не подтверждена |
| US-08 · Удаление участника | ФТ-8 | [#18](https://github.com/GaymerVkomp/student--project-manager/issues/18) | Реализация не подтверждена |
| US-09 · Роль участника | ФТ-9 | [#19](https://github.com/GaymerVkomp/student--project-manager/issues/19) | Реализация не подтверждена |
| US-10 · Создание задачи | ФТ-10 | [#20](https://github.com/GaymerVkomp/student--project-manager/issues/20) | Создание в памяти [33f22ec](https://github.com/GaymerVkomp/student--project-manager/commit/33f22eca4d013f4f7b9b9719478d224d43683ece) |
| US-11 · Назначение исполнителя | ФТ-11 | [#21](https://github.com/GaymerVkomp/student--project-manager/issues/21) | Только отображение [8bc3f5f](https://github.com/GaymerVkomp/student--project-manager/commit/8bc3f5f745a2d127bb12e58cda5d6a37ac417653) |
| US-12 · Изменение статуса | ФТ-12 | [#22](https://github.com/GaymerVkomp/student--project-manager/issues/22) | Только отображение [8bc3f5f](https://github.com/GaymerVkomp/student--project-manager/commit/8bc3f5f745a2d127bb12e58cda5d6a37ac417653) |
| US-13 · Срок задачи | ФТ-13 | [#23](https://github.com/GaymerVkomp/student--project-manager/issues/23) | Реализация не подтверждена |
| US-14 · Прогресс проекта | ФТ-14 | [#24](https://github.com/GaymerVkomp/student--project-manager/issues/24) | Реализация не подтверждена |
| US-15 · Уведомления | ФТ-15 | [#25](https://github.com/GaymerVkomp/student--project-manager/issues/25) | Реализация не подтверждена |

## Дополнение ЛР-9: проверка веб-версии

Выше сохранена трассировка состояния после ЛР-8. В ветке доработки функциональности
маршруты Flask, формы и SQLite реализуют ФТ-1–ФТ-15; результаты подтверждаются
новыми интеграционными сценариями в [tests/test_web.py](../../tests/test_web.py).

| ФТ | Проверка |
|---|---|
| 1–3 | test_registration_login_profile_and_password_hash |
| 4–6 | test_project_validation_permissions_and_edit |
| 7–9 | test_members_roles_and_removal |
| 10–15 | test_tasks_assignment_deadline_progress_and_notifications |
| НФТ-3, 4, 5, 6 | Хеш пароля, права доступа, сохранение после повторного запуска, валидация полей и CSRF |

НФТ-1 и НФТ-2 (нагрузка) не измерены. Адаптивный CSS предусматривает узкие экраны;
фактическую проверку НФТ-7 необходимо показать на защите.
