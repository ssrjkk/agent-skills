# Web3 and career practice review · 2026-12-13

Four localized Academy practices complete the review of the current Practice category. These are offline simulations, not live transactions or candidate assessments.

| Practice | Verification |
| --- | --- |
| [Read a receipt](../academy/web3-receipts.html) | Chromium in both languages distinguishes no receipt from execution failure and success. An incorrect or incomplete set is rejected, and changing a verified selection hides the prior solution. Clarified the JSON-RPC encodings `0x0` and `0x1`, not just the simplified display values. Neither status establishes finality or proves a transfer happened. |
| [Receipt and finality lab](../academy/web3-finality-lab.html) | Ran the actual learner ZIP. Same-chain observations, reorganization, re-inclusion, the fixture threshold and the foreign chain matched the five expected answers. Depth cannot override a fork or a wrong chain ID. The runner now rejects duplicate JSON keys and non-standard numeric values instead of accepting ambiguous evidence. |
| [Reconciliation capstone](../academy/web3-reconciliation-capstone.html) | Running the starter ZIP reproduces three expected failures. A sample learner fix passes by filtering canonical events before deduplicating, then adding signed deltas. A learner-added test confirms that an orphaned event cannot consume a canonical ID. Local reports do not overwrite existing files. The ZIP still intentionally ships the red starter. |
| [Career evidence exercise](../academy/career-evidence.html) | Replayed a 3/4 score and correction to 4/4 in both languages. Each field now has a text verdict and a linked description; changing an answer hides the old verdict. The download contains classifications' pass/fail checks, not private application data. Browser assertions confirm no network submissions; export is a local blob. The grading function now rejects sparse answer arrays. |

Replay: `python -m pytest -q tests/test_academy_web3.py tests/test_academy_web3_lab.py tests/test_academy_web3_capstone.py tests/test_academy_career.py` and `python scripts/check_responsive.py`. Public archives are compared byte-for-byte with their editable sources before executing the tests.

References: [Ethereum JSON-RPC receipts](https://ethereum.org/developers/docs/apis/json-rpc/#eth_gettransactionreceipt), [EIP-658](https://eips.ethereum.org/EIPS/eip-658), and [RFC 8259 JSON object names](https://www.rfc-editor.org/rfc/rfc8259#section-4). No RPC endpoint, wallet, funds, real applicant data or recruiter communication was used.
