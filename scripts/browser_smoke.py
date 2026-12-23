"""Exercise the actual browser UI, either through Django or the stdlib preview."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from playwright.sync_api import sync_playwright


def run(django=False,screenshots=None):
    port=8765
    with tempfile.TemporaryDirectory() as runtime:
        env={**os.environ,'CLAIMLENS_RUNTIME':runtime,'CLAIMLENS_MODE':'offline'}
        cmd=[sys.executable,'manage.py','runserver',f'127.0.0.1:{port}','--noreload'] if django else [sys.executable,'-m','scripts.preview','--port',str(port)]
        server=subprocess.Popen(cmd,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            url=f'http://127.0.0.1:{port}'
            for _ in range(60):
                try:
                    with urllib.request.urlopen(url,timeout=1): break
                except OSError: time.sleep(.25)
            else: raise RuntimeError('Local server did not start')
            with sync_playwright() as p:
                executable=os.getenv('CHROMIUM_PATH') or shutil.which('chromium')
                browser=p.chromium.launch(headless=True,**({'executable_path':executable} if executable else {}),args=['--no-sandbox'])
                page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
                errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url); page.get_by_text('Review session active').wait_for()
                page.get_by_role('button',name='Review claim',exact=True).click(); page.get_by_text('Document checklist',exact=True).wait_for()
                assert 'incident photos' in page.locator('#conversation').inner_text()
                # Capture the first findings, with actual evidence and diagnostics.
                page.locator('#conversation').evaluate('(el)=>el.scrollTop=0')
                if screenshots:
                    folder=Path(screenshots); folder.mkdir(exist_ok=True,parents=True); page.screenshot(path=str(folder/'dashboard.png'),full_page=True)
                page.locator('.cite').first.click(); assert page.locator('.source.highlight').count()==1
                page.get_by_role('button',name='Policy deductible').click(); page.get_by_text('Policy deductible',exact=True).last.wait_for()
                page.locator('#question').fill('What about that again?'); page.locator('#send').click(); page.get_by_text('What about that again?',exact=True).wait_for(); page.wait_for_function("document.querySelector('#diagnostics').innerText.includes('History used\\nYes')")
                page.locator('#search').fill('Chennai'); page.get_by_role('button',name='CLM-2026-0004',exact=False).click(); page.get_by_text('Review session active').wait_for(); page.get_by_role('button',name='Notification window').click(); page.get_by_text('Late notification requires manual review.',exact=False).wait_for()
                page.get_by_role('button',name='New review').click(); page.get_by_text('Start a review',exact=True).wait_for()
                mobile=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True); mobile.goto(url); mobile.get_by_text('Review session active').wait_for(); mobile.get_by_role('button',name='Missing documents').click(); mobile.get_by_text('Document checklist',exact=True).wait_for(); assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth')
                if screenshots: mobile.screenshot(path=str(folder/'mobile.png'),full_page=True)
                assert not errors,errors
                browser.close()
        finally:
            server.terminate(); server.wait(timeout=10)
    print('Browser smoke passed ('+('Django' if django else 'stdlib preview')+')')


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--django',action='store_true'); p.add_argument('--screenshots'); a=p.parse_args(); run(a.django,a.screenshots)
