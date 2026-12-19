from pathlib import Path
import argparse
from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser(description='Browser QA for a running CG pilot preview.')
parser.add_argument('--url', default='http://127.0.0.1:8081')
parser.add_argument('--chromium', required=True)
parser.add_argument('--screenshots', type=Path, default=Path('/tmp/cg-pilot-screenshots'))
args = parser.parse_args()
root = args.url.rstrip('/')
base = root + '/explore/algorithms/conjugate-gradient/'
shots = args.screenshots
shots.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.chromium, headless=True, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1300, 'height': 1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    assert page.goto(base).status == 200
    variants = page.locator('main .explorer-link-card[href*="/implementations/"]')
    assert {link.get_attribute('href').rstrip('/').split('/')[-1] for link in variants.all()} == {
        'ordinary', 'full-reorthogonalization'}
    assert variants.locator('ul, li').count() == 0
    assert page.locator('.katex-error').count() == 0
    page.screenshot(path=str(shots / 'overview.png'), full_page=True)
    analyses = page.locator('main .explorer-link-card[href*="/analyses/"]')
    assert [link.get_attribute('href').rstrip('/').split('/')[-1] for link in analyses.all()] == [
        'exact', 'perturbed', 'lanczos']
    for analysis, count in [('exact', 14), ('perturbed', 13), ('lanczos', 3)]:
        assert page.goto(base + 'analyses/' + analysis + '/').status == 200
        assert page.locator('.statement-overview').count() == count
        assert not page.locator('.katex-error').count()
        assert page.locator('main .eyebrow a').get_attribute('href') == '/explore/algorithms/conjugate-gradient/'
        if analysis == 'perturbed':
            page.locator('main a[href$="ordinary/?model=stored-scalar"]').click()
            expect(page.locator('[data-theorem-picker] input:checked').first).to_have_value('stored-scalar')
    page.goto(base)
    page.get_by_role('link', name='Ordinary CG', exact=True).click()
    page.evaluate('document.fonts.ready')
    assert page.locator('.katex').count() > 0
    viewer = page.locator('.theorem-viewer').first
    formula = viewer.locator('.math:visible').first
    assert formula.locator('math').count() == 1
    assert not formula.locator('.katex-html').count()
    picker = viewer.locator('[data-theorem-picker]')
    choices = picker.locator('input')
    assert choices.evaluate_all('(xs) => xs.map(x => x.value)') == ['exact', 'relative', 'stored-scalar']
    expect(picker.locator('input:checked')).to_have_value('exact')
    analysis_link = viewer.locator('.implementation-results a[href*="/analyses/"]:visible')
    expect(analysis_link).to_have_text('Exact CG')
    for model in ['stored-scalar', 'relative']:

        picker.locator('label').filter(has=page.locator('input[value="' + model + '"]')).click()
        expect(picker.locator('input:checked')).to_have_value(model)
        expect(analysis_link).to_have_text('Perturbed CG')
        assert viewer.locator('[data-theorem-model="' + model + '"]:visible').count() > 0
        assert viewer.locator('[data-theorem-model]:visible').evaluate_all(
            '(panels, model) => panels.every(p => p.dataset.theoremModel === model)', model)
        link = viewer.locator('.statement-permalink').get_attribute('href')
        assert link == '?model.' + viewer.get_attribute('data-result-id') + '=' + model + '#' + viewer.get_attribute('data-result-id')
        assert not page.locator('.katex-error').count()
    page.reload()
    expect(picker.locator('input:checked')).to_have_value('relative')
    page.go_back()
    expect(page).to_have_url(base)
    page.go_forward()
    expect(picker.locator('input:checked')).to_have_value('relative')
    for alias in ['standard', 'sequential', 'pairwise']:
        page.goto(base + 'implementations/ordinary/?model=' + alias)
        expect(picker.locator('input:checked')).to_have_value('relative')
    page.screenshot(path=str(shots / 'ordinary-relative.png'), full_page=True)

    for path in ['conjugate-gradient/implementations/ordinary/',
                 'preconditioned-conjugate-gradient/implementations/standard/',
                 'conjugate-gradient/implementations/full-reorthogonalization/']:
        page.goto(root + '/explore/algorithms/' + path)
        headline = page.locator('.theorem-viewer').first
        expect(headline).to_be_visible()
        expect(headline.locator('.implementation-results .theorem-accuracy')).to_be_visible()
        expect(headline.locator('.theorem-memory')).to_be_visible()
        assert headline.locator('.theorem-sources pre').count()
        assert not page.locator('.katex-error').count()
        links = page.locator('main a[href^="/explore/"]').evaluate_all(
            '(links) => [...new Set(links.map(a => a.getAttribute("href").split("#")[0]))]')
        for link in links:
            response = page.request.get(root + link)
            assert response.status == 200, (link, response.status)

    page.goto(base + 'implementations/ordinary/?model=pairwise')
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'mobile overflow'
    page.screenshot(path=str(shots / 'mobile.png'), full_page=True)
    assert not errors, errors

    static = browser.new_context(java_script_enabled=False).new_page()
    static.goto(base + 'implementations/ordinary/')
    headline = static.locator('.theorem-viewer').first
    expect(headline.locator('[data-theorem-fallback]')).to_be_visible()
    for model in ['exact', 'relative', 'stored-scalar']:
        assert headline.locator('[data-theorem-model="' + model + '"]:visible').count() > 0
    for section in ['implementations', 'variants']:
        page.goto(base + section + '/batched-fixed/')
        expect(page).to_have_url(base)
    browser.close()
print('PASS: ordinary and reorthogonalized CG, retired URLs, separate PCG, model switching, history/reload, source links, mobile, no-JS; no page errors')
