from __future__ import annotations

import functools
import json
import re
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def verify_academy_download(page, lang: str) -> None:
    with page.expect_download() as exported:
        page.locator(".ac-download").click()
    artifact = exported.value
    assert artifact.suggested_filename == "qa-checkout-01-v1.md"
    report = artifact.path().read_text(encoding="utf-8")
    assert "qa-checkout-01 v1" in report
    separator = " " if lang == "ru" else ","
    assert ("Учебная симуляция" if lang == "ru" else "Training simulation") in report
    assert f"| 2{separator}999 ₽ | 299 ₽ | 299 ₽ |" in report
    assert f"| 3{separator}000 ₽ | 0 ₽ | 299 ₽ |" in report
    assert f"| 3{separator}001 ₽ | 0 ₽ | 0 ₽ |" in report


def verify_qa_roadmap(browser, base_url: str) -> None:
    for lang, width in (("en", 1440), ("ru", 320)):
        page = browser.new_page(locale="ru-RU" if lang == "ru" else "en-US",
                                viewport={"width": width, "height": 850})
        try:
            # A stored language preference for skill lessons must not override the roadmaps.
            page.add_init_script("localStorage.setItem('skill-lang', 'en')")
            assert page.goto(f"{base_url}/roadmaps/qa.html").ok
            routes = ("qa-path", "qa-lab", "qa-capstone")
            actions = page.locator(".rm-related a[data-academy-entry]")
            opposite = "ru" if lang == "en" else "en"
            for i, expected in enumerate((lang, opposite, lang)):
                expect(page.locator("html")).to_have_attribute("lang", expected)
                expect(page.locator('.rm-timeline .journey-steps:visible')).to_have_count(10)
                expect(page.locator('.rm-timeline dt:visible').filter(
                    has_text="Как проверить результат" if expected == "ru" else "How to check"
                )).to_have_count(10)
                expect(actions).to_have_count(3)
                tail = ".ru" if expected == "ru" else ""
                for j, slug in enumerate(routes):
                    expect(actions.nth(j)).to_have_attribute("href", f"../academy/{slug}{tail}.html")
                    expect(actions.nth(j)).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if i < 2:
                    page.locator(".lang-toggle").click()
            assert page.evaluate("localStorage.getItem('skill-lang')") == "en"
            for slug in routes:
                response = page.request.get(f"{base_url}/academy/{slug}{tail}.html")
                assert response.ok and f'<html lang="{lang}"' in response.text()
            actions.first.focus()
            page.keyboard.press("Enter")
            expect(page.locator("[data-qa-path]")).to_be_visible()
        finally:
            page.close()


def verify_backend_roadmap(browser, base_url: str) -> None:
    for lang, width in (("en", 1440), ("ru", 320)):
        page = browser.new_page(locale="en-US" if lang == "en" else "ru-RU",
                                viewport={"width": width, "height": 850})
        try:
            assert page.goto(f"{base_url}/roadmaps/backend.html").ok
            for i, expected in enumerate((lang, "ru" if lang == "en" else "en", lang)):
                expect(page.locator("html")).to_have_attribute("lang", expected)
                expect(page.locator('.rm-timeline .journey-steps:visible')).to_have_count(5)
                expect(page.locator('.rm-timeline dt:visible').filter(
                    has_text="Как проверить результат" if expected == "ru" else "How to check"
                )).to_have_count(5)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if i < 2:
                    page.locator(".lang-toggle").click()
            for slug in ("fastapi", "rest-api-design"):
                href = f"../skills/{slug}.html"
                expect(page.locator(f'.rm-related a[href="{href}"]')).to_be_visible()
                assert page.request.get(f"{base_url}/skills/{slug}.html").ok
            page.locator('.rm-related a[href="../skills/fastapi.html"]').focus()
            page.keyboard.press("Enter")
            expect(page).to_have_url(f"{base_url}/skills/fastapi.html")
        finally:
            page.close()


def verify_data_roadmaps(browser, base_url: str) -> None:
    cases = (
        ("data", "19_Data_Streaming_Kafka_ClickHouse_and_Lakehouse_Map", "Контрольная выборка"),
        ("database", "10_Database_and_Stateful_Runbooks", "pg_blocking_pids"),
    )
    for slug, guide, proof in cases:
        for lang, width in (("en", 1440), ("ru", 320)):
            page = browser.new_page(locale="ru-RU" if lang == "ru" else "en-US",
                                    viewport={"width": width, "height": 850})
            try:
                assert page.goto(f"{base_url}/roadmaps/{slug}.html").ok
                for i, chosen in enumerate((lang, "en" if lang == "ru" else "ru")):
                    expect(page.locator("html")).to_have_attribute("lang", chosen)
                    expect(page.locator('.rm-timeline .journey-steps:visible')).to_have_count(5)
                    expect(page.locator('.rm-timeline dt:visible').filter(
                        has_text="Как проверить результат" if chosen == "ru" else "How to check"
                    )).to_have_count(5)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    if i == 0:
                        page.locator(".lang-toggle").click()
                link = page.locator(f'a[href="../guides/{guide}.html"]')
                expect(link).to_be_visible()
                link.click()
                expect(page).to_have_url(f"{base_url}/guides/{guide}.html")
                expect(page.get_by_role("main")).to_contain_text(proof)
            finally:
                page.close()


def verify_ai_roadmap(browser, base_url: str) -> None:
    practices = ("ml-eval", "ml-evaluation-lab", "ml-threshold-capstone")
    url = f"{base_url}/roadmaps/ai.html"
    for lang, width in (("en", 1440), ("ru", 320)):
        page = browser.new_page(locale="ru-RU" if lang == "ru" else "en-US",
                                viewport={"width": width, "height": 850})
        try:
            assert page.goto(url).ok
            for i, chosen in enumerate((lang, "en" if lang == "ru" else "ru")):
                expect(page.locator("html")).to_have_attribute("lang", chosen)
                expect(page.locator('.rm-timeline .journey-steps:visible')).to_have_count(8)
                expect(page.locator('.rm-timeline dt:visible').filter(
                    has_text="Как проверить результат" if chosen == "ru" else "How to check"
                )).to_have_count(8)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                tail = ".ru" if chosen == "ru" else ""
                for practice in practices:
                    href = f"../academy/{practice}{tail}.html"
                    page.locator(f'.rm-related a[href="{href}"]').click()
                    expect(page).to_have_url(f"{base_url}/academy/{practice}{tail}.html")
                    expect(page.locator("html")).to_have_attribute("lang", chosen)
                    assert page.go_back().ok
                if i == 0:
                    page.locator(".lang-toggle").click()
        finally:
            page.close()


def verify_guide_localization(browser, base_url: str) -> None:
    guide = "10_Database_and_Stateful_Runbooks"
    for lang, width in (("en", 1440), ("ru", 320)):
        page = browser.new_page(locale="ru-RU" if lang == "ru" else "en-US",
                                viewport={"width": width, "height": 850})
        try:
            page.add_init_script("localStorage.setItem('skill-lang', 'en')")
            assert page.goto(f"{base_url}/guides.html").ok
            expect(page.locator("html")).to_have_attribute("lang", lang)
            heading = page.locator("h1")
            expect(heading).to_have_text("Библиотека мап" if lang == "ru" else "The Maps Library", use_inner_text=True)
            link = page.locator(f'.guide-card[href="guides/{guide}.html"]')
            expect(link).to_have_attribute("hreflang", "ru")
            expect(link.locator(".guide-card-title")).to_have_attribute("lang", "ru")
            assert page.locator('.guide-card[href*="Resume_Sergey"]').count() == 0
            link.focus()
            page.keyboard.press("Enter")
            expect(page).to_have_url(f"{base_url}/guides/{guide}.html")
            for i, chosen in enumerate((lang, "en" if lang == "ru" else "ru")):
                expect(page.locator("html")).to_have_attribute("lang", chosen)
                expect(page.locator(".guide-page h1")).to_have_attribute("lang", "ru")
                expect(page.locator(".guide-body")).to_have_attribute("lang", "ru")
                expect(page.locator(".guide-page .rm-chip").filter(
                    has_text="Гайд на русском" if chosen == "ru" else "Guide in Russian"
                )).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if i == 0:
                    page.locator(".lang-toggle").click()
            assert page.evaluate("localStorage.getItem('skill-lang')") == "en"
            page.locator(".guide-page .back-link a").click()
            expect(page).to_have_url(f"{base_url}/guides.html")
        finally:
            page.close()

    fallback = browser.new_page(java_script_enabled=False)
    try:
        assert fallback.goto(f"{base_url}/guides/{guide}.html").ok
        expect(fallback.locator(".guide-body")).to_have_attribute("lang", "ru")
        expect(fallback.locator(".guide-page .back-link a")).to_be_visible()
    finally:
        fallback.close()


def verify_locale_without_storage(browser, base_url: str) -> None:
    for initial, locale in (("en", "en-US"), ("ru", "ru-RU")):
        page = browser.new_page(locale=locale, viewport={"width": 320, "height": 850})
        try:
            page.add_init_script(
                "Object.defineProperty(window,'localStorage',{get(){throw new DOMException('denied','SecurityError')}})"
            )
            assert page.goto(f"{base_url}/guides.html").ok
            for index, expected in enumerate((initial, "ru" if initial == "en" else "en", initial)):
                expect(page.locator("html")).to_have_attribute("lang", expected)
                expect(page.locator("h1")).to_have_text(
                    "Библиотека мап" if expected == "ru" else "The Maps Library", use_inner_text=True
                )
                if index < 2:
                    page.locator(".lang-toggle").click()
        finally:
            page.close()
    page = browser.new_page(locale="ru-RU")
    try:
        page.add_init_script("localStorage.setItem('lang','not-a-supported-locale')")
        assert page.goto(f"{base_url}/guides.html").ok
        expect(page.locator("html")).to_have_attribute("lang", "ru")
    finally:
        page.close()


def verify_qa_course(browser, base_url: str, lang: str) -> None:
    tail = ".ru" if lang == "ru" else ""
    context = browser.new_context(viewport={"width": 320 if lang == "ru" else 1440, "height": 900})
    route = context.new_page()
    practice = context.new_page()
    address = f"{base_url}/academy/qa-path{tail}.html"
    path = f"qa-path{tail}.html"
    try:
        assert route.goto(address).ok
        if lang == "ru":
            route.locator(".ac-theme-toggle").click()
            expect(route.locator("html")).to_have_attribute("data-site-theme", "light")
        errors = []
        for page in (route, practice):
            page.on("pageerror", lambda error: errors.append(str(error)))
        meter = route.locator("progress")
        count = route.locator("[data-qa-count]")
        cta = route.locator("[data-qa-resume]")
        expect(count).to_have_text("0 / 3")
        expect(cta).to_have_attribute("href", f"qa{tail}.html")
        assert route.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert practice.goto(address).ok
        cta_on_practice = practice.locator("[data-qa-resume]")
        cta_on_practice.focus()
        practice.keyboard.press("Enter")
        practice.locator('input[value="below"]').check()
        practice.locator("button[type=submit]").click()
        expect(practice.locator(".ac-download")).to_be_hidden()
        expect(count).to_have_text("0 / 3")
        practice.locator('input[value="boundary"]').check()
        practice.locator("button[type=submit]").click()
        verify_academy_download(practice, lang)
        # No manual reload: the original tab receives the completion.
        expect(count).to_have_text("1 / 3")
        expect(cta).to_have_attribute("href", f"qa-api{tail}.html")
        practice.locator(f'.ac-mast a[href="{path}"]').click()
        practice.locator("[data-qa-resume]").click()
        api_input = practice.locator("#api-expected")
        api_input.fill("299")
        practice.locator("button[type=submit]").click()
        expect(practice.locator("#api-results section")).to_have_count(2)
        expect(count).to_have_text("1 / 3")
        api_input.fill("0")
        practice.locator("button[type=submit]").click()
        expect(count).to_have_text("2 / 3")
        assert practice.locator('#api-results section').nth(0).locator('tr[data-passed="false"]').count() == 1
        assert practice.locator('#api-results section').nth(1).locator('tr[data-passed="false"]').count() == 0
        expect(cta).to_have_attribute("href", f"qa-design{tail}.html")
        practice.locator(f'.ac-mast a[href="{path}"]').click()
        practice.locator("[data-qa-resume]").click()
        design = {0: "rejected", 1: "regular", 4: "regular", 5: "discount", 10: "discount", 11: "rejected"}
        for quantity, outcome in design.items():
            practice.locator(f'select[data-quantity="{quantity}"]').select_option(outcome)
        practice.locator('select[data-quantity="4"]').select_option("discount")
        practice.locator("button[type=submit]").click()
        expect(practice.locator("[data-design-download]")).to_be_hidden()
        expect(count).to_have_text("2 / 3")
        practice.locator('select[data-quantity="4"]').select_option("regular")
        practice.locator("button[type=submit]").click()
        with practice.expect_download() as download:
            practice.locator("[data-design-download]").click()
        assert download.value.suggested_filename == "qa-quantity-boundaries-03-v1.md"
        text = download.value.path().read_text(encoding="utf-8")
        assert re.findall(r"(?m)^\| (\d+) \|", text) == list(map(str, design))
        assert ("Заказ отклонён" if lang == "ru" else "Rejected") in text
        expect(count).to_have_text("3 / 3")
        assert meter.evaluate("el => el.value") == 3
        expect(cta).to_have_attribute("href", f"qa-capstone{tail}.html")
        language = "en" if lang == "ru" else "ru"
        route.locator(f'a[hreflang="{language}"]').click()
        expect(count).to_have_text("3 / 3")
        assert route.locator("[data-unit-state].is-verified").count() == 3
        # Leaving or restoring the page must not make the count depend on browser history.
        practice.locator(f'.ac-mast a[href="{path}"]').click()
        practice.evaluate("localStorage.removeItem('agent-skills:academy:qa-checkout-01-v1')")
        expect(count).to_have_text("2 / 3")
        expect(cta).to_have_attribute("href", "qa.html" if lang == "ru" else "qa.ru.html")
        assert not errors, errors
    finally:
        context.close()

    for javascript in (True, False):
        limited = browser.new_page(java_script_enabled=javascript)
        try:
            if javascript:
                limited.add_init_script("Object.defineProperty(window, 'localStorage', {get() {throw new Error('denied')}})")
            assert limited.goto(address).ok
            expect(limited.locator("[data-qa-meter]")).to_be_hidden()
            expect(limited.locator("[data-qa-resume]")).to_have_attribute("href", f"qa{tail}.html")
            expect(limited.locator("[data-qa-unavailable]" if javascript else "main noscript p")).to_be_visible()
        finally:
            limited.close()


def verify_catalog_progressive_loading(browser, base_url: str) -> None:
    page = browser.new_page(locale="en-US", viewport={"width": 390, "height": 900})
    requests: list[str] = []
    page.on("request", lambda request: requests.append(request.url))
    try:
        page.goto(base_url, wait_until="load")
        cards = page.locator("#cards .card")
        scores = cards.evaluate_all("cards => cards.map(card => Number(card.dataset.score))")
        assert scores and scores == sorted(scores, reverse=True)
        assert len(scores) == 24
        total = int(page.locator("#result-count").get_attribute("data-t"))
        expect(page.locator("#result-count")).to_have_text(f"{total} matches · {total} skills")
        first_batch = set(cards.evaluate_all("cards => cards.map(c => c.dataset.name)"))
        page.locator("#catalog-next").click()
        expect(page.locator("#catalog-page")).to_contain_text("2 /")
        expect(cards).to_have_count(24)
        assert not first_batch.intersection(cards.evaluate_all("cards => cards.map(c => c.dataset.name)"))
        page.locator("#catalog-prev").click()
        expect(page.locator("#catalog-page")).to_contain_text("1 /")
        assert first_batch == set(cards.evaluate_all("cards => cards.map(c => c.dataset.name)"))
        assert not [url for url in requests if url.endswith(("/roadmaps.json", "/search-index.json"))]

        # First request fails; the static preview and normal fallback links stay usable.
        page.route("**/roadmaps.json", lambda route: route.fulfill(status=503), times=1)
        page.locator('[data-tab="roadmaps"]').click()
        track = page.locator('#roadmaps .rm-tab[data-track="devops"]')
        track.click()
        expect(page.locator("#catalog-roadmap-status")).to_contain_text("Could not load")
        expect(page.locator('#roadmaps > a[href="roadmaps.html"]')).to_be_visible()
        track.click()
        expect(page.locator('#rm-actions a[href="roadmaps/devops.html"]')).to_be_visible()
        expect(page.locator("#catalog-roadmap-status")).to_be_hidden()
        assert len([url for url in requests if url.endswith("/roadmaps.json")]) == 2

        page.locator('[data-tab="catalog"]').click()
        with page.expect_response("**/search-index.json"):
            page.locator("#search").fill("margins")
        expect(page.locator('#cards [data-name="margins"]')).to_be_visible()
        page.locator(".lang-toggle").click()
        expect(page.locator("#result-count")).to_contain_text("Найдено")
        page.goto(base_url + "roadmaps.html#devops")
        link = page.locator('.journey-card#devops')
        expect(link).to_be_visible()
        expect(link).to_have_attribute("href", base_url + "roadmaps/devops.html?lang=ru")
        link.click()
        expect(page.locator(".journey-project")).to_be_visible()
    finally:
        page.close()



def verify_portfolio(page, base_url: str, lang: str = "ru") -> None:
    tail = ".ru" if lang == "ru" else ""
    response = page.goto(f"{base_url}/academy/index{tail}.html", wait_until="load")
    assert response and response.ok
    page.locator(f'a[href="portfolio{tail}.html"]').click()
    picker = page.locator("#portfolio-files")
    expect(picker).to_be_visible()
    export = page.locator("[data-export]")
    expect(export).to_be_disabled()
    report = {
        "schema": 1, "lab": "qa-order-lifecycle", "version": 1, "fixture": "correct",
        "scope": "local_synthetic_exercise", "checks": [{"id": "<private>", "status": "pass"}],
        "passed": True,
    }
    payload = {"name": "private-report.json", "mimeType": "application/json",
               "buffer": json.dumps(report).encode()}
    invalid = {"name": "invalid.json", "mimeType": "application/json", "buffer": b"{"}
    large = {"name": "large.json", "mimeType": "application/json", "buffer": b" " * 65537}
    outgoing = []
    page.on("request", lambda request: outgoing.append(request.url))
    picker.set_input_files([payload, payload, invalid, large])
    feedback = page.locator("[data-portfolio] [role=status]")
    expect(feedback).to_have_text("Добавлено: 1. Повторных: 1. Не принято: 2." if lang == "ru" else
                                  "Added: 1. Duplicates: 1. Rejected: 2.")
    expect(page.locator("[data-portfolio] li")).to_have_count(1)
    with page.expect_download() as downloaded:
        export.click()
    artifact = downloaded.value
    assert artifact.suggested_filename == "academy-portfolio.md"
    output = artifact.path().read_text("utf-8")
    assert ("пройдено 1 из 1" if lang == "ru" else "1 of 1 passed") in output
    assert "<private>" not in output and "private-report.json" not in output
    assert all(url.startswith("blob:") for url in outgoing), outgoing
    page.locator("[data-clear]").click()
    expect(export).to_be_disabled()
    expect(page.locator("[data-portfolio] li")).to_have_count(0)



def verify_career(page, base_url: str, lang: str) -> None:
    tail = ".ru" if lang == "ru" else ""
    response = page.goto(f"{base_url}/academy/career-evidence{tail}.html", wait_until="load")
    assert response and response.ok
    form = page.locator("[data-career]")
    expect(form).to_be_visible()
    button = form.locator('button[type="submit"]')
    download = form.locator("[data-download]")
    status = form.locator("[role=status]")
    button.click()
    expect(status).to_be_empty()
    expect(download).to_be_hidden()
    for name, option in (("api", "direct"), ("production", "direct"), ("mobile", "direct"), ("sql", "gap")):
        page.locator(f"#evidence-{name}").select_option(option)
    outgoing = []
    page.on("request", lambda request: outgoing.append(request.url))
    button.click()
    expect(status).to_have_text("Верно: 3 из 4." if lang == "ru" else "Correct: 3 of 4.")
    field = page.locator("#evidence-production")
    reason = page.locator("#career-feedback-production")
    verdict = reason.locator("[data-claim-verdict]")
    expect(verdict).to_have_text("Нужно пересмотреть." if lang == "ru" else "Needs review.")
    expect(field).to_have_attribute("aria-describedby", "career-feedback-production")
    field.select_option("related")
    expect(reason).to_be_hidden()
    assert field.get_attribute("aria-describedby") is None
    expect(download).to_be_hidden()
    button.click()
    expect(status).to_have_text("Верно: 4 из 4." if lang == "ru" else "Correct: 4 of 4.")
    expect(verdict).to_have_text("Верно." if lang == "ru" else "Correct.")
    with page.expect_download() as exported:
        download.click()
    artifact = exported.value
    assert artifact.suggested_filename == "academy-career-evidence.json"
    report = json.loads(artifact.path().read_text("utf-8"))
    assert report["passed"] is True and len(report["checks"]) == 4
    assert all(url.startswith("blob:") for url in outgoing), outgoing



def verify_matrix_entry(browser, base_url: str) -> None:
    for width in (320, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        try:
            page.goto(base_url, wait_until="load")
            expect(page.locator("#matrix-console-title")).to_have_text("Skill terminal")
            preview = page.locator(".matrix-first-skill")
            expect(preview).to_have_attribute("href", "skills/pytest.html")
            if width == 320:
                summary = page.locator(".matrix-nav-menu summary")
                summary.focus()
                page.keyboard.press("Enter")
                expect(page.locator(".matrix-nav-panel a").first).to_be_visible()
                page.locator(".matrix-nav-panel a").first.focus()
                page.keyboard.press("Escape")
                expect(summary).to_be_focused()
                expect(page.locator(".matrix-nav-panel a").first).to_be_hidden()
            else:
                expect(page.locator(".matrix-nav-menu")).to_be_hidden()
            page.locator("#matrix-search").fill("pytest")
            page.locator("#matrix-search").press("Enter")
            search = page.locator("#search")
            expect(search).to_be_focused()
            expect(page.locator("#cards .card").first).to_have_attribute("data-name", "pytest")
            assert page.evaluate("""
                () => document.activeElement.getBoundingClientRect().top >=
                  document.querySelector('.nav').getBoundingClientRect().bottom
            """)
            assert page.url.endswith("?q=pytest#catalog")
            page.reload(wait_until="load")
            expect(search).to_have_value("pytest")
            page.locator(".lang-toggle").click()
            expect(page.locator("#matrix-console-title")).to_have_text("Терминал навыков")
            page.locator(".theme-toggle").click()
            expect(page.locator("body")).to_have_attribute("data-theme", "light")
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            page.locator(".matrix-first-skill").click()
            expect(page.locator("body")).to_have_attribute("data-theme", "light")
            assert page.url.endswith("/skills/pytest.html")
            expect(page.get_by_text("7 passed", exact=False).last).to_be_visible()
        finally:
            page.close()


def verify_matrix_word_search(browser, base_url: str) -> None:
    page = browser.new_page(viewport={"width": 320, "height": 900}, reduced_motion="reduce")
    try:
        page.route("**/search-index.json", lambda route: route.fulfill(status=503), times=1)
        page.goto(base_url, wait_until="load")

        def search(query: str) -> list[str]:
            entry = page.locator("#matrix-search")
            entry.fill(query)
            entry.press("Enter")
            expect(page.locator("#search")).to_have_value(query)
            expect(page.locator("#search")).to_be_focused()
            page.wait_for_function("searchRequest === null")
            return page.locator("#cards .card").evaluate_all("cards => cards.map(card => card.dataset.name)")

        offline = search("pytest fixtures")
        assert offline and offline[0] == "pytest"
        forward = search("pytest fixtures")
        reverse = search("fixtures pytest")
        assert forward == reverse and forward[0] == "pytest"
        assert len(reverse) <= 24  # Pagination still bounds the live DOM.
        assert search("pytest nonmatch_2846") == []
        expect(page.locator("#empty")).to_be_visible()
        page.locator("#search").press("Escape")
        assert page.locator("#cards .card").count() == 24
    finally:
        page.close()


def verify_portable_install_route(browser, base_url: str) -> None:
    page = browser.new_page(viewport={"width": 320, "height": 900}, reduced_motion="reduce")
    try:
        page.goto(base_url + "skills/pytest.html", wait_until="load")
        page.get_by_role("link", name="Export pytest").click()
        expect(page.locator("#install-skill")).to_have_value("pytest")
        expect(page.locator("#install-language")).to_have_value("en")
        expect(page.locator("#agent-cmd")).to_have_text(
            "agent-skills export --name pytest --target portable-pytest-en --language en"
        )
        page.locator("#install-language").select_option("ru")
        page.get_by_role("button", name="OpenCode").click()
        expect(page.locator("#install-destination")).to_have_text(".opencode/skills/pytest/")
        expect(page.locator("#agent-cmd")).to_have_text(
            "agent-skills export --name pytest --target portable-pytest-ru --language ru"
        )
        page.locator("#install-skill").select_option("jest")
        expect(page.locator("#agent-cmd")).to_contain_text("export --name jest")
        expect(page.locator("#install-destination")).to_have_text(".opencode/skills/jest/")
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    finally:
        page.close()


def verify_copy_and_skip(browser, base_url: str) -> None:
    page = browser.new_page(viewport={"width": 320, "height": 900}, reduced_motion="reduce")
    try:
        page.add_init_script("""
            window.copyAllowed = false;
            Object.defineProperty(navigator, 'clipboard', {
              value: {writeText: async (s) => {
                if (!window.copyAllowed) throw Error('Copy disabled');
                window.copiedValue = s;
              }}
            });
            document.execCommand = () => false;
        """)
        page.goto(base_url, wait_until="load")
        page.locator(".skip-link").focus()
        page.keyboard.press("Enter")
        expect(page.locator("#search")).to_be_focused()
        card = page.locator("#cards .card").first
        copy = card.locator("button.card-copy")
        assert card.locator("a button").count() == 0
        path = copy.get_attribute("data-path")
        copy.focus()
        page.keyboard.press("Enter")
        expect(page.locator('dialog.copy-manual')).to_be_visible()
        expect(page.locator('dialog.copy-manual textarea')).to_have_value(path)
        expect(copy).not_to_have_class(re.compile(r"copied"))
        expect(page.locator("#toast")).to_contain_text("Not copied")
        page.keyboard.press("Escape")
        expect(page.locator('dialog.copy-manual')).to_have_count(0)
        page.evaluate("window.copyAllowed = true")
        copy.click()
        expect(copy).to_have_class(re.compile(r"copied"))
        assert page.evaluate("window.copiedValue") == path

        page.goto(base_url + "guides.html", wait_until="load")
        skip = page.locator(".skip-link")
        expect(skip).to_have_attribute("href", "#main-content")
        skip.focus()
        page.keyboard.press("Enter")
        expect(page.locator("#main-content")).to_be_focused()

        page.goto(base_url + "skills/pytest.html", wait_until="load")
        lesson = page.locator('.skill-page-body[data-slang-body="en"]')
        expect(lesson.locator("strong", has_text="7 passed")).to_be_visible()
        expect(lesson.get_by_role("link", name="fixtures")).to_have_attribute(
            "href", "https://docs.pytest.org/en/stable/how-to/fixtures.html"
        )
        expect(lesson.locator("ol").first).to_be_visible()
    finally:
        page.close()


def verify_library_independent_evidence(browser, base_url: str) -> None:
    """An optional ledger must not block search or silently relax an explicit filter."""
    page = browser.new_page(viewport={"width": 390, "height": 900})
    page.add_init_script("""(() => {
      const fetchOriginal = window.fetch.bind(window);
      window.fetch = (input, opts) => {
        if (!String(input).endsWith('library-review.json')) return fetchOriginal(input, opts);
        return new Promise((resolve, reject) => {
          window.releaseLibraryEvidence = available => {
            if (!available) resolve(new Response('', {status: 503}));
            else fetchOriginal(input, opts).then(resolve, reject);
          };
        });
      };
    })();""")
    try:
        page.goto(base_url + "/academy/library.html", wait_until="domcontentloaded")
        expect(page.locator("#lib-controls")).to_be_visible(timeout=1000)
        expect(page.locator("#lib-list .lib-row").first).to_be_visible()
        link = page.locator("#lib-list h2 a").first
        link.focus()
        expect(link).to_be_focused()
        page.evaluate("window.releaseLibraryEvidence(true)")
        expect(page.locator("#lib-list .lib-evidence").first).to_be_visible()
        expect(link).to_be_focused()

        page.goto(base_url + "/academy/library.ru.html?review=run#lib-results", wait_until="domcontentloaded")
        expect(page.locator("#lib-controls")).to_be_visible(timeout=1000)
        expect(page.locator("#lib-list .lib-row")).to_have_count(0)
        expect(page.locator("#lib-status")).to_contain_text("Ждём журнал проверок")
        page.evaluate("window.releaseLibraryEvidence(false)")
        expect(page.locator("#lib-status")).to_contain_text("Сбросьте фильтры")
        expect(page.locator("#lib-list .lib-row")).to_have_count(0)
        assert "review=run" in page.url
        page.locator("#lib-controls button[type=reset]").click()
        expect(page.locator("#lib-list .lib-row").first).to_be_visible()
        assert "review=run" not in page.url
    finally:
        page.close()


def verify_library_language_and_roadmap_anchor(browser, base_url: str) -> None:
    page = browser.new_page(viewport={"width": 390, "height": 760}, locale="en-US", reduced_motion="reduce")
    page.add_init_script("""Object.defineProperty(window, 'localStorage', {
      get() { throw new DOMException('Storage unavailable', 'SecurityError'); }
    });""")
    try:
        page.goto(base_url + "/academy/library.ru.html?kind=roadmap&domain=backend#lib-results")
        route = page.locator("#lib-list h2 a").first
        expect(route).to_have_text("Бэкенд")
        expect(route).to_have_attribute("href", base_url + "/roadmaps/backend.html?lang=ru")
        route.click()
        expect(page.locator("html")).to_have_attribute("lang", "ru")
        expect(page.locator(".rm-learning h4").first).to_contain_text("Что сделать")
        page.locator(".lang-toggle").click()
        expect(page.locator("html")).to_have_attribute("lang", "en")
        assert "lang=en" in page.url
        page.reload()
        expect(page.locator("html")).to_have_attribute("lang", "en")
        page.goto(base_url + "/roadmaps/backend.html?lang=ru#stage-2")
        heading = page.locator("#stage-2 h3")
        expect(heading).to_be_visible()
        page.wait_for_function("""() => {
          const heading = document.querySelector('#stage-2 h3').getBoundingClientRect();
          const nav = document.querySelector('.nav');
          const sticky = getComputedStyle(nav).position === 'sticky';
          const boundary = sticky ? nav.getBoundingClientRect().bottom : 0;
          return scrollY > 0 && heading.top >= boundary && heading.bottom < innerHeight;
        }""")
        page.goto(base_url + "/academy/library.ru.html?kind=skill&q=pytest")
        skill = page.locator("#lib-list h2 a", has_text="pytest").first
        expect(skill).to_have_attribute("href", base_url + "/skills/pytest.html?lang=ru")
        skill.click()
        expect(page.locator('.skill-page-body[lang="ru"]')).to_be_visible()
        expect(page.locator('.skill-page-body[lang="en"]')).to_be_hidden()
        page.goto(base_url + "/academy/library.ru.html?kind=conveyor&q=AI+Agent")
        pipeline = page.locator("#lib-list h2 a").first
        expect(pipeline).to_have_attribute("href", base_url + "/conveyors/ai-agent-to-production.html?lang=ru")
        pipeline.click()
        expect(page.locator("html")).to_have_attribute("lang", "ru")
        expect(page.get_by_text("Локальная проверка", exact=True)).to_be_visible()
        expect(page.get_by_text("Что проверить", exact=True).first).to_be_visible()
        expect(page.get_by_text("What to check", exact=True).first).to_be_hidden()

    finally:
        page.close()


def verify_project_roadmap_flow(browser, base_url: str) -> None:
    page = browser.new_page(viewport={"width": 390, "height": 760}, locale="en-US", reduced_motion="reduce")
    try:
        page.goto(base_url + "/academy/library.ru.html")
        track = page.locator(".lib-routes a[href='../roadmaps/backend.html?lang=ru']")
        expect(track).to_be_visible()
        track.click()
        expect(page.locator("html")).to_have_attribute("lang", "ru")
        expect(page.locator(".journey-first")).to_contain_text("Первая задача")
        expect(page.locator(".journey-evidence dt").first).to_contain_text("Что сохранить")
        expect(page.locator(".journey-reading").first).not_to_have_attribute("open", "")
        page.locator(".journey-reading summary").first.click()
        expect(page.locator(".journey-reading a[hreflang]").first).to_be_visible()
        mark = page.locator('[data-journey-mark="1"]')
        expect(mark).to_have_attribute("aria-pressed", "false")
        mark.click()
        expect(mark).to_have_attribute("aria-pressed", "true")
        expect(page.locator("[data-journey-progress]")).to_contain_text("1 /")
        expect(page.locator("[data-journey-continue]")).to_have_attribute("href", "#stage-2")
        page.reload()
        expect(page.locator('[data-journey-mark="1"]')).to_have_attribute("aria-pressed", "true")
        page.locator(".lang-toggle").click()
        expect(page.locator("[data-journey-progress]")).to_contain_text("Marked by you")
        expect(page.locator("[data-journey-continue]")).to_have_attribute("href", "#stage-2")
        page.locator("[data-journey-continue]").click()
        expect(page).to_have_url(re.compile("#stage-2$"))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    finally:
        page.close()
    no_js = browser.new_page(java_script_enabled=False, viewport={"width": 320, "height": 760})
    try:
        no_js.goto(base_url + "/roadmaps.html")
        expect(no_js.locator(".journey-card")).to_have_count(20)
        no_js.locator("#backend.journey-card").click()
        expect(no_js.locator(".journey-start").first).to_be_visible()
        expect(no_js.locator("#stage-1 .journey-steps")).to_be_visible()
        expect(no_js.locator("[data-journey-mark]").first).to_be_hidden()
    finally:
        no_js.close()


def verify_roadmap_progress_tabs(browser, base_url: str) -> None:
    """Independent tabs must not overwrite previously completed steps."""
    context = browser.new_context(viewport={"width": 390, "height": 760}, reduced_motion="reduce")
    try:
        en = context.new_page()
        ru = context.new_page()
        ru.add_init_script("""window.addEventListener('storage', event => {
          if (window.holdRoadmapStorageEvent) event.stopImmediatePropagation();
        })""")
        other = context.new_page()
        en.goto(base_url + "/roadmaps/backend.html?lang=en")
        ru.goto(base_url + "/roadmaps/backend.html?lang=ru")
        other.goto(base_url + "/roadmaps/qa.html?lang=en")
        key = en.evaluate("""() => 'journey-progress:v1:' +
          document.querySelector('[data-journey-route]').dataset.journeyRoute""")
        def mark(page, step):
            return page.locator(f'[data-journey-mark="{step}"]')

        mark(other, 1).click()

        mark(en, 1).click()
        mark(ru, 2).click()
        assert sorted(ru.evaluate("key => JSON.parse(localStorage.getItem(key))", key)) == ["1", "2"]
        for page in (en, ru):
            expect(mark(page, 1)).to_have_attribute("aria-pressed", "true")
            expect(mark(page, 2)).to_have_attribute("aria-pressed", "true")
        expect(mark(other, 1)).to_have_attribute("aria-pressed", "true")
        expect(mark(other, 2)).to_have_attribute("aria-pressed", "false")

        mark(en, 1).click()
        expect(mark(ru, 1)).to_have_attribute("aria-pressed", "false")
        expect(mark(ru, 2)).to_have_attribute("aria-pressed", "true")
        ru.reload()
        expect(mark(ru, 2)).to_have_attribute("aria-pressed", "true")

        # A local quota error must preserve the unsaved mark. A succeeding
        # edit should merge it with an unrelated mark saved by the other tab.
        en.evaluate("""key => {
          const real = Storage.prototype.setItem;
          Storage.prototype.setItem = function(k, v) {
            if (k === key) throw new DOMException('Test quota', 'QuotaExceededError');
            return real.call(this, k, v);
          };
          window.restoreTestStorage = () => { Storage.prototype.setItem = real; };
        }""", key)
        mark(en, 3).click()
        expect(en.locator("[data-journey-progress]")).to_contain_text("In this tab only")
        mark(ru, 1).click()
        expect(mark(en, 1)).to_have_attribute("aria-pressed", "true")
        expect(mark(en, 3)).to_have_attribute("aria-pressed", "true")
        expect(mark(ru, 3)).to_have_attribute("aria-pressed", "false")
        en.evaluate("window.restoreTestStorage()")
        mark(en, 2).click()
        assert sorted(en.evaluate("key => JSON.parse(localStorage.getItem(key))", key)) == ["1", "3"]
        expect(en.locator("[data-journey-progress]")).not_to_contain_text("In this tab only")
        expect(mark(ru, 2)).to_have_attribute("aria-pressed", "false")
        expect(mark(ru, 3)).to_have_attribute("aria-pressed", "true")
        ru.evaluate("key => localStorage.removeItem(key)", key)
        ru.reload()
        expect(mark(en, 1)).to_have_attribute("aria-pressed", "false")
        expect(mark(ru, 3)).to_have_attribute("aria-pressed", "false")
        expect(mark(other, 1)).to_have_attribute("aria-pressed", "true")

        # Hold a storage event to simulate an inactive tab showing stale
        # unchecked state. Clicking the same step still means mark, not undo.
        expect(mark(ru, 1)).to_have_attribute("aria-pressed", "false")
        ru.evaluate("window.holdRoadmapStorageEvent = true")
        mark(en, 1).click()
        expect(mark(ru, 1)).to_have_attribute("aria-pressed", "false")
        mark(ru, 1).click()
        assert ru.evaluate("key => JSON.parse(localStorage.getItem(key))", key) == ["1"]
        expect(mark(en, 1)).to_have_attribute("aria-pressed", "true")
    finally:
        context.close()

    denied = browser.new_page(viewport={"width": 390, "height": 760})
    try:
        denied.add_init_script("""Object.defineProperty(window, 'localStorage', {
          get() { throw new DOMException('Storage denied', 'SecurityError'); }
        })""")
        denied.goto(base_url + "/roadmaps/backend.html?lang=en")
        expect(denied.locator("[data-journey-progress]")).to_contain_text("In this tab only")
        mark(denied, 1).click()
        expect(mark(denied, 1)).to_have_attribute("aria-pressed", "true")
        mark(denied, 2).click()
        expect(mark(denied, 1)).to_have_attribute("aria-pressed", "true")
        expect(mark(denied, 2)).to_have_attribute("aria-pressed", "true")
    finally:
        denied.close()

def verify_roadmap_keyboard_focus(browser, base_url: str) -> None:
    for width in (390, 1280):
        page = browser.new_page(viewport={"width": width, "height": 760}, reduced_motion="reduce")
        try:
            page.goto(base_url + "/roadmaps/backend.html")
            page.locator(".journey-reading").evaluate_all("nodes => nodes.forEach(d => { d.open = true; })")
            checked = 0
            for key in ["Tab"] * 70 + ["Shift+Tab"] * 55:
                page.keyboard.press(key)
                location = page.evaluate("""() => {
                  const active = document.activeElement;
                  if (!active.matches('.rm-learning a')) return null;
                  const visible = Array.from(active.getClientRects()).some(rect => {
                    const l = Math.max(rect.left, 0), r = Math.min(rect.right, innerWidth);
                    const t = Math.max(rect.top, 0), b = Math.min(rect.bottom, innerHeight);
                    return l < r && t < b && active.contains(document.elementFromPoint((l+r)/2, (t+b)/2));
                  });
                  return {label: active.textContent.trim(), visible};
                }""")
                if location is not None:
                    checked += 1
                    assert location["visible"], (width, key, location["label"])
            assert checked > 10, (width, checked)
        finally:
            page.close()


def verify_theme_system(browser, base_url: str) -> None:
    page = browser.new_page(viewport={"width": 390, "height": 900})
    try:
        page.goto(f"{base_url}/", wait_until="load")
        page.locator(".theme-toggle").click()
        expect(page.locator("body")).to_have_attribute("data-theme", "light")
        expect(page.locator(".nav")).to_have_css("background-color", "rgb(235, 241, 237)")
        expect(page.locator(".bg-glow")).to_be_hidden()
        expect(page.locator(".hero h1").first).to_have_css("font-family", '"Plex Terminal", ui-monospace, Consolas, monospace')
        for sample in ("Agent Skills", "Практика"):
            assert page.evaluate(
                """async sample => (await document.fonts.load('600 1em "Plex Terminal"', sample)).length === 1""",
                sample,
            ), sample
        expect(page.locator(".btn-primary").first).to_have_css("box-shadow", "none")
        assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == "light"
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        assert page.locator(".stat-num[data-count]").first.text_content() == page.locator(
            ".stat-num[data-count]").first.get_attribute("data-count")

        for route in ("academy/index.ru.html", "academy/library.ru.html", "academy/qa-design.ru.html",
                      "academy/web3-receipts.ru.html", "academy/career-evidence.ru.html",
                      "academy/portfolio.ru.html", "skills/margins.html", "roadmaps.html", "guides.html"):
            assert page.goto(f"{base_url}/{route}", wait_until="load").ok
            expect(page.locator("body")).to_have_attribute("data-theme", "light")
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), route
            assert page.evaluate(r"""() => {
              const parse = color => color.match(/\d+(?:\.\d+)?/g).slice(0,3).map(Number);
              const brightness = color => parse(color).reduce((v, c, i) => v +
                [0.2126,0.7152,0.0722][i] * (c/255 <= .04045 ? c/255/12.92 : ((c/255+.055)/1.055)**2.4), 0);
              const style = getComputedStyle(document.body);
              return (brightness(style.backgroundColor)+.05)/(brightness(style.color)+.05) >= 4.5;
            }"""), route
        page.goto(f"{base_url}/academy/library.ru.html", wait_until="load")
        expect(page.locator("#lib-controls input").first).to_have_css("background-color", "rgb(255, 255, 255)")
        page.locator(".theme-toggle").click()
        expect(page.locator("body")).to_have_attribute("data-theme", "dark")
        page.goto(f"{base_url}/", wait_until="load")
        expect(page.locator("body")).to_have_attribute("data-theme", "dark")

        # No flash on the key catalog and Academy surfaces even when shared JS is late.
        page.route("**/site.js", lambda route: route.abort())
        page.evaluate("localStorage.setItem('theme', 'light')")
        for route in ("index.html", "academy/index.ru.html"):
            assert page.goto(f"{base_url}/{route}", wait_until="load").ok
            expect(page.locator("html")).to_have_attribute("data-site-theme", "light")
            expect(page.locator("body")).to_have_css("background-color", "rgb(245, 248, 246)")
    finally:
        page.close()


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from tests.browser_cases import (
        verify_academy_milestones,
        verify_ml_practice,
        verify_practice_journey,
        verify_practice_storage_denied,
        verify_progress_backup,
        verify_qa_revision_feedback,
        verify_web3_practice,
    )

    docs = ROOT / "docs"
    pages = [str(page.relative_to(docs)).replace("\\", "/") for page in sorted(docs.rglob("*.html"))]
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(docs))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            try:
                milestone_page = browser.new_page(viewport={"width": 390, "height": 900})
                try:
                    verify_academy_milestones(milestone_page, f"http://127.0.0.1:{server.server_port}")
                    target = browser.new_page(viewport={"width": 390, "height": 900})
                    try:
                        verify_progress_backup(milestone_page, target, f"http://127.0.0.1:{server.server_port}")
                    finally:
                        target.close()
                finally:
                    milestone_page.close()
                verify_qa_roadmap(browser, f"http://127.0.0.1:{server.server_port}")
                verify_backend_roadmap(browser, f"http://127.0.0.1:{server.server_port}")
                verify_data_roadmaps(browser, f"http://127.0.0.1:{server.server_port}")
                verify_ai_roadmap(browser, f"http://127.0.0.1:{server.server_port}")
                verify_guide_localization(browser, f"http://127.0.0.1:{server.server_port}")
                verify_locale_without_storage(browser, f"http://127.0.0.1:{server.server_port}")
                verify_catalog_progressive_loading(browser, f"http://127.0.0.1:{server.server_port}/")
                verify_library_independent_evidence(browser, f"http://127.0.0.1:{server.server_port}")
                verify_library_language_and_roadmap_anchor(browser, f"http://127.0.0.1:{server.server_port}")
                verify_roadmap_keyboard_focus(browser, f"http://127.0.0.1:{server.server_port}")
                verify_project_roadmap_flow(browser, f"http://127.0.0.1:{server.server_port}")
                verify_roadmap_progress_tabs(browser, f"http://127.0.0.1:{server.server_port}")
                verify_theme_system(browser, f"http://127.0.0.1:{server.server_port}")
                verify_matrix_entry(browser, f"http://127.0.0.1:{server.server_port}/")
                verify_matrix_word_search(browser, f"http://127.0.0.1:{server.server_port}/")
                verify_portable_install_route(browser, f"http://127.0.0.1:{server.server_port}/")
                verify_copy_and_skip(browser, f"http://127.0.0.1:{server.server_port}/")
                journey = browser.new_page(viewport={"width": 360, "height": 800})
                try:
                    verify_practice_journey(journey, f"http://127.0.0.1:{server.server_port}")
                finally:
                    journey.close()
                qa_feedback = browser.new_page(viewport={"width": 360, "height": 800})
                try:
                    verify_qa_revision_feedback(qa_feedback, f"http://127.0.0.1:{server.server_port}")
                finally:
                    qa_feedback.close()
                blocked = browser.new_page(viewport={"width": 360, "height": 800})
                try:
                    verify_practice_storage_denied(blocked, f"http://127.0.0.1:{server.server_port}")
                finally:
                    blocked.close()
                for lang in ("en", "ru"):
                    verify_qa_course(browser, f"http://127.0.0.1:{server.server_port}", lang)
                    portfolio = browser.new_page(viewport={"width": 390, "height": 900})
                    try:
                        verify_portfolio(portfolio, f"http://127.0.0.1:{server.server_port}", lang)
                        verify_career(portfolio, f"http://127.0.0.1:{server.server_port}", lang)
                    finally:
                        portfolio.close()
                for enabled in (True, False):
                    reduced = browser.new_page(java_script_enabled=enabled, reduced_motion="reduce",
                                               viewport={"width": 1320, "height": 760})
                    try:
                        reduced.goto(f"http://127.0.0.1:{server.server_port}/")
                        expect(reduced.locator("#matrix-search")).to_be_visible()
                        expect(reduced.locator(".matrix-first-skill")).to_have_attribute("href", "skills/pytest.html")
                    finally:
                        reduced.close()
                for width in (360, 390, 768, 1440):
                    page = browser.new_page(viewport={"width": width, "height": 900})
                    errors: list[str] = []
                    page.on("pageerror", lambda error, _errors=errors: _errors.append(str(error)))
                    for path in pages:
                        response = page.goto(f"http://127.0.0.1:{server.server_port}/{path}", wait_until="load")
                        assert response and response.status == 200, path
                        overflow = page.evaluate("Math.max(0, document.documentElement.scrollWidth - innerWidth)")
                        assert overflow == 0, f"{path} at {width}px: horizontal overflow {overflow}px"
                        outside = page.locator("nav a, nav button").evaluate_all(
                            "els => els.filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < 0 || r.right > innerWidth + 1); }).length"
                        )
                        assert outside == 0, f"{path} at {width}px: {outside} navigation controls outside viewport"
                        if path == "skills/margins.html":
                            assert page.locator('[data-slang-body="en"]').is_visible()
                            page.locator('button[data-slang="ru"]').click()
                            assert page.get_by_text("Сбои и восстановление", exact=True).is_visible()
                            assert not page.locator('[data-slang-body="en"]').is_visible()
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path, width, "ru")
                            page.locator('button[data-slang="en"]').click()
                            assert page.locator('[data-slang-body="en"]').is_visible()
                        if path == "academy/library.ru.html":
                            expect(page.locator("#lib-list li")).to_have_count(12)
                            first_title = page.locator("#lib-list h2").first.text_content()
                            page.locator("#lib-more").click()
                            expect(page.locator("#lib-list li")).to_have_count(12)
                            expect(page.locator("#lib-page")).to_contain_text("2 /")
                            assert page.locator("#lib-list h2").first.text_content() != first_title
                            page.locator("#lib-prev").click()
                            expect(page.locator("#lib-page")).to_contain_text("1 /")
                            assert page.locator("#lib-list h2").first.text_content() == first_title
                            page.locator("#lib-kind").select_option("course")
                            page.locator("#lib-language").select_option("ru")
                            page.locator("#lib-origin").select_option("external")
                            page.locator("#lib-query").fill("Линейная регрессия")
                            expect(page.locator("#lib-list h2")).to_have_text("Линейная регрессия")
                            page.reload(wait_until="load")
                            expect(page.locator("#lib-list li")).to_have_count(1)
                            page.locator(".lib-reset").click()
                            expect(page.locator("#lib-list li")).to_have_count(12)
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                        if path == "academy/index.ru.html":
                            assert page.locator("html").get_attribute("lang") == "ru"
                            assert page.locator("[data-atlas-node]").count() == 4
                            page.locator('[data-atlas-node="ai"]').focus()
                            page.keyboard.press("Enter")
                            page.locator('[data-atlas-panel="ai"]').wait_for(state="visible")
                            page.locator('[data-atlas-panel="qa"]').wait_for(state="hidden")
                            assert page.locator('[data-atlas-panel="ai"] a').get_attribute("href") == "ml-eval.ru.html"
                            page.locator('[data-atlas-node="qa"]').click()
                            page.locator('[data-atlas-panel="qa"]').wait_for(state="visible")
                            assert page.locator('[data-atlas-panel="qa"] a').get_attribute("href") == "qa-path.ru.html"
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                        if path in ("academy/ml-eval.html", "academy/ml-eval.ru.html"):
                            verify_ml_practice(page)
                        if path in ("academy/web3-receipts.html", "academy/web3-receipts.ru.html"):
                            verify_web3_practice(page)
                        if path == "academy/qa-design.ru.html":
                            page.locator("button[type=submit]").click()
                            expect(page.locator("#design-status")).to_contain_text("ровно шесть")
                            expected = {0: "rejected", 1: "regular", 4: "regular", 5: "discount", 10: "discount", 11: "rejected"}
                            for qty, outcome in expected.items():
                                page.locator(f'select[data-quantity="{qty}"]').select_option(outcome)
                            page.locator('select[data-quantity="4"]').select_option("discount")
                            page.locator("button[type=submit]").click()
                            expect(page.locator("#design-status")).to_contain_text("исход не совпадает")
                            page.locator('select[data-quantity="4"]').select_option("regular")
                            page.locator("button[type=submit]").click()
                            expect(page.locator("#design-status")).to_contain_text("все шесть")
                            with page.expect_download() as artifact:
                                page.locator("[data-design-download]").click()
                            assert artifact.value.suggested_filename == "qa-quantity-boundaries-03-v1.md"
                            assert "| 11 | Заказ отклонён |" in artifact.value.path().read_text(encoding="utf-8")
                            page.locator('.ac-mast a[href="qa-path.ru.html"]').click()
                            expect(page.locator('[data-qa-unit="qa-quantity-boundaries-03-v1"] [data-unit-state]')).to_have_text("Проверено")
                        if path == "academy/qa.ru.html":
                            assert page.locator("html").get_attribute("lang") == "ru"
                            page.locator('input[value="below"]').check()
                            page.locator("button[type=submit]").click()
                            assert "соответствует правилу" in page.locator("#qa-feedback").inner_text()
                            assert not page.locator(".ac-download").is_visible()
                            page.locator('input[value="boundary"]').check()
                            page.locator("button[type=submit]").click()
                            assert "Подтверждено" in page.locator("#qa-feedback").inner_text()
                            verify_academy_download(page, "ru")
                            page.reload(wait_until="load")
                            assert page.locator(".ac-download").is_visible()
                            page.locator('a[hreflang="en"]').click()
                            assert page.locator("html").get_attribute("lang") == "en"
                            assert page.locator(".ac-download").is_visible()
                            verify_academy_download(page, "en")
                        archive = {
                            "academy/qa-capstone.ru.html": "qa-capstone-v1.zip",
                            "academy/ml-evaluation-lab.ru.html": "ml-evaluation-v1.zip",
                            "academy/ml-threshold-capstone.ru.html": "ml-threshold-v1.zip",
                            "academy/web3-finality-lab.ru.html": "web3-finality-v1.zip",
                            "academy/web3-reconciliation-capstone.ru.html": "web3-reconciliation-v1.zip",
                            "academy/qualix-contract-lab.ru.html": "qualix-contract-v1.zip",
                        }.get(path)
                        if archive and width == 390:
                            expect(page.locator("html")).to_have_attribute("lang", "ru")
                            with page.expect_download() as downloaded:
                                page.locator(f'a[download][href="{archive}"]').click()
                            assert downloaded.value.suggested_filename == archive
                            assert downloaded.value.path().read_bytes() == (docs / "academy" / archive).read_bytes()
                        if path == "academy/qa-lab.ru.html" and width == 390:
                            expect(page.locator("html")).to_have_attribute("lang", "ru")
                            for filename in ("delivery.py", "check_delivery.py"):
                                with page.expect_download() as downloaded:
                                    page.locator(f'a[download][href="qa-delivery-lab/{filename}"]').click()
                                assert downloaded.value.suggested_filename == filename
                                assert downloaded.value.path().read_bytes() == (docs / "academy" / "qa-delivery-lab" / filename).read_bytes()
                            expect(page.locator("main code").first).to_have_text("python check_delivery.py --report before.json")
                        if path == "academy/qa-api.ru.html":
                            page.locator("#api-expected").fill("299")
                            page.locator("button[type=submit]").click()
                            page.get_by_text("тоже не проходит", exact=False).wait_for()
                            page.locator("#api-expected").fill("0")
                            page.locator("button[type=submit]").click()
                            page.get_by_text("Подтверждено:", exact=False).wait_for()
                            sections = page.locator("#api-results section")
                            assert sections.count() == 2
                            assert sections.nth(0).locator('tr[data-passed="false"]').count() == 1
                            assert sections.nth(1).locator('tr[data-passed="false"]').count() == 0
                        assert not errors, errors
                        print(f"{path}: width={width}, overflow={overflow}, outside_controls={outside}")
                    page.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
