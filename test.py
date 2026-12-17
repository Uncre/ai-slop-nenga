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
    assert page.locator('header h1').is_visible()
    for key in ['title','description','url','image','type','image:alt']:
        assert page.locator(f'meta[property="og:{key}"]').get_attribute('content')
    assert page.locator('meta[property="og:image"]').get_attribute('content')=='/og.png'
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
    # Render a landscape social card with the original, unedited example.
    page.set_viewport_size(dict(width=1200,height=630))
    page.goto(public.resolve().as_uri())
    page.evaluate("""() => {
        const card=document.querySelector('svg')
        document.body.innerHTML=`
          <style>
          body{height:100vh;background:radial-gradient(ellipse at 80% 60%,#632ec3,transparent 58%),
          linear-gradient(#ffffff0b 1px,transparent 1px),linear-gradient(90deg,#ffffff0b 1px,transparent 1px),#100d24;
          background-size:auto,48px 48px,48px 48px;overflow:hidden;padding:85px 0 0 74px}
          strong{display:block;font:bold 124px/1 Arial;letter-spacing:-7px;background:linear-gradient(110deg,#85fff0,#bba2ff,#ff97d7);width:520px;background-clip:text;color:transparent}
          h1{font-size:106px;line-height:1.3;letter-spacing:5px;margin:0 0 32px}
          small{display:block;font:bold 23px monospace;color:#8dffe8;margin-bottom:38px}
          p{font-size:29px;line-height:1.55;font-weight:bold;margin:0;color:#ded8ff}
          svg{position:absolute!important;width:365px;max-height:none!important;top:45px!important;right:106px;transform:rotate(7deg);border-radius:20px;box-shadow:0 15px 70px #030214aa}
          </style>
          <small>✦ 初夢 CLOUD™　 /　 NENGA STUDIO</small>
          <strong>AI Slop</strong><h1>年賀状</h1>
          <p>寝正月を、障害報告に。<br>お年玉を、料金改定に。</p>`
        document.body.append(card)
    }""")
    page.screenshot(path="docs/og.png")
    b.close()
    print('OK')

