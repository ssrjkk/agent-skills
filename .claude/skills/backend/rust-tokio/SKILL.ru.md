---
name: rust-tokio
description: "Build and test bounded async Rust tasks with Tokio channels, explicit shutdown, and cancellation semantics."
category: backend
tags: [rust-tokio, backend, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: rust-tokio
---
# Rust Tokio

> Соберите асинхронного воркера с ограниченной очередью и проверьте его завершение.

## Быстрый старт
Возьмите поддерживаемый Rust (проверено на Rust 1.100.1). Создайте
исполняемый крейт в новом каталоге. Пример не требует сети или сервиса.

```bash
cargo new tokio-worker-lab
cd tokio-worker-lab
cargo add tokio@=1.54.2 --features macros,rt,sync,time,test-util
```

## Когда использовать
- Ожидание множества операций ввода-вывода в асинхронном рантайме.
- Координация задач через каналы, дедлайны и явное владение.
- Ограниченная очередь, если источники и обработчики работают с разной скоростью.
- Не запускайте длительный CPU-цикл на async-потоке; перенесите работу
  в ограниченный блокирующий или вычислительный пул.

## Лучшие практики

### Владение задачами
- Храните дескриптор и дожидайтесь его, если завершение нужно подтвердить.
  Уничтожение `JoinHandle` отсоединяет задачу, а не останавливает её.
- Таймаут отменяет принадлежащий ему future уничтожением. Таймаут ожидания
  заимствованного дескриптора не останавливает саму задачу.
- Для отменяемой async-задачи вызовите `abort()` и дождитесь дескриптора,
  если нужно подтвердить остановку. Уже начатую блокирующую задачу так
  обычно нельзя отменить.

### Ограничения и жизненный цикл
- Ограничьте очередь и определите поведение при переполнении. `try_send`
  явно сообщает о полной очереди. Не заменяйте обратное давление безлимитным буфером.
- Если закрыть или уничтожить все отправители, получатель сможет обработать
  ранее принятые задачи. В рабочей системе ограничьте время завершения.
- Не удерживайте блокировки на время несвязанных await. Для короткой
  синхронной работы с данными подходит обычный mutex; async mutex не обязателен.

## Зависимости
Пример использует однопоточный рантайм, макросы, каналы и таймеры.
Вспомогательная возможность `test-util` нужна для виртуального времени;
в рабочем крейте можно вынести её в dev-зависимость.

```bash
rustc --version
cargo tree -i tokio
```

## Примеры
Замените `src/main.rs` всем блоком. Он обрабатывает ограниченную очередь,
возвращает результат одноразовым каналом и дожидается завершения.

```rust
use tokio::{
    sync::{mpsc, oneshot},
    task::JoinHandle,
};

type Job = (u32, oneshot::Sender<Option<u32>>);

async fn worker(mut jobs: mpsc::Receiver<Job>) {
    while let Some((value, reply)) = jobs.recv().await {
        // The client may stop waiting; dropping a reply must not crash the worker.
        let _ = reply.send(value.checked_mul(value));
    }
}

fn start() -> (mpsc::Sender<Job>, JoinHandle<()>) {
    let (tx, rx) = mpsc::channel(1);
    (tx, tokio::spawn(worker(rx)))
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let (tx, task) = start();
    let (reply, result) = oneshot::channel();
    tx.send((7, reply)).await.expect("worker alive");
    drop(tx); // No further sends. The worker drains accepted jobs and exits.
    let square = result.await.expect("reply delivered").expect("no overflow");
    task.await.expect("worker exited without panic");
    println!("7² = {square}");
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::{future::pending, time::Duration};
    use tokio::{sync::mpsc::error::TrySendError, time::timeout};

    #[tokio::test]
    async fn queue_is_bounded_and_drains() {
        let (tx, rx) = mpsc::channel(1);
        let (reply, result) = oneshot::channel();
        tx.try_send((7, reply)).unwrap();
        let (another, _) = oneshot::channel();
        assert!(matches!(tx.try_send((8, another)), Err(TrySendError::Full(_))));

        let task = tokio::spawn(worker(rx));
        drop(tx);
        let answer = timeout(Duration::from_secs(1), result).await.unwrap().unwrap();
        assert_eq!(answer, Some(49));
        timeout(Duration::from_secs(1), task).await.unwrap().unwrap();
    }

    #[tokio::test(start_paused = true)]
    async fn timeout_does_not_cancel_a_borrowed_task_handle() {
        let mut task = tokio::spawn(pending::<()>());
        assert!(timeout(Duration::from_secs(1), &mut task).await.is_err());
        assert!(!task.is_finished());
        task.abort();
        assert!(task.await.unwrap_err().is_cancelled());
    }
}
```

Запустите демонстрацию и оба теста:

```bash
cargo run
cargo test
```

## Пошаговый процесс
1. Определите владельца работы и способ получить результат или сигнал об отмене.
2. Выберите ёмкость очереди и поведение при её заполнении.
3. Запустите воркер, сохранив дескриптор задачи.
4. Перестаньте принимать работу, обработайте очередь и дождитесь завершения.
5. Проверьте переполнение и таймаут до подключения других операций ввода-вывода.

## Валидация
- Демонстрация выводит `7² = 49` и завершается.
- Второй запрос не принимается, когда единственное место занято.
- Воркер обрабатывает первый запрос и завершается без отправителей.
- Виртуальное время показывает, что таймаут заимствованного дескриптора
  не завершает задачу, а явную отмену можно подтвердить.
- Производительность и сетевой деплой не проверяются.

## Решение проблем
- Не найден метод рантайма: проверьте возможности Cargo и версию компилятора.
- Воркер не завершается: проверьте, жив ли какой-то клон отправителя.
- Нет ответа: проверьте ошибку воркера и состояние получателя ответа.
- Источники: [каналы Tokio](https://tokio.rs/tokio/tutorial/channels),
  [JoinHandle](https://docs.rs/tokio/latest/tokio/task/struct.JoinHandle.html),
  [timeout](https://docs.rs/tokio/latest/tokio/time/fn.timeout.html).
