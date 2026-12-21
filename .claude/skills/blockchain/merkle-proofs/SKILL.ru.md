---
name: merkle-proofs
description: "Стройте деревья Меркла и проверяйте доказательства включения: разделённое по доменам хеширование листьев и узлов, доказательства с сортированными парами, доверенный корень, продвижение нечётного узла и проверка allowlist в контракте."
category: blockchain
tags: [merkle-tree, proofs, allowlist, inclusion-proof, hashing, blockchain, integrity, solidity]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-12-21
updated: 2026-12-21
language: ru
original: merkle-proofs
author: ssrjkk
---

# Доказательства Меркла

> Один корень фиксирует целый список, а путь из хешей доказывает, что элемент в нём есть. Ошибётесь в конвенции — и доказать можно будет что угодно.

## Быстрый старт
1. Решите, что такое один лист (адрес, `address + amount`, фрагмент файла), и кодируйте его канонически до хеширования; хешируйте листья как `H(0x00 || leaf)`, а внутренние узлы как `H(0x01 || left || right)`.
2. Постройте дерево вне сети через `build_tree`, опубликуйте только корень через доверенный путь и выдайте каждому пользователю хеши-соседи из `proof(levels, index)`.
3. Проверяйте на другой стороне через `verify(leaf, siblings, root)`; один изменённый байт в листе, соседе или корне превращает результат в `False`.

## Когда использовать
- Allowlist для аирдропов, пресейлов, пропусков на минт или закрытых функций, когда хранить все адреса в контракте дороже, чем один 32-байтовый корень, а каждый пользователь присылает доказательство.
- Лёгкие клиенты, мосты и роллапы, доказывающие, что транзакция или запись состояния входит в корень блока или состояния.
- Журналы прозрачности и проверки целостности больших данных: опубликуйте корень сейчас, а элемент раскройте позже вместе с доказательством.
- Не для сокрытия элемента: доказательство Меркла раскрывает проверяющему лист и соседей; если само членство должно оставаться приватным, используйте обязательство или zero-knowledge доказательство (см. `blockchain/zk-proofs`).
- Для цепочки доверия вокруг опубликованных артефактов смотрите `security/supply-chain`.

## Лучшие практики
- **Разделяйте домены листьев и узлов.** Хешируйте листья как `H(0x00 || leaf)`, а внутренние узлы как `H(0x01 || left || right)`. Без префиксов атакующий может выдать байты внутреннего узла за лист (second-preimage) и «доказать» значение, которого никто не добавлял; RFC 6962 (Certificate Transparency) использует именно эти префиксы по этой причине.
- **Зафиксируйте кодирование листа до хеширования.** Хешируйте одно каноническое байтовое представление: в Solidity `keccak256(abi.encode(address, amount))` или двойной хеш листа (`keccak256(bytes.concat(keccak256(abi.encode(...))))`), но никогда `abi.encodePacked` по полям переменной длины, чья конкатенация неоднозначна. Выберите либо префиксы, либо двойное хеширование и используйте один выбор в построителе, проверяющем и тестах.
- **Сортируйте пары, список держите снизу вверх.** Сортировка `(left, right)` до хеширования даёт `H(a, b) == H(b, a)`, поэтому элементу доказательства не нужен бит стороны, а `MerkleProof.verify` из OpenZeppelin принимает плоский массив. Сам массив обязан идти от уровня листьев вверх: обратный порядок сворачивает соседей на неверных уровнях и не сходится. Сортированный построитель с упорядоченным проверяющим (или наоборот) расходятся на каждом доказательстве.
- **Корень — якорь доверия.** Дерево с любым листом может построить кто угодно; членство доказывает только то, что корень пришёл от доверенного источника (хранилище контракта, заданное при деплое, подписанное сообщение, заголовок блока). Никогда не берите корень из того же недоверенного payload, что и доказательство.
- **Стройте вне сети, проверяйте в контракте.** Полное дерево занимает O(N) памяти и хеширований; доказательство — O(log N) хешей: 3 для 5 листьев, 20 для миллиона, 32 для 2^32. Не храните дерево в контракте и не отправляйте весь allowlist в контракт ради экономии нескольких тысяч газа.
- **Продвигайте нечётный узел, никогда не дублируйте последний лист.** Дополнение нечётного уровня хешированием последнего узла с самим собой позволяет двум разным спискам листьев дать один корень (это уязвимость CVE-2012-2459 в деревьях Меркла Bitcoin 2012 года). Продвигайте оставшийся узел без изменений, как делает `build_tree`. Учтите: здесь раскладка — простое попарное продвижение, а не разбиение Certificate Transparency по наибольшей степени двойки.
- **Привяжите доказательство к контексту.** Включите в лист chain id, адрес проверяющего контракта и назначение (или одноразовый nonce пользователя) либо проверяйте подписанный корень, чтобы доказательство из одного allowlist нельзя было повторить в другом. Для одноразовых заявок записывайте использованный хеш листа в контракте в той же транзакции, что и заявку.
- **Тестируйте негативные случаи и одну настоящую сверку.** Чужой лист, посторонний лист, подменённый сосед, перевёрнутое доказательство, изменённый корень, пустой список, один лист, нечётное число листьев и внутренний узел, выданный за лист, должны падать или вести себя как задокументировано. Добавьте один вектор из этого скрипта, проверенный настоящим Solidity-верификатором (`MerkleProof.verify` в Foundry или Hardhat), до деплоя: SHA-256 здесь и `keccak256` в EVM — разные функции, и корни у них не совпадают.
- **Считайте газ.** Проверка в контракте хеширует по разу на элемент доказательства (десятки тысяч газа суммарно); держите деревья сбалансированными, доказательства короче для частых вызывающих и не делайте лишних хеширований.

## Зависимости
Python 3.10+ и стандартная библиотека (`hashlib`) для примера. Для проверки в контракте: OpenZeppelin Contracts `MerkleProof` и Foundry или Hardhat для сверки.

## Примеры

Allowlist из пяти записей, форма дерева и размеры доказательств, которые выдаёт помощник:

```text
leaves:   0xada   0xgrace  0xalan  0xedsger  0xbarbara
level 0:  L0      L1       L2      L3        L4        L = H(0x00 || entry)
level 1:  N01     N23      L4                          N = H(0x01 || sorted pair); odd node promoted
level 2:  N0123   L4
root:     H(0x01 || sorted(N0123, L4))
proof(0xada) = [L1, N23, L4] -> 3 hashes     proof(0xbarbara) = [N0123] -> 1 hash
```

Построитель и проверяющий `merkle.py`: листья и узлы разделены по доменам, пары отсортированы, нечётный узел поднимается без изменений, а демо проверяет каждую запись allowlist и одного постороннего.

```python
import hashlib


def leaf_hash(data: bytes) -> bytes:
    """Domain-separated leaf: the 0x00 prefix stops an internal node being passed off as a leaf."""
    return hashlib.sha256(b"\x00" + data).digest()


def node_hash(left: bytes, right: bytes) -> bytes:
    """Sorted pair hashing makes a proof independent of which side a sibling is on."""
    a, b = sorted((left, right))
    return hashlib.sha256(b"\x01" + a + b).digest()


def build_tree(leaves: list[bytes]) -> list[list[bytes]]:
    """Return levels bottom-up; an odd node is promoted to the next level unchanged."""
    if not leaves:
        raise ValueError("at least one leaf is required")
    levels = [[leaf_hash(item) for item in leaves]]
    while len(levels[-1]) > 1:
        current = levels[-1]
        nxt = [
            node_hash(current[i], current[i + 1]) if i + 1 < len(current) else current[i]
            for i in range(0, len(current), 2)
        ]
        levels.append(nxt)
    return levels


def root(levels: list[list[bytes]]) -> bytes:
    return levels[-1][0]


def proof(levels: list[list[bytes]], index: int) -> list[bytes]:
    siblings: list[bytes] = []
    for level in levels[:-1]:
        if index % 2 == 0:
            if index + 1 < len(level):
                siblings.append(level[index + 1])
        else:
            siblings.append(level[index - 1])
        index //= 2
    return siblings


def verify(data: bytes, siblings: list[bytes], expected_root: bytes) -> bool:
    node = leaf_hash(data)
    for sibling in siblings:
        node = node_hash(node, sibling)
    return node == expected_root


if __name__ == "__main__":
    allowlist = [b"0xada", b"0xgrace", b"0xalan", b"0xedsger", b"0xbarbara"]
    levels = build_tree(allowlist)
    print("root:", root(levels).hex())
    for index, who in enumerate(("ada", "grace", "alan", "edsger", "barbara")):
        siblings = proof(levels, index)
        print(f"{who}: proof {len(siblings)} hashes, valid {verify(allowlist[index], siblings, root(levels))}")
    print("outsider:", verify(b"0xmallory", proof(levels, 4), root(levels)))
```

Что печатает `python merkle.py` — корень, валидное доказательство для каждой записи allowlist и отклонённый посторонний:

```text
root: e766936e9a856599e8c66deff25572076e62236f10413b843e88a6be6c728d63
ada: proof 3 hashes, valid True
grace: proof 3 hashes, valid True
alan: proof 3 hashes, valid True
edsger: proof 3 hashes, valid True
barbara: proof 1 hashes, valid True
outsider: False
```

Что меняет вердикт и почему:

```text
situation                                    verify()    why
honest leaf, proof and root                   True       the sibling path rebuilds the root
outsider leaf (0xmallory), barbara's proof    False      the leaf hash is not in the tree
one byte changed in the leaf                  False      a new leaf hash cannot rebuild the root
siblings reversed or from the wrong level     False      each sibling must be folded bottom-up
one sibling replaced by another hash          False      the path ends at a different digest
internal node hash passed as leaf data        False      0x01-prefixed bytes are re-hashed with 0x00
single-leaf tree, empty proof                 True       the root is the leaf hash itself
empty leaf list                               ValueError a tree needs at least one leaf
```

## По шагам
1. Определите payload листа и его каноническое кодирование (например, `(address, amount)`); запишите это в комментарий-спецификацию или интерфейс, чтобы построитель и все проверяющие использовали одно и то же.
2. Постройте дерево вне сети: листья с `0x00`, узлы с `0x01` по отсортированным парам, нечётные узлы продвигаются; сохраните корень и все доказательства.
3. Опубликуйте корень через доверенный путь (инициализируйте им хранилище контракта, подпишите или закрепите в заголовке блока) и не меняйте его для этой версии списка.
4. Раздайте каждому пользователю его лист и путь соседей; никогда не отправляйте весь allowlist каждому.
5. На проверяющей стороне: пересчитайте хеш листа, сверните соседей снизу вверх, сравните с доверенным корнем, а для одноразовых заявок отметьте лист использованным в той же транзакции.
6. Сверьте одно доказательство настоящим верификатором, который используют ваши пользователи (OpenZeppelin `MerkleProof.verify` и идентичное кодирование листа), до деплоя.
7. При изменении списка постройте новое дерево, опубликуйте новый версионированный корень и оставьте заявки по старому корню открытыми или явно мигрируйте; никогда не подменяйте корень под существующей заявкой.

## Валидация
- `python merkle.py` завершается с кодом 0 и печатает семь задокументированных строк: 64-символьный hex-корень, `ada`, `grace`, `alan`, `edsger` с 3-хешевыми доказательствами и `valid True`, `barbara` с 1-хешевым доказательством и `valid True`, а также `outsider: False`.
- `build_tree([])` вызывает `ValueError`; один лист даёт корень, равный `leaf_hash(leaf)`, и пустое доказательство, которое проходит проверку.
- Каждая запись allowlist проходит с её доказательством; изменение листа, замена соседа, обратный порядок доказательства или изменённый корень дают `False`; внутренний узел, выданный за лист, не проходит — ровно за это отвечают префиксы `0x00`/`0x01`.
- Вывод детерминирован: одни и те же листья в одном порядке всегда дают один корень; при нечётном числе листьев (1, 3, 5) оставшийся узел продвигается, а не хешируется сам с собой.

## Решение проблем
- Проверка в контракте возвращает false для всех доказательств: проверяющий и построитель разошлись в кодировании листа (`abi.encodePacked` против `abi.encode`), хеш-функции (keccak256 против SHA-256), порядке пар (сортировка против порядка) или префиксах; воспроизведите проверку вне сети с точной контрактной конвенцией и чините построитель.
- Кажется, что проходит любой лист: возможно, листья и узлы хешируются одной функцией без префиксов или корень читается из того же payload, что и доказательство; добавьте разделение `0x00`/`0x01` и тест с внутренним узлом, выданным за лист.
- Доказательство из маленького дерева не проходит только у части пользователей: проверьте продвижение нечётного уровня и границу `index + 1 < len(level)`; продвинутый узел не добавляет соседа на этом уровне.
- Доказательства стали короче или длиннее после правки списка: дерево перестроено с другим числом или порядком листьев; перегенерируйте все доказательства из того же вывода сборки, что дал корень.
- Доказательство пользователя перестало работать после обновления: корень изменился; версионируйте корни, держите старые заявки привязанными к старому корню или мигрируйте их осознанно.
- Один лист можно заявить дважды: использование нигде не записывается; сохраняйте `claimed[leafHash] = true` в контракте в той же транзакции, что и перевод или минт.
- Сгенерированное доказательство указывает на не того соседа или выглядит бессмыслицей: `proof` не проверяет границы `index`; проверяйте `index < len(leaves)`, храните индекс рядом с записью каждого пользователя и перегенерируйте доказательства из того же вывода сборки, что дал корень.

## Первоисточники
- [Wikipedia: Merkle tree](https://en.wikipedia.org/wiki/Merkle_tree) · [RFC 6962: Certificate Transparency](https://datatracker.ietf.org/doc/html/rfc6962) · [RFC 9162: Certificate Transparency 2.0](https://www.rfc-editor.org/rfc/rfc9162.html)
- [OpenZeppelin: cryptography utilities (MerkleProof)](https://docs.openzeppelin.com/contracts/5.x/api/utils/cryptography) · [MerkleProof.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/contracts/utils/cryptography/MerkleProof.sol)
- [Ethereum: Patricia Merkle Trie](https://ethereum.org/en/developers/docs/data-structures-and-encoding/patricia-merkle-trie/)
