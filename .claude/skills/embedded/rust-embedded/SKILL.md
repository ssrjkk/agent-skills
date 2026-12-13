---
name: rust-embedded
description: "Use a no_std library and hardware abstraction when separating small device logic from board-specific startup, clocks, pins and timers."
category: embedded
tags: [rust, embedded, microcontroller, no-std, arm, risc-v]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-05-14
version: 1.1.0
updated: 2026-12-13
---
# Rust Embedded

## Quick Start

The crate debounces a benign active-low pushbutton using embedded-hal 1.0.0. It needs no linker script, startup code or connected board for the host test.

```bash
cd examples
cargo test --locked
rustup target add thumbv7em-none-eabihf
cargo check --locked --target thumbv7em-none-eabihf
```

## When to Use

Use a no_std library and hardware abstraction when separating small device logic from board-specific startup, clocks, pins and timers.

## Step-by-Step

1. Use no_std for the reusable logic and keep board-specific setup in its firmware crate. Start from the board's datasheet and HAL example rather than guessing MCU part, pin polarity or clock tree.

2. Pick a sample period the application can sustain; three consecutive readings at that cadence are a policy, not a duration guarantee. Do not call this in a busy loop and assume it rejects real switch chatter.

3. Propagate pin errors explicitly; the sample does not count a failed read toward an edge. Decide whether the application must reset debounce state after a long gap.

4. Cross-check one appropriate compilation target as an early gate; choose the actual board's target and memory layout for integration. This Cortex-M target example is not valid for every Cortex-M or RISC-V chip.

## Examples

- [src/lib.rs](./examples/src/lib.rs)
- [Cargo.toml](./examples/Cargo.toml)

```rust
// The board chooses and configures the pin and calls this at a fixed cadence.
let event = debouncer.sample_active_low(&mut pin)?;
```

## Validation

Host tests assert chatter rejection, press/release and propagation of a fake input-pin failure. Cargo check on the bare-metal target checks dependencies and types without linking a complete image.

Verified with Rust 1.85.1 and embedded-hal 1.0.0: two host tests passed and the thumbv7em-none-eabihf target check succeeded.

## Troubleshooting

A pass is not proof of working GPIO, interrupt timing, firmware size or board behavior. Check the physical signal and poll cadence in the actual device before relying on the sample.

## Sources

- [The Embedded Rust Book](https://docs.rust-embedded.org/book/)
- [embedded-hal 1.0.0 digital traits](https://docs.rs/embedded-hal/1.0.0/embedded_hal/digital/index.html)
- [Rust ARM embedded targets](https://doc.rust-lang.org/rustc/platform-support/thumbv7em-none-eabi.html)
