---
name: zk-proofs
description: "Use audited proof systems to verify a precisely specified statement without revealing all inputs. This toy Groth16 puzzle runs completely locally after installing dependencies."
category: blockchain
tags: [zk-proofs, circom, snarkjs, cryptography, blockchain]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
created: 2026-05-14
version: 1.1.0
updated: 2026-12-13
---
# Zero-Knowledge Proofs

## Quick Start

Pin the toolchain and use synthetic values. The provided shell script exercises Circom 2.2.3 via circom2 0.2.23, plus snarkjs 0.7.6 and Node 24. It emits temporary files and no chain transactions.

```bash
cd examples
npm install
bash check.sh
```

## When to Use

Use audited proof systems to verify a precisely specified statement without revealing all inputs. This toy Groth16 puzzle runs completely locally after installing dependencies.

## Step-by-Step

1. Write the exact statement and public-input contract before constructing constraints. The exercise proves existence of a four-bit value with its top bit 1; it proves nothing about identity, ownership or an externally sourced value.

2. Encode range and boolean rules as constraints. Witness calculation is not an independent proof of soundness, and a successful run does not exclude missing constraints.

3. Check negative cases that exercise the actual constraints. The fixture rejects the inconsistent secret 19; the verifier must also reject changing the public input from 1 to 0 on the valid proof.

4. Deploy nothing from this exercise. Its one-party, throwaway ceremony is not an acceptable production trust model. Real use needs independently reviewed circuits, auditable setup, and verification of expected signals, statement identity, and application context.

## Examples

- [range.circom](./examples/range.circom)
- [check.sh](./examples/check.sh)

```circom
// Four bits constrain the private puzzle value to four-bit integers.
for (var i = 0; i < 4; i++) {
    bits[i] * (bits[i] - 1) === 0;
}
secret === bits[0] + 2 * bits[1] + 4 * bits[2] + 8 * bits[3];
```

## Validation

A correct run accepts the witness and the proof, rejects the wrong witness and altered public signal, and sees exactly one public value. Do not expose witness files in logs, diagnostics or source control.

## Troubleshooting

Privacy covers only what the protocol hides: public inputs, repeated proof metadata and application side channels can reveal information. Nothing here audits production cryptography or measures prover scalability.

## Sources

- [Circom constraint generation](https://github.com/iden3/circom/blob/master/mkdocs/docs/circom-language/constraint-generation.md)
- [snarkjs Groth16 workflow](https://github.com/iden3/snarkjs)
