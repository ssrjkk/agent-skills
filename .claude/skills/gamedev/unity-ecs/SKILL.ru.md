---
name: unity-ecs
description: "Используйте Unity Entities, когда профилирование показывает повторяющуюся нагрузку, где полезны компактные компоненты и пакетная обработка."
category: gamedev
tags: [unity, ecs, dots, jobs, burst, game-dev, performance, csharp]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-09-29
author: ssrjkk
version: 1.1.0
updated: 2026-12-13
---
# Unity ECS

## Быстрый старт

Используйте версию Unity, которую поддерживает пакет Entities 1.4. Пример в редакторе запекает компонент на пустом GameObject внутри SubScene и обновляет локальную X-координату сущности.

```bash
# Скопируйте файл в проект Unity с Entities 1.4.
# Запускайте из корня проекта и не меняйте имя файла.
mkdir -p Assets/SkillExamples
cp /path/to/DriftExercise.cs Assets/SkillExamples/
```

## Когда использовать

Используйте Unity Entities, когда профилирование показывает повторяющуюся нагрузку, где полезны компактные компоненты и пакетная обработка.

## Пошагово

1. Установите Entities через Package Manager и зафиксируйте версии пакетов в проекте. Создайте и сохраните SubScene, добавьте пустой объект, подключите DriftExercise и оставьте скорость 2 м/с.

2. В Baker запросите Dynamic для трансформации и обновляйте LocalTransform в системе главного потока. При наличии родителя это локальное движение, а не движение по мировой X.

3. Используйте RefRO для чтения и RefRW для изменений, выбирайте только нужные компоненты. Простой запрос синхронизирует нужные зависимости; профилируйте перед переходом на IJobEntity.

4. При добавлении задач сохраняйте зависимости. Для структурных изменений используйте буфер команд с чёткой точкой воспроизведения; добавление или удаление компонентов внутри обхода может нарушить итерацию.

## Примеры

- [DriftExercise.cs](./examples/DriftExercise.cs)

```csharp
// ISystem.OnUpdate: чтение скорости и обновление локальной трансформации.
foreach (var (transform, rate) in SystemAPI.Query<RefRW<LocalTransform>, RefRO<DriftRate>>())
{
    float3 pos = transform.ValueRO.Position;
    pos.x += rate.ValueRO.MetresPerSecond * SystemAPI.Time.DeltaTime;
    transform.ValueRW.Position = pos;
}
```

## Проверка

В режиме Play найдите запечённую сущность в Entities Hierarchy/Inspector активного World. За полсекунды игрового времени скорость 2 м/с даст примерно одну единицу по X. После смены скорости на ноль и повторного запекания или запуска позиция перестанет расти.

## Диагностика

Исходник и API пакета сверены; Unity Editor, запекание, Burst и профилирование здесь не запускались. Если движения нет, сначала проверьте активный World, загрузку SubScene и наличие обоих компонентов.

## Источники

- [Unity Entities 1.4](https://docs.unity3d.com/Packages/com.unity.entities@1.4/manual/index.html)
- [SystemAPI.Query](https://docs.unity3d.com/Packages/com.unity.entities@1.4/manual/systems-systemapi-query.html)
- [Baker overview](https://docs.unity3d.com/Packages/com.unity.entities@1.4/manual/baking-baker-overview.html)
