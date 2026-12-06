#!/usr/bin/env python3
"""Check a meme page's loop, visual determinism, motion and captions."""
import argparse, hashlib, json, sys, tempfile, time, urllib.parse
from pathlib import Path
import _chrome as C

ap = argparse.ArgumentParser(); ap.add_argument('dir', nargs='?', default='.'); ap.add_argument('--page', default='index.html'); a = ap.parse_args()
root = Path(a.dir).resolve(); failures = 0

def result(name, ok, detail=''):
    global failures
    print(('PASS' if ok else 'FAIL') + ': ' + name + (': ' + str(detail) if detail else ''), flush=True)
    failures += not ok

server = chrome = cdp = None
try:
    server = C.start_server(root)
    with tempfile.TemporaryDirectory(prefix='memecheck-') as tmp:
        try:
            chrome, ws = C.launch_chrome(C.find_chrome(), tmp); cdp = C.CDP(ws)
            target = cdp.send('Target.createTarget', {'url':'about:blank'})['targetId']
            session = cdp.send('Target.attachToTarget', {'targetId':target,'flatten':True})['sessionId']
            errors = []
            cdp.on('Runtime.exceptionThrown', lambda p: errors.append(p.get('exceptionDetails', {}).get('text','exception')))
            cdp.on('Runtime.consoleAPICalled', lambda p: errors.append('console.error') if p.get('type') == 'error' else None)
            for domain in ('Page','Runtime'): cdp.send(domain+'.enable', {}, session)
            cdp.send('Emulation.setDeviceMetricsOverride', {'width':640,'height':360,'deviceScaleFactor':1,'mobile':False}, session)
            ev = lambda expression: C.evaluate(cdp, session, expression)
            base = f'http://127.0.0.1:{server.server_address[1]}/' + urllib.parse.quote(a.page)
            def load(query):
                cdp.send('Page.navigate', {'url':base+'?'+query}, session, C.NAV_TIMEOUT_MS)
                for _ in range(100):
                    time.sleep(.1)
                    try:
                        if ev('!!(window.__loop && typeof window.__loop.seek === "function")'): return True
                    except Exception: pass
                return False
            loaded = load('clean=1&top=&bottom='); result('loop exists', loaded)
            if not loaded: raise RuntimeError('loop did not appear')
            duration = ev('Number(window.__loop.duration)'); valid = isinstance(duration,(int,float)) and 0 < duration < 3600
            result('valid duration',valid,duration)
            if not valid: raise RuntimeError('invalid duration')
            info = root/'source/info.json'
            if info.exists():
                source = json.loads(info.read_text())['duration_s']; result('duration within 5%',abs(duration-source)<=source*.05,f'page {duration}s, source {source}s')
            else: print('SKIP: source/info.json absent',flush=True)
            def capture(t):
                ev(f'window.__loop.seek({t!r})'); time.sleep(.1)
                return C.screenshot(cdp, session)
            same1=capture(duration*.23); capture(duration*.67); same2=capture(duration*.23)
            result('repeated seek produces same picture',same1==same2)
            pictures={hashlib.sha256(capture(duration*i/6)).digest() for i in range(6)}
            result('at least 4 distinct pictures',len(pictures)>=4,f'{len(pictures)} of 6')
            plain=capture(duration*.23)
            if not load('clean=1&top=TEST&bottom=TEXT'): raise RuntimeError('captioned page did not load')
            captioned=capture(duration*.23); result('captions render',plain!=captioned)
            result('no console errors',not errors, '; '.join(errors))
        finally:
            if cdp: cdp.close()
            if chrome: C.kill_chrome(chrome)
except Exception as e:
    result('check completed',False,str(e))
finally:
    if server: server.shutdown(); server.server_close()
sys.exit(1 if failures else 0)
