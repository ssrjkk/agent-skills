#!/usr/bin/env bash
# Local toy circuit check with disposable keys; no chain, network or credentials.
set -euo pipefail
cd -- "$(dirname -- "$0")"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
./node_modules/.bin/circom2 range.circom --r1cs --wasm -o "$work"
node "$work/range_js/generate_witness.js" "$work/range_js/range.wasm" valid.json "$work/valid.wtns"
./node_modules/.bin/snarkjs wtns check "$work/range.r1cs" "$work/valid.wtns"
if node "$work/range_js/generate_witness.js" "$work/range_js/range.wasm" invalid.json "$work/invalid.wtns" > "$work/invalid.log" 2>&1; then
    echo "Invalid witness unexpectedly generated" >&2
    exit 1
fi
grep -q "Assert Failed" "$work/invalid.log"
printf '%s\n' 'Valid witness satisfies constraints; wrong witness rejected.'

# Test-only ceremony with fresh local contributions; not a production trust
# model. These artifacts are deleted after the check; never publish them.
snark=./node_modules/.bin/snarkjs
entropy() {
    node -e 'console.log(require("node:crypto").randomBytes(32).toString("hex"))'
}
"$snark" powersoftau new bn128 5 "$work/phase1.ptau"
"$snark" powersoftau contribute "$work/phase1.ptau" "$work/contributed.ptau" --name="toy" -e="$(entropy)"
"$snark" powersoftau prepare phase2 "$work/contributed.ptau" "$work/phase2.ptau"
"$snark" groth16 setup "$work/range.r1cs" "$work/phase2.ptau" "$work/initial.zkey"
"$snark" zkey contribute "$work/initial.zkey" "$work/exercise.zkey" --name="toy" -e="$(entropy)"
"$snark" zkey export verificationkey "$work/exercise.zkey" "$work/verification.json"
"$snark" groth16 prove "$work/exercise.zkey" "$work/valid.wtns" "$work/proof.json" "$work/public.json"
node verify.cjs "$work/verification.json" "$work/public.json" "$work/proof.json"
