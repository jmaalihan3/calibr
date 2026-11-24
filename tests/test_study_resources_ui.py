"""
Study Resources page tests: content, links, navigation, accessibility, reflow.

Same setup as test_accessibility.py: the real frontend in headless Chromium,
every /api call answered by a fake (no database), axe-core for WCAG 2.2 AA.

Run:
    uv run --with pytest --with playwright --with axe-playwright-python pytest tests/test_study_resources_ui.py
Skipped automatically when those packages are missing.
"""

import pytest

from tests.test_accessibility import (  # noqa: F401  (browser and app are fixtures)
    app, assert_no_horizontal_scroll, axe_violations, browser, set_theme,
)

EXPECTED_LINKS = {
    "Visit Khan Academy": "https://www.khanacademy.org/math/statistics-probability",
    "View Free Textbook": "https://www.openintro.org/book/os/",
    "Explore Seeing Theory": "https://seeing-theory.brown.edu/",
}


def open_resources(page):
    page.click(".studio-study-link")
    page.wait_for_selector("#resources-section.active #resource-khan-academy")


def test_nav_opens_page_and_focuses_heading(app):
    page, _ = app
    open_resources(page)
    assert page.evaluate("document.activeElement.id") == "resources-heading"
    assert page.title().startswith("Study Resources")
    # Assessment flow is still reachable from the nav
    page.click(".studio-practice-link")
    assert page.is_visible("#home-section.active #start-btn")


def test_exactly_three_resources_primary_first(app):
    page, _ = app
    open_resources(page)
    names = page.locator("#resources-section .resource-name").all_inner_texts()
    assert names == [
        "Khan Academy — Statistics and Probability",
        "OpenIntro Statistics (4th Edition)",
        "Seeing Theory — A Visual Introduction to Probability and Statistics",
    ]
    assert page.locator("#resources-primary .resource-card--primary").count() == 1
    units = page.locator("#resource-khan-academy .resource-units li").all_inner_texts()
    assert units == ["Unit 1: Analyzing categorical data", "Unit 3: Summarizing quantitative data",
                     "Unit 6: Study design", "Unit 7: Probability"]
    assert "Optional" in page.inner_text("#resource-seeing-theory")


def test_openintro_mapping(app):
    page, _ = app
    open_resources(page)
    rows = page.locator("#resource-openintro .resource-mapping tbody tr")
    assert rows.count() == 4
    first = rows.nth(0)
    assert first.locator("th").inner_text() == "Unit 1: Analyzing categorical data"
    assert first.locator("td").nth(0).inner_text() == "Chapter 2: Summarizing data"
    study = rows.nth(2).locator(".resource-sections li").all_inner_texts()
    assert study == ["§1.2 Data basics", "§1.3 Sampling principles and strategies", "§1.4 Experiments"]
    assert "4th edition" in page.inner_text("#resource-openintro .resource-note")


def test_external_links_are_safe_and_labelled(app):
    page, _ = app
    open_resources(page)
    links = page.locator("#resources-section a.resource-link")
    assert links.count() == 3
    for i in range(3):
        link = links.nth(i)
        name = link.evaluate("a => a.textContent.replace('↗', '').trim()")
        label = name.replace(" (opens in a new tab)", "")
        assert EXPECTED_LINKS[label] == link.get_attribute("href")
        assert link.get_attribute("target") == "_blank"
        assert set(link.get_attribute("rel").split()) >= {"noopener", "noreferrer"}
        assert name.endswith("(opens in a new tab)")


def test_links_reachable_by_keyboard(app):
    page, _ = app
    open_resources(page)
    seen = []
    for _ in range(10):
        page.keyboard.press("Tab")
        text = page.evaluate("document.activeElement.textContent")
        if page.evaluate("document.activeElement.classList.contains('resource-link')"):
            seen.append(text.split("↗")[0].strip())
    assert seen == list(EXPECTED_LINKS)


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_clean(app, theme):
    page, _ = app
    set_theme(page, theme)
    open_resources(page)
    assert axe_violations(page) == []


def test_reflow_at_320px(app):
    page, _ = app
    page.set_viewport_size({"width": 320, "height": 640})
    open_resources(page)
    assert_no_horizontal_scroll(page, "study resources")
    assert axe_violations(page, context="#resources-section") == []
