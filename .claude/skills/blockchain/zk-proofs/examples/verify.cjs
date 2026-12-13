const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { groth16 } = require("snarkjs");

const json = (file) => JSON.parse(readFileSync(file, "utf8"));

(async () => {
  const [keyFile, publicFile, proofFile] = process.argv.slice(2);
  const key = json(keyFile);
  const publicSignals = json(publicFile);
  const proof = json(proofFile);
  assert.deepEqual(publicSignals, ["1"]);
  assert.equal(await groth16.verify(key, publicSignals, proof), true);
  assert.equal(await groth16.verify(key, ["0"], proof), false);
  console.log("Valid proof accepted; altered public input rejected.");
})().then(
  () => process.exit(0),
  (error) => {
    console.error(error);
    process.exit(1);
  }
);
