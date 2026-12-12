# Agent Skills material audit · 2026-12-12

[Machine-readable destination inventory](materials-2026-12-12.json) · [Catalog](../index.html) · [Academy library](../academy/library.ru.html)

## Scope and evidence

- **227 HTML pages** and **189 Library entries** were inventoried. The structured validators check the catalog and targets: 121 bilingual skills, 20 roadmaps, 28 Library guide rows (including curated references), 13 practice entries, 2 workflows, 2 course rows, 2 reference rows and 1 video. Of these, 8 entries are from external publishers.
- **203 distinct HTTPS destinations** were inventoried after replacing the Yandex dashboard shortcut with the public [Yandex quick-start guide](https://yandex.ru/support/webmaster/ru/service/quick-start). 151 repository targets exist at the recorded source SHA, 45 destinations returned HTTP success, and 4 were confirmed with primary-source evidence after the direct probe failed. The Shopwatch link in the résumé returns HTTP 404; the résumé itself is unchanged. Two Telegram destinations returned HTTP 403 from the checker. That is inconclusive, not evidence of a dead link. No messages were sent.
- An HTTP response or an existing path says the reader has a destination. It does not validate every claim or example inside the material. The inventory records fragments without treating them as server-side resources; it does not verify every fragment, measure learning outcomes, or run every example against providers.

## Virtualization and real resource usage

- **Catalog:** the previous enhanced view retained all 121 cards in the page. It now mounts at most 24 cards after enhancement. All cards still exist as static HTML without JavaScript, and search, sort and filters cover the full list. This bounds mounted DOM, not the initial HTML payload or JavaScript memory.
- **Library:** loading used to start at 12 and grow every time “Show more” was pressed. Numbered pagination keeps at most 12 rows mounted throughout browsing and moves keyboard focus to the first result after navigation. Search and filters still run across all 189 entries. Smaller sections do not use scroll windowing.
- Pagination is an intentional alternative to scroll virtualization, not a claim that the lists use viewport windowing. The [Vue guide](https://vuejs.org/guide/best-practices/performance.html#virtualize-large-lists) and the [QEMU system introduction](https://www.qemu.org/docs/master/system/introduction.html) cover distinct topics: browser-list virtualization and guest-system emulation/acceleration. The site itself does not run a VM.
- The published examples and measured Margins evidence retain their original model IDs. The selected reference list now also records [GPT-6.3 Astra](https://developers.openai.com/api/docs/changelog). A provider listing is not validation of a skill against that model.

## Boundaries

Bookmarkable filter state and no-JavaScript content are tested separately from search and paging. A full editorial reread of all 189 descriptions and technical claims, validation against every provider/version, native mobile measurements and the operation of the linked Telegram services are outside the evidence in this report.
