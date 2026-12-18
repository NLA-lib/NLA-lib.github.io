"""Check the published implementation shell directly against a local site build."""
import argparse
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
    ('conjugate-gradient', 'ordinary', 4),
    ('lsqr', 'batched', 1),
]
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=args.chromium)
    for width, javascript in [(1280, True), (390, True), (390, False)]:
        page = browser.new_page(viewport={'width': width, 'height': 860}, java_script_enabled=javascript)
        page.route('**/*', serve)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        for algorithm, variant, count in examples:
            url = f'http://preview.test/explore/algorithms/{algorithm}/implementations/{variant}/'
            assert page.goto(url).ok
            viewer = page.locator('.theorem-viewer').first
            assert viewer.locator('section.theorem-operation-counts').count() == 1
            assert viewer.locator('section.theorem-memory').count() == 1
            assert page.get_by_role('heading', name='Algorithm', exact=True).count() == 1
            if javascript:
                page.evaluate('document.fonts.ready')
                assert viewer.locator('.katex').count() and not page.locator('.katex-error').count(), url
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), url
            if count > 1:
                inputs = viewer.locator('[data-theorem-picker] input')
                assert inputs.count() == count, url
                for choice in inputs.all():
                    key = choice.input_value()
                    if javascript:
                        choice.evaluate('input => input.click()')
                        assert choice.is_checked()
                        assert not viewer.locator(f'[data-theorem-model]:not([data-theorem-model="{key}"]):visible').count()
                    assert viewer.locator(f'[data-theorem-model="{key}"]:visible').count(), (url, key)
                if javascript:
                    page.reload()
                    assert inputs.last.is_checked()
            if variant == 'batched':
                assert 'Peak scratch entries' in viewer.locator('.theorem-memory').inner_text()
                assert 'Peak scratch entries' not in viewer.locator('.theorem-operation-counts').inner_text()
            assert not errors, errors
        print(width, javascript, 'passed')
        page.close()
    browser.close()
