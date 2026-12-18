"""Check Lanczos applications, model links and legacy routes on the running Explorer."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url', default='http://127.0.0.1:8081')
parser.add_argument('--chromium', required=True)
parser.add_argument('--screenshots', type=Path, default=Path('/tmp/lanczos-screenshots'))
args = parser.parse_args()
args.screenshots.mkdir(parents=True, exist_ok=True)
base = args.url.rstrip('/') + '/explore/algorithms/'
root = base + 'lanczos/'

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=args.chromium, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1280, 'height': 960})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    for method, expected in {
        'lanczos': ['exact', 'perturbed', 'reorthogonalization', 'ritz-values'],
        'lanczos-matrix-function': ['exact', 'perturbed'],
        'lanczos-quadrature': ['exact', 'perturbed'],
        'stochastic-lanczos-quadrature': ['trace-error'],
    }.items():
        parent = base + method + '/'
        assert page.goto(parent).ok
        links = page.locator('main .explorer-link-card[href*="/analyses/"]')
        assert [link.get_attribute('href').split('/')[-2] for link in links.all()] == expected
        if method == 'lanczos':
            expect(page.get_by_role('heading', name='Planned implementations')).to_be_visible()
            page.screenshot(path=str(args.screenshots / 'overview.png'))
        for slug in expected:
            assert page.goto(parent + 'analyses/' + slug + '/').ok
            assert page.locator('main .statement-overview').count() > 0
            assert not page.locator('.katex-error').count()
            assert page.locator('main .eyebrow a').get_attribute('href') == '/explore/algorithms/' + method + '/'
            if (method, slug) == ('lanczos-matrix-function', 'perturbed'):
                page.locator('main a[href$="ordinary/?model=stored-scalar"]').click()
                expect(page.locator('[data-theorem-picker] input:checked')).to_have_value('stored-scalar')

    for method, legacy, models in [
        ('ordinary', 'batched', ['exact', 'oracle-blas', 'oracle-arithmetic', 'stored-scalar']),
        ('full-reorthogonalization', 'batched-reorthogonalization', ['exact', 'standard', 'stored-scalar']),
    ]:
        url = root + 'implementations/' + method + '/'
        for path in ('implementations', 'variants'):
            page.goto(root + path + '/' + legacy + '/')
            expect(page).to_have_url(url)
        controls = page.locator('[data-theorem-picker] input')
        assert controls.evaluate_all('(items) => items.map(i => i.value)') == models
        expect(page.locator('[data-theorem-picker] input:checked')).to_have_value('exact')
        for model in models:
            page.goto(url + '?model=' + model)
            expect(page.locator('[data-theorem-picker] input:checked')).to_have_value(model)
            results = page.locator('.implementation-results')
            target = 'exact' if model == 'exact' else 'perturbed' if method == 'ordinary' else 'reorthogonalization'
            expect(results.locator(f'a[href$="/lanczos/analyses/{target}/"]:visible')).to_have_count(1)
            assert ('Forward products' in page.locator('main').inner_text()) == (model == 'exact')
            assert not page.locator('.katex-error').count()
            page.set_viewport_size({'width': 390, 'height': 844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (method, model)
            page.set_viewport_size({'width': 1280, 'height': 960})
    assert not errors, errors
    browser.close()
print('PASS: Lanczos analysis pages, model links, query bounds, redirects and mobile widths')
