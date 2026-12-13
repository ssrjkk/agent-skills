"""Reusable browser checks for Academy practice pages."""

import json

from playwright.sync_api import Page, expect


def verify_ml_practice(page: Page) -> None:
    form = page.locator("[data-ml-exercise]")
    submit = form.locator('button[type="submit"]')
    status = form.locator("[data-ml-result]")
    solution = page.locator("[data-ml-solution]")
    submit.click()
    expect(status).to_have_attribute("data-state", "missing")
    form.locator('input[value="b"]').check()
    form.locator('input[name="mae-a"]').fill("1e0")
    form.locator('input[name="mae-b"]').fill("3")
    submit.click()
    expect(status).to_have_attribute("data-state", "missing")
    form.locator('input[name="mae-a"]').fill("2")
    submit.click()
    expect(status).to_have_attribute("data-state", "calculation")
    form.locator('input[name="mae-a"]').fill("1")
    submit.click()
    expect(status).to_have_attribute("data-state", "selection")
    expect(solution).to_be_hidden()
    form.locator('input[value="a"]').check()
    submit.click()
    expect(status).to_have_attribute("data-state", "correct")
    expect(solution).to_contain_text("(2 + 3 + 4) ÷ 3 = 3")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    form.locator('input[name="mae-b"]').fill("4")
    expect(status).to_be_empty()
    expect(solution).to_be_hidden()


def verify_web3_practice(page: Page) -> None:
    form = page.locator("[data-receipt-exercise]")
    submit = form.locator('button[type="submit"]')
    status = form.locator("[data-receipt-result]")
    solution = page.locator("[data-receipt-solution]")
    submit.click()
    expect(status).to_have_attribute("data-state", "missing")
    for i, value in enumerate(("failed", "unverified", "success"), 1):
        form.locator(f'select[name="record-{i:02d}"]').select_option(value)
    submit.click()
    expect(status).to_have_attribute("data-state", "wrong")
    expect(solution).to_be_hidden()
    form.locator('select[name="record-01"]').select_option("unverified")
    form.locator('select[name="record-02"]').select_option("failed")
    submit.click()
    expect(status).to_have_attribute("data-state", "correct")
    expect(solution.locator("li")).to_have_count(3)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    form.locator('select[name="record-03"]').select_option("failed")
    expect(status).to_be_empty()
    expect(solution).to_be_hidden()


def verify_academy_milestones(page: Page, base: str) -> None:
    """Exercise both newly tracked tracks in a fresh browser context."""
    page.goto(f"{base}/academy/index.ru.html")
    expect(page.locator("[data-total-count]")).to_have_text("0 / 5")
    expect(page.locator("[data-atlas-step]")).to_have_count(5)
    expect(page.locator("[data-atlas-start]")).to_have_attribute("href", f"{base}/academy/qa.ru.html")
    expect(page.locator('[aria-current="step"]')).to_have_text("QA · Правило доставки")
    page.goto(f"{base}/academy/ml-eval.ru.html")
    verify_ml_practice(page)
    page.goto(f"{base}/academy/index.ru.html")
    expect(page.locator("[data-total-count]")).to_have_text("1 / 5")
    page.goto(f"{base}/academy/web3-receipts.html")
    verify_web3_practice(page)
    page.goto(f"{base}/academy/index.html")
    expect(page.locator("[data-total-count]")).to_have_text("2 / 5")
    expect(page.locator("[data-earned=true]")).to_have_count(2)
    expect(page.locator("[data-progress-count]")).to_have_text("2 / 5")
    expect(page.locator('[data-step-state="done"]')).to_have_count(2)
    expect(page.locator("[data-atlas-start]")).to_have_attribute("href", f"{base}/academy/qa.html")

    def mark(index: int) -> None:
        page.evaluate("""index => {
          const step = document.querySelectorAll("[data-atlas-step]")[index];
          localStorage.setItem("agent-skills:academy:" + step.dataset.atlasStep, "verified");
          window.dispatchEvent(new Event("pageshow"));
        }""", index)

    # Browser state simulates existing completion records from earlier sessions;
    # out-of-order completion skips only the exact checked exercise.
    mark(1)
    expect(page.locator("[data-atlas-start]")).to_have_attribute("href", f"{base}/academy/qa.html")
    mark(0)
    expect(page.locator("[data-atlas-start]")).to_have_attribute("href", f"{base}/academy/qa-design.html")
    mark(2)
    expect(page.locator("[data-atlas-start]")).to_have_attribute("href", "portfolio.html")
    expect(page.locator('[aria-current="step"]')).to_have_count(0)

    # Leave the context in its prior state for the backup check that follows.
    page.evaluate("""() => {
      for (const step of [...document.querySelectorAll("[data-atlas-step]")].slice(0, 3)) {
        localStorage.removeItem("agent-skills:academy:" + step.dataset.atlasStep);
      }
      window.dispatchEvent(new Event("pageshow"));
    }""")
    expect(page.locator("[data-total-count]")).to_have_text("2 / 5")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def verify_progress_backup(source: Page, target: Page, base: str) -> None:
    """Download real milestones, import into another profile, reject invalid data."""
    source.evaluate("localStorage.setItem('unrelated-browser-setting', 'not-for-export')")
    source.locator("[data-progress-backup] summary").click()
    with source.expect_download() as download:
        source.locator("[data-backup-export]").click()
    assert download.value.suggested_filename == "agent-skills-progress-v1.json"
    data = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert data == {
        "format": "agent-skills-academy-progress",
        "version": 1,
        "completed": ["ml-mae-01-v1", "web3-receipts-01-v1"],
    }
    target.goto(f"{base}/academy/index.ru.html")
    expect(target.locator("[data-total-count]")).to_have_text("0 / 5")
    target.evaluate("""() => {
      localStorage.setItem('unrelated-browser-setting', 'keep');
      const existing = document.querySelector('[data-case-one]').dataset.caseOne;
      localStorage.setItem('agent-skills:academy:' + existing, 'verified');
    }""")
    target.reload()
    expect(target.locator("[data-total-count]")).to_have_text("1 / 5")
    target.locator("[data-progress-backup] summary").click()
    status = target.locator("[data-backup-status]")
    restore = target.locator("[data-backup-import]")
    restore.click()
    expect(status).to_have_attribute("data-state", "selected")

    def send(content: bytes) -> None:
        target.locator("#atlas-backup-file").set_input_files(
            {"name": "progress.json", "mimeType": "application/json", "buffer": content}
        )
        restore.click()

    for invalid in (b"{", b"x" * 8193, json.dumps({**data, "version": 2}).encode()):
        send(invalid)
        expect(status).to_have_attribute("data-state", "invalid")
        expect(target.locator("[data-total-count]")).to_have_text("1 / 5")

    send(json.dumps({**data, "completed": [*data["completed"], "archived-lesson-v1", data["completed"][0]]}).encode())
    expect(status).to_have_text("Добавлено отметок: 2. Пропущено неизвестных: 1.")
    expect(target.locator("[data-total-count]")).to_have_text("3 / 5")
    assert target.evaluate("localStorage.getItem('unrelated-browser-setting')") == "keep"
    assert target.evaluate("localStorage.getItem('agent-skills:academy:archived-lesson-v1')") is None
    target.reload()
    expect(target.locator("[data-total-count]")).to_have_text("3 / 5")


def verify_practice_journey(page: Page, base: str) -> None:
    page.goto(f"{base}/academy/index.ru.html")
    page.locator(".theme-toggle").click()
    expect(page.locator("body")).to_have_attribute("data-theme", "light")
    page.locator("[data-atlas-start]").click()
    expect(page).to_have_url(f"{base}/academy/qa.ru.html")
    route = page.locator("[data-practice-journey]")
    summary = route.locator("[data-practice-summary]")
    action = route.locator("[data-practice-action]")
    expect(route.locator('a[aria-current="step"]')).to_have_text("01", use_inner_text=True)
    expect(summary).to_have_text("Проверено: 0 / 5")
    expect(action).to_be_hidden()
    form = page.locator("[data-qa-case]")
    form.locator('input[data-fails="false"]').first.check()
    form.locator('button[type="submit"]').click()
    expect(summary).to_have_text("Проверено: 0 / 5")
    form.locator('input[data-fails="true"]').check()
    form.locator('button[type="submit"]').click()
    expect(summary).to_have_text("Проверено: 1 / 5")
    expect(route.locator('li[data-checked="true"] a')).to_have_attribute("aria-label", "01 · QA · Правило доставки · Проверено")
    action.click()
    expect(page).to_have_url(f"{base}/academy/qa-api.ru.html")
    expect(page.locator("body")).to_have_attribute("data-theme", "light")
    expect(route.locator('a[aria-current="step"]')).to_have_text("02", use_inner_text=True)
    expect(summary).to_have_text("Проверено: 1 / 5")
    api = page.locator("[data-api-practice]")
    api.locator('input[type="number"]').fill("0")
    api.locator('button[type="submit"]').click()
    expect(summary).to_have_text("Проверено: 2 / 5")
    expect(action).to_have_attribute("href", f"{base}/academy/qa-design.ru.html")
    page.reload()
    expect(summary).to_have_text("Проверено: 2 / 5")
    page.evaluate("""() => {
      for (const step of document.querySelectorAll('[data-practice-key]')) {
        localStorage.setItem('agent-skills:academy:' + step.dataset.practiceKey, 'verified');
      }
      window.dispatchEvent(new Event('pageshow'));
    }""")
    expect(action).to_have_attribute("href", "portfolio.ru.html")
    action.click()
    expect(page).to_have_url(f"{base}/academy/portfolio.ru.html")


def verify_practice_storage_denied(page: Page, base: str) -> None:
    """A correct answer remains correct even when the browser denies saving it."""
    page.add_init_script("""
      window.restoreTestStorage = (() => {
        const original = Storage.prototype.setItem;
        Storage.prototype.setItem = function () { throw new DOMException('Test storage denial', 'QuotaExceededError'); };
        return () => { Storage.prototype.setItem = original; };
      })();
    """)
    cases = (
        ("qa-api", "[data-api-practice]", "#api-status"),
        ("ml-eval", "[data-ml-exercise]", "[data-ml-result]"),
        ("web3-receipts", "[data-receipt-exercise]", "[data-receipt-result]"),
    )
    for lang in ("en", "ru"):
        tail = ".ru" if lang == "ru" else ""
        warning = "Прогресс не сохранился." if lang == "ru" else "Progress was not saved."
        for slug, form_selector, result_selector in cases:
            page.goto(f"{base}/academy/{slug}{tail}.html")
            page.evaluate("localStorage.clear(); window.dispatchEvent(new Event('pageshow'))")
            form = page.locator(form_selector)
            feedback = page.locator(result_selector)
            submit = form.locator('button[type="submit"]')
            route = page.locator("[data-practice-journey]")
            if slug == "qa-api":
                form.locator('input[type="number"]').fill("0")
            elif slug == "ml-eval":
                form.locator('input[value="a"]').check()
                form.locator('[name="mae-a"]').fill("1")
                form.locator('[name="mae-b"]').fill("3")
            else:
                for i, outcome in enumerate(("unverified", "failed", "success"), 1):
                    form.locator(f'[name="record-{i:02d}"]').select_option(outcome)
            submit.click()
            expect(feedback).to_contain_text(warning)
            expect(route.locator('li[data-checked="true"]')).to_have_count(0)
            expect(submit).to_be_enabled()
            page.evaluate("window.restoreTestStorage()")
            submit.click()
            expect(route.locator('li[data-checked="true"]')).to_have_count(1)
            expect(feedback).not_to_contain_text(warning)


def verify_qa_revision_feedback(page: Page, base: str) -> None:
    """Previously correct work must not be displayed as a check of changed input."""
    page.add_init_script("""
      const originalFetch = window.fetch.bind(window);
      let pending = 0;
      let gate;
      let release;
      window.qaDeferred = () => pending;
      window.qaHold = () => {
        pending = 0;
        gate = new Promise(resolve => { release = resolve; });
      };
      window.qaRelease = () => { gate = null; release(); };
      window.fetch = (name, options) => {
        if (gate && String(name).includes("qa-api-")) {
          pending += 1;
          const barrier = gate;
          return originalFetch(name, {...options, signal: undefined}).then(async response => {
            await barrier;
            return response;
          });
        }
        return originalFetch(name, options);
      };
    """)
    for lang in ("en", "ru"):
        tail = ".ru" if lang == "ru" else ""
        page.goto(f"{base}/academy/qa{tail}.html")
        page.evaluate("""() => {
          for (const id of ["qa-checkout-01-v1", "qa-shipping-api-02-v1", "qa-quantity-boundaries-03-v1"]) {
            localStorage.removeItem("agent-skills:academy:" + id);
          }
        }""")
        page.reload()
        case = page.locator("[data-qa-case]")
        expect(case.locator(".ac-download")).to_be_hidden()
        case.locator('input[value="boundary"]').check()
        case.locator("button[type=submit]").click()
        expect(case.locator(".ac-download")).to_be_visible()
        page.reload()
        expect(case.locator('input[value="boundary"]')).to_be_checked()
        expect(case.locator(".ac-download")).to_be_visible()
        case.locator('input[value="below"]').check()
        expect(case.locator(".ac-download")).to_be_hidden()
        case.locator("button[type=submit]").click()
        expect(case.locator(".ac-download")).to_be_hidden()

        page.goto(f"{base}/academy/qa-api{tail}.html")
        api = page.locator("[data-api-practice]")
        status = page.locator("#api-status")
        input_value = api.locator("input")
        submit = api.locator("button")
        idle = status.inner_text()
        page.evaluate("window.qaHold()")
        input_value.fill("0")
        submit.click()
        page.wait_for_function("window.qaDeferred() === 2")
        input_value.fill("299")
        expect(status).to_have_text(idle)
        expect(submit).to_be_enabled()
        page.evaluate("window.qaRelease()")
        submit.click()
        expect(page.locator("#api-results table")).to_have_count(2)
        expect(status).to_contain_text("тоже не проходит" if lang == "ru" else "also fails")
        assert page.evaluate("localStorage.getItem('agent-skills:academy:qa-shipping-api-02-v1')") is None
        input_value.fill("0")
        expect(page.locator("#api-results table")).to_have_count(0)
        expect(status).to_have_text(idle)
        submit.click()
        expect(status).to_contain_text("Подтверждено:" if lang == "ru" else "Verified:")
        expect(page.locator("#api-results section").first.locator("[data-passed=false]")).to_have_count(1)
        expect(page.locator("#api-results section").last.locator("[data-passed=true]")).to_have_count(3)
        page.evaluate("localStorage.removeItem('agent-skills:academy:qa-shipping-api-02-v1')")

        page.goto(f"{base}/academy/qa-design{tail}.html")
        design = page.locator("[data-qa-design]")
        button = design.locator("button[type=submit]")
        button.click()
        expect(page.locator("#design-status")).to_contain_text("ровно шесть" if lang == "ru" else "exactly six")
        for quantity, outcome in {0: "rejected", 1: "regular", 4: "regular", 5: "discount", 10: "discount", 11: "rejected"}.items():
            design.locator(f'select[data-quantity="{quantity}"]').select_option(outcome)
        design.locator('select[data-quantity="4"]').select_option("discount")
        button.click()
        expect(design.locator("[data-design-download]")).to_be_hidden()
        design.locator('select[data-quantity="4"]').select_option("regular")
        button.click()
        with page.expect_download() as artifact:
            design.locator("[data-design-download]").click()
        assert artifact.value.suggested_filename == "qa-quantity-boundaries-03-v1.md"
        matrix = artifact.value.path().read_text(encoding="utf-8")
        assert sum(line.startswith("| ") for line in matrix.splitlines()) == 8
        assert "| 11 | " in matrix
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
