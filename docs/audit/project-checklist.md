# Project audit checklist

The [Library verification log](../academy/library.html#verification) is the source of truth for the material-by-material review. A build or HTTP link check is not a review of teaching content. A local fixture run is not a measurement of production effectiveness.

Use the evidence below as a baseline for the final audit, not as a permanent pass. Recheck changed surfaces, mark remaining limitations, and retain the tested revision, environment, sample and reproduction instructions.

| Surface | Existing evidence to build on | Still required before closing the project audit |
| --- | --- | --- |
| First use and portable skills | [Portable onboarding](portable-onboarding-2026-12-12.md) documents a pinned source install and the EN/RU export workflow. | Retest on clean supported platforms and listed clients; distinguish format validation from model behavior, and Git installs from public registry packages. |
| Site and accessibility | [Site hard review](site-hard-review-2026-12-12.md) and [Matrix search regression](llm-evals-and-search-2026-12-12.md). | On the final revision replay keyboard navigation, EN/RU, light/dark, mobile widths, search, filters, failure states, proof links and downloads. Include manual assistive-technology limitations. |
| All library materials | [December 12 link baseline](materials-2026-12-12.md), [verification log design](library-verification-2026-12-12.md), and individual reports linked from the journal. | Account for every material ID, including external articles, video, references and guides. Record source, language, scope, observed result, and blocked cases separately. |
| CLI and data handling | [Remote registry search](registry-search-2026-12-12.md) covers normal and malformed input. | Replay documented commands, offline and remote fallbacks, installer safety and error messages on the final wheel and source distribution. |
| Packaging and consistency | README/npm snapshots, site consistency and package smoke jobs are already automated. | Compare exact published package contents and installation instructions. Report registry discrepancies without modifying a registry as part of this audit. |
| Build, security and publication | GitHub validates Python 3.10–3.13, performs dependency and CodeQL checks, and deploys from successful builds. | Review findings defensively, verify pages and archives byte-for-byte against the final published revision, and distinguish automated checks from a complete security review. |

## December 13: installed CLI smoke test

For the Data/Database audit candidate on Linux with Python 3.12, built the
sdist and wheel in isolation, installed the local wheel into an empty
virtual environment, and ran the installed CLI outside the checkout with
no `PYTHONPATH`. Remote search found FastAPI in the public Pages registry;
bundled validation checked all 121 skills (0 errors or warnings); Russian
export produced `fastapi/SKILL.md` in the requested new directory. The
installed distribution metadata reported 4.1.1. This verifies the locally
built wheel only, not the registry release or every platform.

## December 13: guide language and keyboard entry

[Guide localization replay](guide-localization-2026-12-13.md) covers English
and Russian site preferences, labelled destinations and authored language,
keyboard entry, return navigation, and a no-JavaScript fallback. Other
assistive technology and the final revision still need separate checks.

## December 13: language settings with blocked storage

A Chromium replay reproduced a stuck language toggle when localStorage was
blocked: after selecting Russian, another click kept the menu in Russian.
The site now uses an in-page preference during the session and takes the
browser locale as the initial fallback. Unrecognized persisted values are
ignored. The EN/RU guide index toggles both ways at 320 px with storage
blocked; a Russian browser also ignores an invalid stored locale.
