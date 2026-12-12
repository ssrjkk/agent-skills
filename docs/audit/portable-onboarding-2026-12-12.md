# Portable export and first-run acceptance

Reviewed implementation: `e7e29f74eba0be7f59ae96a812218a912253a385`. This pass addresses interoperability of **exported files**, the first pytest route and false empty catalogs. It does not publish new registry releases.

| Check | Evidence | Limit |
| --- | --- | --- |
| Portable format | Exported 121 EN and 121 RU primary files and validated all 242 with [official skills-ref at 83021e2](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref). Both locales are checked as `<slug>/SKILL.md`. | Editorial files are intentionally separate; the compatibility `install` command still copies them unmodified. |
| Client discovery | OpenCode 1.19.6 read exported pytest instructions and Vercel Skills 1.10.1 listed pytest, in both languages, in separate disposable homes. | No model activation, no personal configuration, no claim about untested clients. |
| Built distribution | Linux wheel and sdist were installed into fresh venvs outside the source tree. Catalog paths were canonical and skill counts matched stats. The smoke exercised search, legacy bilingual installs and portable pytest exports. | GitHub's Windows check runs separately. |
| README pinned checkout | Fetched the exact documented revision, installed into a fresh venv, searched pytest and exported both languages. Copied the four Python fences out of each exported file: seven tests passed per language; changing the threshold failed exactly one test. | The shell trial ran on Linux. |
| First site route | Chromium at 320 px opened pytest, followed its export control, switched RU and OpenCode, and verified that the command and project path matched the selected skill. Switching to Jest changed both. | This tests the interface, not execution in any hosted agent. |

The export requires a new target and does not modify an agent's configuration. The published PyPI 4.1.1 artifact and the unrelated npm package were not changed.
