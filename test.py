from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile
with sync_playwright() as p, tempfile.TemporaryDirectory() as d:
    b=p.chromium.launch(channel='chrome')
    page=b.new_page(viewport=dict(width=1200,height=960))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    public = Path('docs/index.html')
    assert public.read_text() == Path('skills/slop-nenga/assets/index.html').read_text()
    page.set_default_timeout(5000)
    page.goto(public.resolve().as_uri())
    page.locator('svg').screenshot(path='preview.png')
    def save(ext):
        with page.expect_download(timeout=6000) as event:
            page.click('#'+ext)
        path=Path(d)/('card.'+ext)
        event.value.save_as(path)
        return path
    assert save('png').read_bytes()[16:24]==bytes.fromhex('0000070800000a68')
    assert page.locator('#preset option').count() == 6
    assert page.locator('#themes button').count() == 10
    titles, motifs = set(), set()
    for i in range(6):
        page.select_option('#preset', str(i))
        titles.add(page.text_content('#title'))
        for j in range(10):
            page.locator('#themes button').nth(j).click()
            motifs.add(page.get_attribute('#grid path', 'd'))
            assert page.evaluate('''() => {
                const r=document.querySelector('#lines').getBBox()
                return r.width>0 && r.x>=30 && r.x+r.width<=570 && r.y>=463 && r.y+r.height<815
            }''')
    assert len(titles)==6 and len(motifs)==10
    page.fill('#copy','手書きの追記')
    page.once('dialog',lambda dialog: dialog.dismiss())
    page.select_option('#preset','0')
    assert page.input_value('#copy')=='手書きの追記'
    page.fill('#year','2028')
    page.fill('#sender','</script> & テスト')
    page.set_input_files('#photo','preview.png')
    page.wait_for_selector('#picture[href]')
    save('png')
    page.goto(save('html').as_uri())
    assert page.text_content('#zodiac')=='申'
    assert page.text_content('#sign')=='</script> & テスト'
    assert page.get_attribute('#picture','href').startswith('data:image/png')
    assert page.input_value('#preset')=='5'
    assert page.locator('#themes [aria-pressed=true]').get_attribute('title')=='銀河の星屑'
    assert page.text_content('#lines')=='手書きの追記'
    assert page.locator('#themes button').count()==10
    page.click('#clear')
    page.set_viewport_size(dict(width=375,height=810))
    assert page.evaluate('document.body.scrollWidth<=375')
    assert not errors,errors
    b.close()
    print('OK')

