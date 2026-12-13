# Карта 00: как выбрать маршрут и проверить результат

Дорожная карта отвечает «что освоить и как сдать», гайд объясняет отдельную тему, лабораторная даёт данные или стенд для проверки. Само чтение не считается освоением темы.

## Старт за три шага

1. Откройте [дорожные карты](https://ssrjkk.github.io/agent-skills/roadmaps.html) и выберите один этап, а не весь стек. Прочитайте первоисточник, практику и критерий приёмки.
2. Выберите наблюдаемый результат: скрипт, тест с воспроизводимым входом, график с единицами измерения или инструкция восстановления. Запускайте учебные команды только в своей временной среде.
3. Сохраните версию инструментов, команду, ожидаемый и фактический вывод. Для кода дайте [постоянную ссылку на ревизию](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files), а не ссылку на меняющуюся ветку. Напишите, что не проверяли.

## Где читать и что унести с собой

| Раздел | Куда перейти | Что показать после |
| --- | --- | --- |
| Карты 01–03: основы | [Linux и сети](https://ssrjkk.github.io/agent-skills/guides/01_Linux_and_Networking_Map.html), [код и контейнеры](https://ssrjkk.github.io/agent-skills/guides/02_Coding_and_Containers_Map.html), [поставка и IaC](https://ssrjkk.github.io/agent-skills/guides/03_CI_CD_and_IaC_Map.html) | Локальный запуск с инструкцией и негативной проверкой. |
| Карты 04–13: надёжность | [DevOps и SRE](https://ssrjkk.github.io/agent-skills/roadmaps/devops.html), [шаблоны SLO и разбора сбоя](https://ssrjkk.github.io/agent-skills/guides/12_Postmortem_and_SLO_Templates.html) | Журнал учебного сбоя или расчёт SLO с указанным знаменателем и периодом. |
| Карты 14–20: инфраструктура и эксплуатация | [Учебный поток данных](https://ssrjkk.github.io/agent-skills/guides/19_Data_Streaming_Kafka_ClickHouse_and_Lakehouse_Map.html), [стенд диагностики](https://ssrjkk.github.io/agent-skills/guides/20_HandsOn_Troubleshooting_Simulator_Guide.html) | Данные до и после или протокол диагностики с описанием стенда и ограничений. |
| Карты 21–23: веб и обучение с AI | [Проверка внешних инструментов](https://ssrjkk.github.io/agent-skills/guides/21_VibeCoding_GitHub_Ecosystem_and_MCP_Map.html), [аудит HTML и производительности](https://ssrjkk.github.io/agent-skills/guides/22_VibeCoding_SEO_SSR_and_Performance_Map.html), [портфолио из практики](https://ssrjkk.github.io/agent-skills/guides/23_AI_Coder_Portal_Learning_Practice_Career_Blueprint.html) | Проверяемый результат и честное описание границы: что получилось локально и что осталось неизвестным. |

[Полный индекс гайдов](https://ssrjkk.github.io/agent-skills/guides.html) содержит все карты. В [Академии](https://ssrjkk.github.io/agent-skills/academy/index.ru.html) можно начать с отдельной практической задачи.

## Как пользоваться учебными файлами

[Исходники лабораторных](https://github.com/ssrjkk/agent-skills/tree/main/labs) лежат отдельно от сайта. Наличие файла в репозитории не означает, что он поставляется в пакет или запускался на вашем стеке. [Стенд диагностики](https://github.com/ssrjkk/agent-skills/tree/main/labs/troubleshooting_lab) создаёт намеренно нерабочие конфигурации; его место только в отдельном учебном кластере. Для каждого примера проверьте версии, права и порядок очистки. Различайте «прошла проверка структуры», «запустил на таком-то стенде» и «измерил на своих данных».
