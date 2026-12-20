import json, pathlib, shutil, subprocess, sys, tempfile, time
from datetime import date, timedelta
from playwright.sync_api import sync_playwright, expect

ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as td:
        dest=pathlib.Path(td)
        days=[(date(2025,1,1)+timedelta(days=i)).isoformat() for i in range(90)]
        prices=[100+i for i in range(90)]
        a=dict(date=days[-1],close=189,chg=1,chg_pct=.53,ma5=187,ma20=179,ma60=159,r5=2,r20=12,r60=45,r120=None,from_hi52=0,vol=1000,alerts=[],series=dict(d=days,c=prices,o=prices,h=prices,l=prices,v=[1000]*90,ma5=prices,ma20=prices,ma60=prices))
        x=dict(code='TEST',name='測試股票',a=a,val=dict(pe=15,pb=2,div_sum=3,div_n=1,date=days[-1]))
        data=dict(generated='2025-04-01 12:00',tw=[x],us=[],hold=None,public=True,health=[],bench={},sources=[],fx=dict(fx=30))
        tpl=(ROOT/'template.html').read_text()
        js='\n'.join((ROOT/p).read_text() for p in ['custom.js','extra.js'])
        sys.path.insert(0,str(ROOT))
        import update
        lwc=update.ensure_lwc()
        html=tpl.replace('/*__CUSTOM__*/',js).replace('/*__LWC__*/',lwc.replace('</script','<\\/script')).replace('/*__DATA__*/null',json.dumps(data,ensure_ascii=False))
        (dest/'index.html').write_text(html)
        for p in ['manifest.webmanifest','vera-icon.svg','sw.js']: shutil.copy(ROOT/p,dest/p)
        server=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','--directory',td],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            time.sleep(1)
            with sync_playwright() as p:
                browser=p.chromium.launch()
                for width,height in [(1440,900),(390,844)]:
                    page=browser.new_page(viewport=dict(width=width,height=height))
                    errors=[]
                    page.on('pageerror',lambda e: errors.append(str(e)))
                    page.route('**/*',lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1:8765/') else route.abort())
                    page.goto('http://127.0.0.1:8765/')
                    expect(page.locator('#v2home')).to_contain_text('尚未輸入持股',timeout=15000)
                    for tab,selector in [('research','#v2research'),('brief','#v2brief'),('valuation','#v2valuation'),('dividend','#v2dividend'),('backtest','#v2backtest'),('hold','#hold'),('bench','#bidx'),('health','#health')]:
                        page.locator(f'#tabs button[data-t="{tab}"]').click()
                        expect(page.locator(selector)).to_be_visible()
                    page.locator('#tabs button[data-t="valuation"]').click()
                    page.locator('#v2eps0').fill('10')
                    page.locator('#v2pe0').fill('20')
                    expect(page.locator('#v2price0')).to_have_text('200')
                    assert not errors, errors
                    page.close()
                browser.close()
        finally:
            server.terminate()
            server.wait(timeout=10)
if __name__=='__main__': main()
