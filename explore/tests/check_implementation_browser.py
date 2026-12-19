"""Check the published implementation shell directly against a local site build."""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--site', required=True, type=Path)
parser.add_argument('--chromium', required=True)
args = parser.parse_args()
site = args.site.resolve()


def serve(route):
    url = urlsplit(route.request.url)
    path = (site / unquote(url.path.removeprefix('/explore/'))).resolve()
    if path.is_dir():
        path = path / 'index.html'
    if url.hostname == 'preview.test' and path.is_relative_to(site) and path.is_file():
        route.fulfill(path=path)
    else:
        route.abort()


examples = [
    ('hermitian-spectral-bisection', 'shah-eigh', 2),
    ('hermitian-spectral-bisection', 'shah-eigh-automatic-scaling', 1),
    ('conjugate-gradient', 'ordinary', 3),
    ('conjugate-gradient', 'full-reorthogonalization', 1),
    ('preconditioned-conjugate-gradient', 'standard', 1),
    ('lsqr', 'batched', 1),
]
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=args.chromium)
    for width, javascript in [(1280, True), (390, True), (390, False)]:
        page = browser.new_page(viewport={'width': width, 'height': 860}, java_script_enabled=javascript)
        page.route('**/*', serve)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        reference = None
        for algorithm, variant, count in examples:
            url = f'http://preview.test/explore/algorithms/{algorithm}/implementations/{variant}/'
            assert page.goto(url).ok
            viewer = page.locator('.theorem-viewer').first
            assert viewer.locator('section.theorem-operation-counts').count() == 1
            assert viewer.locator('section.theorem-memory').count() == 1
            assert page.get_by_role('heading', name='Algorithm', exact=True).count() == 1
            assert not page.locator('main .content-placeholder').count(), url
            if algorithm.endswith('conjugate-gradient'):
                assert not page.locator('.execution-links').count(), url
                assert viewer.locator('table[aria-label="Resource bounds"]').count() == 1
                assert viewer.locator('[data-theorem-picker]').count() == int(count > 1)
            # The former Shah-only CSS used the same section tags as the old cards.
            # Compare computed styles, including the input heading's position.
            layout = viewer.evaluate('''node => {
                const css = selector => getComputedStyle(node.querySelector(selector));
                const input = node.querySelector('.theorem-input');
                const stacked = input.querySelector('h3').getBoundingClientRect().bottom <=
                                input.querySelector('.theorem-table').getBoundingClientRect().top;
                return [stacked, css('.theorem-algorithm').backgroundColor,
                        css('.theorem-algorithm').borderLeftWidth,
                        css('.theorem-operation-counts').backgroundColor,
                        css('.theorem-cost').borderTopWidth,
                        css('.theorem-algorithm > .theorem-field-body').paddingLeft];
            }''')
            if reference is None:
                reference = layout
                assert layout == [True, 'rgba(0, 0, 0, 0)', '0px', 'rgba(0, 0, 0, 0)', '1px', '0px'], layout
            assert layout == reference, (url, layout, reference)
            if javascript:
                page.evaluate('document.fonts.ready')
                assert viewer.locator('.katex').count() and not page.locator('.katex-error').count(), url
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), url
            if count > 1:
                inputs = viewer.locator('[data-theorem-picker] input')
                assert inputs.count() == count, url
                if variant == 'ordinary':
                    assert inputs.evaluate_all('xs => xs.map(x => x.value)') == ['exact', 'relative', 'stored-scalar']
                for choice in inputs.all():
                    key = choice.input_value()
                    if javascript:
                        choice.evaluate('input => input.click()')
                        assert choice.is_checked()
                        if variant == 'ordinary':
                            analysis = 'exact' if key == 'exact' else 'perturbed'
                            canonical = site / 'algorithms/conjugate-gradient/analyses' / analysis / 'index.html'
                            ids = re.findall(r'data-statement-id="([^"]+)"', canonical.read_text())
                            panel = viewer.locator('.implementation-analyses .analysis-application:visible')
                            assert panel.count() == 1
                            assert panel.get_by_text('Implementation theorem', exact=True).count() == 1
                            panel.locator('details.cg-evidence > summary').first.click()
                            cards = panel.locator('.statement-overview:visible')
                            assert ids and cards.evaluate_all('xs => xs.map(x => x.dataset.statementId)') == ids
                            assert not cards.evaluate_all('xs => xs.some(x => x.id)')
                            assert page.locator('#section-stored-scalar-error-bound').is_visible() == (key == 'stored-scalar')
                            panel.locator('details.cg-evidence > summary').first.click()
                            assert viewer.locator('.theorem-input table:visible').count() == 1
                            assert viewer.locator('.theorem-input tbody tr:visible').count() == (4 if key == 'exact' else 3)
                            assert viewer.locator('table[aria-label="Resource bounds"]:visible').count() == int(key == 'exact')
                            if key != 'stored-scalar':
                                assert viewer.locator('.theorem-op-contract > summary:visible').count() > 0
                            assert viewer.locator('.theorem-total-work:visible').count() == 1
                            assert viewer.locator('.theorem-section-breakdown:visible').count() == 2
                            assert viewer.locator('.theorem-initialization + .theorem-pseudocode').count() == 1
                        assert not viewer.locator(f'[data-theorem-model]:not([data-theorem-model="{key}"]):visible').count()
                    assert viewer.locator(f'[data-theorem-model="{key}"]:visible').count(), (url, key)
                if javascript:
                    page.reload()
                    assert inputs.last.is_checked()
                    if variant == 'ordinary':
                        for alias in ('standard', 'sequential', 'pairwise'):
                            page.goto(url + '?model=' + alias)
                            assert inputs.nth(1).is_checked()
            if variant == 'batched':
                assert 'Peak scratch entries' in viewer.locator('.theorem-memory').inner_text()
                assert 'Peak scratch entries' not in viewer.locator('.theorem-operation-counts').inner_text()
            assert not errors, errors
        print(width, javascript, 'passed')
        page.close()
    browser.close()
