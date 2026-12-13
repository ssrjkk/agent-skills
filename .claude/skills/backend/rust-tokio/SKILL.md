---
name: rust-tokio
description: "Build and test bounded async Rust tasks with Tokio channels, explicit shutdown, and cancellation semantics."
category: backend
tags: [rust, tokio, async, concurrency, runtime]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-13
---
# Rust Tokio

> Build a bounded asynchronous worker and prove that it drains and exits.

## Quick Start
Use a supported Rust toolchain (tested with Rust 1.100.1). Create a binary
crate in a new directory; the example runs without a network or service.

```bash
cargo new tokio-worker-lab
cd tokio-worker-lab
cargo add tokio@=1.54.2 --features macros,rt,sync,time,test-util
```

## When to Use
- Waiting on many concurrent I/O operations with a demand-driven runtime.
- Coordinating tasks with channels, deadlines, and explicit ownership.
- A bounded queue when producers and workers operate at different rates.
- Not for long CPU-heavy loops on an async worker; use an appropriately
  bounded blocking or CPU executor instead.

## Best Practices

### Be explicit about task ownership
- Retain the task handle and await it when shutdown must be confirmed.
  Dropping a `JoinHandle` detaches the task rather than aborting it.
- A timeout cancels the future it owns by dropping it. A timeout waiting
  on a borrowed task handle leaves the task running.
- For an abortable async task, call `abort()` and await the handle if you
  need confirmation that it stopped. A started blocking task generally
  cannot be aborted this way.

### Bounds and lifetime
- Use a bounded queue and specify overload behavior; `try_send` makes
  the full condition explicit. Do not replace backpressure with unbounded
  buffers.
- Closing or dropping all senders allows the receiver to drain previously
  accepted work. Use a shutdown budget in real applications.
- Avoid holding locks across unrelated awaits. Use a plain mutex for short
  synchronous critical sections over data; an async mutex is not a
  universal requirement.

## Dependencies
The example uses a current-thread runtime plus macros, channels and
timers. `test-util` enables paused-time tests; enable it as a dev feature
rather than a production dependency when splitting your real crate.

```bash
rustc --version
cargo tree -i tokio
```

## Examples
Replace `src/main.rs` with the entire block. It processes a bounded queue,
returns results by a one-shot channel, and waits for shutdown.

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

Run the demo and both tests:

```bash
cargo run
cargo test
```

## Step-by-Step
1. Decide who owns the work and how results or cancellation are reported.
2. Choose a queue capacity and define what the producer does when it is full.
3. Spawn the worker and keep its handle.
4. Stop accepting new jobs, drain accepted work, then await shutdown.
5. Test the full queue and timeout semantics before integrating other I/O.

## Validation
- The demo prints `7² = 49` and exits.
- The test proves a second send is rejected when a one-slot queue is full.
- The worker drains the first job and exits once senders are gone.
- Virtual time proves that timing out a borrowed task handle does not stop
  the task, and that an explicit abort is observable.
- This does not benchmark throughput or cover network deployments.

## Troubleshooting
- Missing runtime method: check Cargo features and the compiler version.
- Worker never exits: check whether a sender clone is still alive.
- No reply: inspect whether the worker failed or the requester dropped it.
- References: [Tokio channels](https://tokio.rs/tokio/tutorial/channels),
  [JoinHandle](https://docs.rs/tokio/latest/tokio/task/struct.JoinHandle.html),
  [timeout](https://docs.rs/tokio/latest/tokio/time/fn.timeout.html).
