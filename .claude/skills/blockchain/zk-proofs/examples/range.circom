pragma circom 2.2.2;

// Educational statement: a private synthetic puzzle number is in [8, 15].
// Range and boolean constraints are explicit; no externally attested claim.
template PuzzleRange() {
    signal input secret;
    signal input puzzleLevel;
    signal input bits[4];

    for (var i = 0; i < 4; i++) {
        bits[i] * (bits[i] - 1) === 0;
    }
    secret === bits[0] + 2 * bits[1] + 4 * bits[2] + 8 * bits[3];
    bits[3] === puzzleLevel;
    puzzleLevel === 1;
}

component main {public [puzzleLevel]} = PuzzleRange();
