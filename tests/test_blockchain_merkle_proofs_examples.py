"""Run the Merkle tree helper: documented allowlist output, proof checks and domain separation."""

from __future__ import annotations

import hashlib
import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/blockchain/merkle-proofs"
FENCE = re.compile(r"(?m)^\x60\x60\x60(\w+)\n([\s\S]*?)^\x60\x60\x60$")
ALLOWLIST = [b"0xada", b"0xgrace", b"0xalan", b"0xedsger", b"0xbarbara"]


def _fences(edition: str) -> list[tuple[str, str]]:
    return FENCE.findall((SKILL / edition).read_text(encoding="utf-8"))


def _blocks() -> dict[str, str]:
    english = _fences("SKILL.md")
    texts = [source for language, source in english if language == "text"]
    return {
        "shape": texts[0],
        "python": next(source for language, source in english if language == "python"),
        "output": texts[1],
        "verdict": texts[2],
    }


def test_both_editions_share_identical_code_blocks() -> None:
    english = _fences("SKILL.md")
    assert english == _fences("SKILL.ru.md")
    assert [language for language, _ in english] == ["text", "python", "text", "text"]


def test_cli_prints_the_documented_root_and_proofs(tmp_path: Path) -> None:
    blocks = _blocks()
    script = tmp_path / "merkle.py"
    script.write_text(blocks["python"], encoding="utf-8")
    run = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30, check=False)
    assert run.returncode == 0 and run.stderr == ""
    assert run.stdout.strip() == blocks["output"].strip()
    lines = run.stdout.strip().splitlines()
    assert len(lines) == 7
    assert lines[0] == "root: e766936e9a856599e8c66deff25572076e62236f10413b843e88a6be6c728d63"
    assert len(lines[0].split(": ", 1)[1]) == 64
    assert lines[1:5] == [
        "ada: proof 3 hashes, valid True",
        "grace: proof 3 hashes, valid True",
        "alan: proof 3 hashes, valid True",
        "edsger: proof 3 hashes, valid True",
    ]
    assert lines[5] == "barbara: proof 1 hashes, valid True"
    assert lines[6] == "outsider: False"
    for needle in ("odd node promoted", "proof(0xada) = [L1, N23, L4] -> 3 hashes", "proof(0xbarbara) = [N0123] -> 1 hash"):
        assert needle in blocks["shape"], needle


def test_tree_shape_proofs_and_negative_cases(tmp_path: Path) -> None:
    script = tmp_path / "merkle.py"
    script.write_text(_blocks()["python"], encoding="utf-8")
    module = runpy.run_path(str(script))
    build_tree, leaf_hash, node_hash = module["build_tree"], module["leaf_hash"], module["node_hash"]
    root, proof, verify = module["root"], module["proof"], module["verify"]

    with pytest.raises(ValueError, match="at least one leaf"):
        build_tree([])

    single = build_tree([b"only"])
    assert len(single) == 1 and root(single) == leaf_hash(b"only")
    assert proof(single, 0) == [] and verify(b"only", [], root(single)) is True

    levels = build_tree(ALLOWLIST)
    top = root(levels)
    assert [len(level) for level in levels] == [5, 3, 2, 1]
    assert [len(proof(levels, index)) for index in range(5)] == [3, 3, 3, 3, 1]
    assert all(verify(entry, proof(levels, index), top) for index, entry in enumerate(ALLOWLIST))

    ada = proof(levels, 0)
    assert verify(ALLOWLIST[0], ada, top) is True
    assert verify(b"0xmallory", proof(levels, 4), top) is False  # outsider with barbara's proof
    assert verify(b"0xad!", ada, top) is False  # one byte changed in the leaf
    assert verify(ALLOWLIST[0], list(reversed(ada)), top) is False  # siblings folded bottom-up
    assert verify(ALLOWLIST[0], [ada[0], ada[2], ada[1]], top) is False  # wrong level order
    assert verify(ALLOWLIST[0], [ada[0], levels[0][4], ada[2]], top) is False  # replaced sibling
    assert verify(ALLOWLIST[0], ada, root(build_tree([b"0xada"]))) is False  # different root

    internal = levels[1][0]
    assert verify(internal, proof(levels, 1), top) is False  # 0x01 node re-hashed as a 0x00 leaf
    assert verify(internal, [], internal) is False
    assert leaf_hash(b"x") != hashlib.sha256(b"x").digest()
    assert leaf_hash(b"x") != node_hash(b"x", b"x")
    assert node_hash(b"a", b"b") == node_hash(b"b", b"a")

    three = build_tree([b"a", b"b", b"c"])
    assert verify(b"c", proof(three, 2), root(three)) is True
    padded = build_tree([b"a", b"b", b"c", b"c"])
    assert root(three) != root(padded)  # promotion, not duplicated-leaf padding
    assert root(build_tree(ALLOWLIST)) == top


def test_verdict_table_matches_the_documented_rules() -> None:
    table = _blocks()["verdict"]
    for needle in (
        "the sibling path rebuilds the root",
        "outsider leaf (0xmallory), barbara's proof",
        "siblings reversed or from the wrong level",
        "internal node hash passed as leaf data",
        "single-leaf tree, empty proof",
        "empty leaf list",
    ):
        assert needle in table, needle
