# Package release runbook / Выпуск пакетов

The site, source tarballs and public registries are separate. A successful Pages deployment does not publish a package. Do not replace or describe an existing version as a new release.

The prepared source version is **4.1.2**; PyPI 4.1.1 remains a known incomplete
distribution. This is a candidate, not a publication. Use the reviewed Git
checkout until the exact 4.1.2 registry artifacts have been installed and checked.
The workflow rejects an already registered version before building; non-404
registry errors also stop preparation.

## Before activating publishing

1. Confirm the owner-controlled npm scope; the unscoped name is occupied by another project. The checkout npm package is intentionally marked private, but a locally packed tarball remains installable. Rename the package and update import examples after ownership is confirmed. Keep the `agent-skills` executable.
2. In GitHub, configure environment `pypi` with only branch `main` allowed, required reviewers, no self-review or admin bypass where supported. Recheck protection against the repository's plan; if these controls cannot be enforced, leave publishing disabled.
3. In [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/adding-a-publisher/), configure the existing project for GitHub `ssrjkk/agent-skills`, workflow `pypi.yml`, environment `pypi`. No API token is passed. Remove obsolete stored release tokens only under the owner's credential-rotation process.
4. After the release checklist is satisfied, choose an unused version, update version metadata, and wait for exact-main Validate & Deploy and CodeQL. An authorized maintainer creates its matching tag on that exact commit. Dispatch **Prepare or publish to PyPI** on `main` with the tag and `publish=false` to build and test without requesting registry credentials.
5. Only after the protected configuration is verified, enable `PUBLISH_TO_PYPI` and explicitly dispatch with `publish=true`. The job verifies latest exact-main push workflows, builds and tests both distributions, transfers the checked files with SHA-256, then asks the protected environment to publish via OIDC. A tag alone is not a publish event.
6. In fresh environments outside the checkout, install the exact public version from each supported registry. Repeat the CLI checks below and verify the registry description: the primary quickstart must be runnable, link to the right repository and not point at a deleted installer. Publish a GitHub Release only after the public artifacts are verified; this workflow does not create GitHub releases.

## Acceptance checks

- GitHub's `Installed packages` jobs install the wheel and sdist on Ubuntu and Windows. The smoke check compares every bundled skill file to its checkout counterpart, runs stats, finds the exact `pytest` and `margins` search results, installs both languages to a disposable folder, and calls `margins --help`.
- To run the same check against local builds: `python -m build`, then `python scripts/check_installed_package.py dist/*.whl dist/*.tar.gz` in Bash with a clean `dist/`. The script uses separate virtual environments and working directories for both archives.
- The installed Python check also compares the metadata, imported SDK version
  and both CLI version outputs to `pyproject.toml`.
- npm CI packs and installs the private tarball offline, then runs the installed executable. This is evidence for that tarball, not for the unrelated registry package with the same name.

## Кратко по-русски

- Сайт, локальные сборки и реестры выпускаются отдельно. Одноимённый пакет npm принадлежит другому проекту: не публикуйте под этим именем. Локальный архив можно собрать через `npm pack` в каталоге `npm`.
- Окружение `pypi` должно разрешать только `main`, требовать проверяющего и не позволять автору подтверждать свой запуск. На PyPI задайте доверенного издателя для `ssrjkk/agent-skills`, `pypi.yml`, окружения `pypi`. Пока это не подтверждено, оставьте публикацию выключенной.
- Сначала новый номер версии, обе успешные проверки точного коммита и тег на нём. Затем ручной пробный запуск с `publish=false`. Только после проверки и разрешения включайте `PUBLISH_TO_PYPI` и запускайте отдельно с `publish=true`. Сам тег больше ничего не публикует.
- Проверяйте установку именно из публичных реестров перед созданием GitHub Release. На данный момент этот документ не подтверждает наличие настроенного OIDC или новой опубликованной версии.
