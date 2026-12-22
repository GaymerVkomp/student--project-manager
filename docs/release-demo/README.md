# Демонстрация «путь изменения»

На защите показать живую цепочку в GitHub, не заменяя её скриншотами.

1. В рабочей ветке показать фактический коммит и его изменения.
2. Открыть Pull Request: изменения, требование ревью и статус CI.
3. Открыть Actions → CI → checks: Ruff, pytest, docker build, smoke test.
4. После одобрения и merge открыть зелёный запуск для main и Artifacts.
5. Скачать образ, загрузить его командой `docker load -i student-project-manager-image.tar.gz`.
6. Запустить `docker run --rm -p 127.0.0.1:5000:5000 -v student-data:/data student-project-manager:v1.0.0`.
7. В браузере открыть http://127.0.0.1:5000/, зарегистрировать два тестовых аккаунта,
   создать проект, добавить второго пользователя, назначить задачу и сменить статус.
8. Открыть релиз v1.0.0 и показать тег, заметки и артефакты.

Скриншоты подтверждённых запусков сохраняются в этом каталоге после получения
результатов CI и выпуска. Не использовать изображение как доказательство
непроведённой репетиции или проверки.

## Зафиксированная цепочка (22.12.2026)

- [PR #39](https://github.com/GaymerVkomp/student--project-manager/pull/39).
- [Первоначальный запуск CI](https://github.com/GaymerVkomp/student--project-manager/actions/runs/51029114697):
  Ruff, pytest и сборка Docker прошли; HTTP-проверка получила сброс соединения при старте.
- [Исправляющий коммит f5df508](https://github.com/GaymerVkomp/student--project-manager/commit/f5df508):
  HTTP-проверка повторяет попытки до готовности контейнера.
- [Успешный запуск CI](https://github.com/GaymerVkomp/student--project-manager/actions/runs/51029865883):
  все обязательные проверки успешны, включая сборку и запуск контейнера.
- [Защита main](https://github.com/GaymerVkomp/student--project-manager/settings/branches):
  merge блокируется без хотя бы одного одобрения с правом записи и зелёного CI.

### Скриншоты

![PR #39: зелёный CI, merge блокирует отсутствие ревью](pr39-ci-protection.jpg)

![GitHub Actions: успешные Ruff, pytest, Docker build и smoke test](ci-docker-success.jpg)

Прилагаются результаты конкретного запуска для коммита f5df508. Сборка артефактов
для main, окончательный тег и опубликованный релиз остаются до одобрения и merge.
