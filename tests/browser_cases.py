"""Reusable browser checks for Academy practice pages."""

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
    page.goto(f"{base}/academy/ml-eval.ru.html")
    verify_ml_practice(page)
    page.goto(f"{base}/academy/index.ru.html")
    expect(page.locator("[data-total-count]")).to_have_text("1 / 5")
    page.goto(f"{base}/academy/web3-receipts.html")
    verify_web3_practice(page)
    page.goto(f"{base}/academy/index.html")
    expect(page.locator("[data-total-count]")).to_have_text("2 / 5")
    expect(page.locator("[data-earned=true]")).to_have_count(2)
    expect(page.locator("[data-progress-count]")).to_have_text("0 / 3")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
