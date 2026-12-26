"""Offline cross-check. Enumerate every assignment independently of the JS routing."""
from itertools import combinations, product
from pathlib import Path
from playwright.sync_api import sync_playwright

x = dict(zip("ABCDEFG", [0, 2, 4, 7, 11, 15, 18]))
west, east = [30, 15, 10, 15, 15, 10, 5], [5, 5, 10, 10, 15, 25, 30]
assert sum(west) == sum(east) == 100
cost = {}
for i, j in combinations(x, 2):
    assignments = [tuple(abs(x[t] - pos) for t, pos in zip(route, x.values()))
                   for route in product((i, j), repeat=7)]
    def least(weights):
        return min(sum(w*d for w, d in zip(weights, trips)) for trips in assignments)
    cost[i+' + '+j] = (least(west), least(east), min(map(max, assignments)))
assert cost['B + F'] == (230, 230, 5)
# Only D lies within two minutes of D. Only C/F cover the line within four.
policies = {
    'free': set(cost),
    'cover': {k for k, v in cost.items() if v[2] <= 4},
    'center': {k for k in cost if 'D' in k},
    'keep': {k for k in cost if 'A' in k or 'E' in k},
}
assert policies['cover'] == {'C + F'}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(offline=True)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto(Path(__file__).with_name('index.html').resolve().as_uri())
    assert page.locator('#best').inner_text() == 'C + F'
    assert page.locator('#cost').inner_text() == '2.40'
    for minutes in (2, 3, 4, 5):
        solutions = []
        for count in range(1, 8):
            for group in combinations(x, count):
                radius = max(min(abs(x[g]-t) for g in group) for t in x.values())
                if radius <= minutes:
                    solutions.append(''.join(group))
            if solutions:
                break
        actual = page.evaluate("m=>coverage(m).map(a=>a.map(i=>L[i]).join(''))", minutes)
        assert sorted(actual)==sorted(solutions)
        assert count == {2:5, 3:4, 4:2, 5:2}[minutes]
        if minutes == 3:
            assert 'BDEF' in solutions and 'BDF' not in solutions
        print(minutes, 'min:', count, 'carts,', len(solutions), 'layouts')
    for rule, allowed in policies.items():
        w0, e0 = [min(cost[k][i] for k in allowed) for i in (0, 1)]
        regret = {k: max(cost[k][0]-w0, cost[k][1]-e0) for k in allowed}
        safe = min(allowed, key=lambda k: (regret[k], cost[k][2], k))
        grid = page.evaluate("""r => Array.from({length:1001}, (_,n)=>{
            const {ranked,safe,penalty}=compute(r,n);
            return [ranked[0].name, ranked[0].c, safe.name, safe.reg, penalty];
        })""", rule)
        for n, record in enumerate(grid):
            means = {k: w*(1000-n)+e*n for k,(w,e,_) in cost.items()}
            best = min(allowed, key=lambda k: (means[k], cost[k][2], k))
            assert record == [best, means[best], safe, regret[safe], means[best]-min(means.values())]
        for width in (320, 390, 1280):
            page.set_viewport_size(dict(width=width, height=870))
            page.locator(f'[data-rule="{rule}"]').click()
            for v in (0, 50, 100):
                page.locator(f'[data-p="{v}"]').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.locator('#best').inner_text() == grid[v*10][0]
                assert page.locator('#robust mark').inner_text() == safe
                rows = page.locator('#rows tr').all_inner_texts()
                assert len(rows) == 21
                for row in rows:
                    name, w, e, now, worst, reg = row.split('\t')
                    a, b, delay = cost[name]
                    assert (round(float(w)*100), round(float(e)*100), int(worst)) == (a,b,delay)
                    assert abs(float(now)*100 - (a*(100-v)+b*v)/100) < 0.50001
                    assert (reg == '—' if name not in allowed else round(float(reg)*100)==regret[name])
        print(rule, len(allowed), 'feasible, robust:', safe, 'max regret:', regret[safe]/100)
    assert not errors, errors
    browser.close()
