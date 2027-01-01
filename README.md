<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Артём Дёмин. Разрабатываю на 1С с командой ИИ-агентов. Одна линия задачи расходится к агентам, сходится на приёмке и превращается в поле квадратов: один квадрат на каждый слитый pull request в чужих проектах">
</picture>
</p>

*I'm Artem Demin, a lead 1C:Enterprise developer. I direct a team of AI agents that build tools for 1C:EDT and contribute to open source. The agents write most of the code; I set the tasks, decide the architecture, review the work and answer for the result.*

Работаю с 1С с 2017 года, сейчас я ведущий программист в компании-разработчике. Дорабатываю типовые конфигурации расширениями, ускоряю медленные места, строю CI и тесты для 1С. Сертификаты: 1С:Специалист по платформе, 1С:Профессионал по платформе и по "Управлению торговлей". Работаю удалённо, написать мне можно в [Telegram](https://t.me/Jimmi910).

## Как устроена работа с агентами

Большую часть кода в проектах ниже написали ИИ-агенты. Я ставлю задачу с проверяемыми критериями, выбираю архитектуру и решаю, что пойдёт в релиз. Код проверяет отдельный агент, который не видел рассуждений автора, затем тесты проходят в CI. За результат отвечаю я.

## Результаты в 1С

- **Рабочее место менеджера, больше 500 тысяч позиций.** Перевёл список товаров на готовую таблицу почти в 900 миллионов строк, выборка из неё занимает около 0,05 секунды. На рабочей базе убрал два лишних индекса: пересчёт 1000 позиций сократился примерно с часа до 15 минут. Затем переделал сам пересчёт. На тестовой базе 3000 позиций занимают 3,1–3,7 минуты вместо 79,9, часть выигрыша дал прогретый кэш СУБД.
- **Общее расширение для ERP, КА и УТ.** Тестов было 283 в апреле 2026 года, стало 6289 в декабре, упавших нет. Это результат команды, я отвечал за переделку медленных тестов.
- **CI для расширений.** На merge request запускаются только тесты, которые затронуло изменение: в примере из документации 69 модулей из 210. Полный набор идёт по расписанию.
- **Обучение.** Составил внутренний курс чистого кода на 41 урок и проверяю домашние задания.

## Свои проекты

**[bsl-architect](https://github.com/Jimmo910/bsl-architect)** — анализатор архитектуры кода 1С. По исходникам проекта EDT строит карту вызовов, сверяет её с вашими слоями и контрактами, находит циклы и показывает, что меняет merge request. Это программа на Rust для командной строки, платформа и база ей не нужны. Код открыт под MIT.

<p>
  <a href="https://github.com/Jimmo910/edt-sonarq-plugin"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/edt-sonarq-plugin-dark.svg"><img src="assets/edt-sonarq-plugin-light.svg" width="418" alt="SonarQ in EDT: замечания SonarQube к коду 1С прямо в редакторе 1C:EDT"></picture></a>
  <a href="https://github.com/Jimmo910/naparnik-agent"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/naparnik-agent-dark.svg"><img src="assets/naparnik-agent-light.svg" width="418" alt="Naparnik Agent: ИИ-агент в терминале, работает через API 1С:Напарник"></picture></a>
  <a href="https://github.com/Jimmo910/edt-plugin-pack"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/edt-plugin-pack-dark.svg"><img src="assets/edt-plugin-pack-light.svg" width="418" alt="edt-plugin-pack: набор плагинов для 1C:EDT одной ссылкой или офлайн-архивом"></picture></a>
  <a href="https://github.com/Jimmo910/edt-fast-button"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/edt-fast-button-dark.svg"><img src="assets/edt-fast-button-light.svg" width="418" alt="EDT Fast Button: безопасные действия Git из меню проекта в 1C:EDT"></picture></a>
</p>

Скачивания считают файлы релизов, а не пользователей. В edt-plugin-pack плагины чужие, моя работа — сборка и проверка установки. Naparnik Agent — независимый клиент, фирма "1С" его не выпускает.

**[Tuttimap](https://github.com/Jimmo910/tuttimap)** — живая карта ИИ-агентов в браузере. На ней видно, какие сессии Claude Code, их субагенты и запуски Codex сейчас работают, а какие ждут ответа. Сервер на Python запускается на своём компьютере, код открыт под GPL-3.0.

## Вклад в чужие проекты

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/contrib-dark.svg">
  <img src="assets/contrib-light.svg" width="100%" alt="Сколько моих pull request слито в EDT-MCP, Better Tools и ibcmd-rs">
</picture>
</p>

- **[EDT-MCP](https://github.com/DitriXNew/EDT-MCP)** открывает ИИ-помощнику проект внутри 1C:EDT. Мои [PR](https://github.com/DitriXNew/EDT-MCP/pulls?q=is%3Apr+author%3AJimmo910+is%3Amerged): работа с метаданными, формами и СКД, отладка, маскирование персональных данных.
- **[Better Tools](https://github.com/Xelgo/better-tools)** — отдельная IDE для 1С. Мои [PR](https://github.com/Xelgo/better-tools/pulls?q=is%3Apr+author%3AJimmo910+is%3Amerged): конструктор запросов, редактор кода, запуск без Python.
- **[ibcmd-rs](https://github.com/1c-neurofish/ibcmd-rs)** выгружает и загружает конфигурации 1С. Мои [PR](https://github.com/1c-neurofish/ibcmd-rs/pulls?q=is%3Apr+author%3AJimmo910+is%3Amerged): файловые базы и приёмочные тесты.

Ещё обновил поддержку языка 1С в [Serena](https://github.com/oraios/serena/pull/2202). В EDT-MCP я первый по числу коммитов и могу сливать PR сам: на 25.12.2026 слил 157 из 452, остальные принял владелец.

## Закрытые проекты

- **World-sim.** Сетевая игра-симуляция живого мира на Rust и Bevy. Ещё в разработке: сервер работает на Linux, клиенты на Mac. На замерах 25.12.2026 такт сервера при 20 ботах сократился с 6,8 до 3,9 мс.
- **Команда агентов.** Главный агент принимает задачи голосом и из Telegram и раздаёт их сессиям проектов, а те делят работу между исполнителями. Кто чем занят, видно на карте Tuttimap.

## Сейчас, декабрь 2026

Выпускаю Naparnik Agent и SonarQ in EDT, продолжаю работу над EDT-MCP и Better Tools. Веду телеграм-канал ["ИИ-агенты для 1С"](https://t.me/ai_agents_1c).
