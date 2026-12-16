from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile
with sync_playwright() as p, tempfile.TemporaryDirectory() as d:
    b=p.chromium.launch(channel='chrome')
    page=b.new_page(viewport=dict(width=1200,height=960))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto(Path('skills/slop-nenga/assets/index.html').resolve().as_uri())
    page.locator('svg').screenshot(path='preview.png')
    def save(ext):
        with page.expect_download(timeout=6000) as event:
            page.click('#'+ext)
        path=Path(d)/('card.'+ext)
        event.value.save_as(path)
        return path
    assert save('png').read_bytes()[16:24]==bytes.fromhex('0000070800000a68')
    page.fill('#year','2028')
    page.fill('#sender','</script> & テスト')
    page.set_input_files('#photo','preview.png')
    page.wait_for_selector('#picture[href]')
    save('png')
    page.goto(save('html').as_uri())
    assert page.text_content('#zodiac')=='申'
    assert page.text_content('#sign')=='</script> & テスト'
    assert page.get_attribute('#picture','href').startswith('data:image/png')
    page.click('#clear')
    page.set_viewport_size(dict(width=375,height=810))
    assert page.evaluate('document.body.scrollWidth<=375')
    assert not errors,errors
    b.close()
    print('OK')

