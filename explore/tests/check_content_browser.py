"""Browser QA for the Markdown explorer. Requires a running preview and Playwright."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url', default='http://127.0.0.1:8081')
parser.add_argument('--chromium', required=True)
parser.add_argument('--screenshots', type=Path, default=Path('/tmp/explorer-content-screenshots'))
args = parser.parse_args()
base = args.url.rstrip('/') + '/explore/'
args.screenshots.mkdir(parents=True, exist_ok=True)

def open_details(details):
    if details.get_attribute('open') is None:
        details.locator(':scope > summary').click()


def open_task_groups(page):
    for group in page.locator('.task-group').all():
        open_details(group)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.chromium, args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1280, 'height': 1000})
    page.set_default_timeout(10000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    assert page.goto(base).status == 200
    assert page.get_by_role('navigation', name='Primary').get_by_role('link').count() == 3
    assert page.locator('main > .explorer-card').count() == 5
    page.screenshot(path=str(args.screenshots / 'home.png'), full_page=True)
    # The padding at the far edge of a navigation card follows its title link.
    card = page.locator('main .explorer-link-card').first
    bounds = card.bounding_box()
    page.mouse.click(bounds['x'] + bounds['width'] - 10, bounds['y'] + bounds['height'] - 10)
    expect(page).to_have_url(base + 'algorithms/')
    assert page.locator('main .explorer-link-card[href*="/tasks/"]').count() == 10
    assert page.locator('main .explorer-link-card[href*="/families/"]').count() == 0
    assert page.locator('main .explorer-link-card[href*="/algorithms/"]').count() == 0
    page.goto(base + 'tasks/linear-systems/')
    for group in ['galerkin', 'residual-minimization', 'direct', 'refinement', 'stationary', 'random-projections']:
        expect(page.locator('#group-' + group)).to_be_visible()
    assert page.locator('.task-group[open]').count() == 0
    open_task_groups(page)
    page.get_by_role('link', name='Galerkin methods', exact=True).click()
    assert page.locator('#section-methods .explorer-link-card').count() == 4
    assert page.get_by_role('link', name='Preconditioned CG (PCG)', exact=True).is_visible()
    assert page.get_by_role('link', name='Block CG', exact=True).is_visible()
    assert page.get_by_role('link', name='Full orthogonalization method (FOM)', exact=True).is_visible()
    page.get_by_role('link', name='Conjugate gradient (CG)', exact=True).click()
    assert page.locator('main .explorer-link-card[href*="/implementations/"]').count() == 2
    assert page.get_by_role('link', name='Standard PCG recurrence', exact=True).count() == 0
    ordinary = page.get_by_role('link', name='Ordinary CG', exact=True)
    bounds = ordinary.bounding_box()
    page.mouse.click(bounds['x'] + bounds['width'] - 10, bounds['y'] + bounds['height'] - 10)
    expect(page).to_have_url(base + 'algorithms/conjugate-gradient/implementations/ordinary/')
    expect(page.locator('.theorem-viewer').first.locator('[data-theorem-picker] input:checked')).to_have_value('exact')
    page.goto(base + 'families/residual-minimization-methods/')
    assert page.get_by_role('link', name='GMRES', exact=True).is_visible()
    assert page.get_by_role('link', name='MINRES', exact=True).is_visible()
    page.goto(base + 'tasks/matrix-factorizations/')
    open_task_groups(page)
    page.get_by_role('link', name='Matrix factorizations', exact=True).click()
    assert page.get_by_role('link', name='LU factorization', exact=True).is_visible()
    assert page.get_by_role('link', name='PLU factorization', exact=True).is_visible()
    page.goto(base + 'tasks/low-rank-approximation/')
    open_details(page.locator('#group-range-finders'))
    page.get_by_role('link', name='RSVD-type methods', exact=True).click()
    assert page.locator('#section-methods .explorer-link-card').count() == 4
    page.get_by_role('link', name='Late-truncated RSVD', exact=True).click()
    open_details(page.locator('#section-mathematical-guarantees'))
    expect(page.get_by_role('article', name='Theorem (Orthogonal error decomposition)', exact=True)).to_be_visible()
    assert page.locator('.katex-error').count() == 0
    for task in ['krylov-factorizations', 'eigenvalues', 'matrix-functions', 'quadrature', 'trace-estimation']:
        page.goto(base + 'tasks/' + task + '/')
        open_task_groups(page)
        links = page.get_by_role('link', name='Lanczos process', exact=True)
        assert links.count() == 1
        assert '/algorithms/lanczos/' in links.get_attribute('href')
    page.goto(base + 'tasks/eigenvalues/')
    open_task_groups(page)
    assert page.locator('.task-group').count() == 6
    assert page.get_by_role('heading', name='QR eigenvalue methods', exact=True).is_visible()
    eigen_description = page.locator('#group-krylov').inner_text()
    assert 'Ritz eigenvalues' in eigen_description
    rsi_eigen_url = page.get_by_role('link', name='Randomized subspace iteration (RSI)', exact=True).get_attribute('href')
    page.goto(base + 'tasks/low-rank-approximation/')
    assert page.locator('#group-filtered-ranges').is_visible()
    open_details(page.locator('#group-filtered-ranges'))
    assert page.get_by_role('link', name='Randomized subspace iteration (RSI)', exact=True).get_attribute('href') == rsi_eigen_url
    page.goto(base + 'tasks/quadrature/')
    open_task_groups(page)
    assert 'quadrature rule' in page.get_by_role('link', name='Lanczos process', exact=True).inner_text()
    page.get_by_role('link', name='Lanczos process', exact=True).click()
    assert page.url.split('?')[0] == base + 'algorithms/lanczos/'
    assert page.get_by_role('heading', name='Lanczos process', exact=True).is_visible()
    assert page.get_by_role('link', name='Lanczos matrix-function approximation', exact=True).count() == 1
    assert page.get_by_role('link', name='Stochastic Lanczos quadrature', exact=True).count() == 1
    page.get_by_role('link', name='Ordinary Lanczos', exact=True).click()
    assert page.url.split('?')[0].endswith('/algorithms/lanczos/implementations/ordinary/')
    assert page.get_by_role('heading', name='Operations and Storage').is_visible()
    assert page.get_by_role('heading', name='Accuracy', exact=True).is_visible()
    assert page.locator('#computation-model').count() == 0
    page.goto(base + 'algorithms/lsqr/')
    assert page.get_by_role('article', name='Definition (LSQR)', exact=True).is_visible()
    assert page.locator('article[aria-label^="Theorem"]').count() == 0
    for topic in ['matrix-analysis', 'polynomial-approximation']:
        page.goto(base + 'theory/' + topic + '/')
        link = page.get_by_role('link', name='Matrix polynomials and functional calculus', exact=True)
        assert link.count() == 1
        assert link.get_attribute('href') == '/explore/theory/matrix-polynomials/'
        assert page.locator('#computation-model').count() == 0
    page.screenshot(path=str(args.screenshots / 'theory.png'), full_page=True)
    page.goto(base + 'theory/chebyshev-polynomials/')
    assert page.get_by_role('link', name='Conjugate gradient (CG)', exact=True).count() <= 1
    page.goto(base + 'library/')
    declaration_count = len(page.request.get(base + 'api/v1/index.json').json()['declarations'])
    assert f'{declaration_count:,} declarations' in page.locator('main').inner_text()
    page.get_by_role('link', name='Named results', exact=True).click()
    page.locator('main .entry-list a').first.click()
    assert '/library/results/' in page.url
    versioned = page.request.get(base + 'api/v1/manifest.json').json()['snapshot']['versioned']
    if versioned:
        assert page.locator('main a[href^="https://github.com/"]').count() > 0
    else:
        assert page.locator('main a[href*="/blob/"]').count() == 0
    page.goto(base + 'algorithms/conjugate-gradient/')
    assert page.locator('#section-mathematical-cg-in-exact-arithmetic .cg-result').count() == 4
    assert page.locator('#section-further-mathematical-results .explorer-result-reference').count() > 0
    assert page.locator('.katex-error').count() == 0
    for section in ['mathematical-background', 'appears-under-these-tasks', 'family']:
        assert page.locator('#section-' + section).get_attribute('open') is None
    sections = page.locator('main > details.explorer-section')
    assert 'Implementations' in sections.first.locator('summary').first.inner_text()
    theorem = page.get_by_role('article', name='Theorem (Energy optimality)', exact=True)
    permalink = '#' + theorem.get_attribute('id')
    theorem.get_by_role('button', name='Expand statement', exact=True).click()
    expect(theorem.locator('.explorer-disclosure-body')).to_be_visible()
    statement_url = theorem.get_by_role('link', name='Energy optimality', exact=True).get_attribute('href')
    theorem.get_by_role('link', name='Energy optimality', exact=True).click()
    expect(page).to_have_url(args.url.rstrip('/') + statement_url)
    open_details(page.locator('#formalization'))
    expect(page.locator('#formalization pre')).to_be_visible()
    if versioned:
        expect(page.get_by_role('link', name='Full source on GitHub', exact=True).first).to_be_visible()
    page.goto(base + 'algorithms/conjugate-gradient/')
    guarantees = page.locator('#section-mathematical-cg-in-exact-arithmetic')
    guarantees.locator(':scope > summary').click()
    assert not theorem.is_visible()
    page.evaluate('(hash) => location.hash = hash', permalink)
    expect(theorem).to_be_visible()
    page.get_by_role('link', name='Ordinary CG', exact=True).click()
    assert page.url.split('?')[0].endswith('/implementations/ordinary/')
    viewer = page.locator('.theorem-viewer').first
    picker = viewer.locator('[data-theorem-picker]')
    picker.locator('label').filter(has=page.locator('input[value="relative"]')).click()
    assert viewer.locator('[data-theorem-model="relative"]:visible').count() > 0
    assert page.locator('.katex-error').count() == 0
    model_link = viewer.locator('.statement-permalink').get_attribute('href')
    assert model_link.endswith('=relative#' + viewer.get_attribute('data-result-id'))
    page.context.grant_permissions(['clipboard-read', 'clipboard-write'], origin=args.url)
    viewer.locator('[data-copy-link]').click()
    expect(viewer.locator('.copy-link-status')).to_have_text('Link copied')
    assert page.evaluate('navigator.clipboard.readText()').endswith(model_link)
    page.goto(base + 'algorithms/conjugate-gradient/implementations/ordinary/' + model_link)
    expect(picker.locator('input:checked')).to_have_value('relative')
    expect(viewer).to_be_visible()
    page.screenshot(path=str(args.screenshots / 'cg.png'), full_page=True)
    page.goto(base + 'search/?q=Lanczos&kind=algorithm')
    expect(page.locator('#search-results li').first).to_be_visible(timeout=20000)
    assert '/algorithms/lanczos/' in page.locator('#search-results').inner_html()
    page.goto(base)
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.goto(base + 'algorithms/conjugate-gradient/implementations/ordinary/?model=pairwise')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('.katex-error').count() == 0
    page.screenshot(path=str(args.screenshots / 'mobile.png'), full_page=True)
    static = browser.new_context(java_script_enabled=False).new_page()
    static.goto(base + 'tasks/eigenvalues/')
    open_task_groups(static)
    assert static.get_by_role('link', name='Lanczos process', exact=True).is_visible()
    assert not errors, errors
    browser.close()
print('PASS: Markdown navigation, canonical multi-task Lanczos, theory cross-listing, placeholders, Library, CG models, search, mobile, no-JS')
