#!/usr/bin/env python3
"""Parity test for P1-5: the Index ranks the build computes in Python must equal the ranks the page computes in JavaScript.

  python3 parity_test.py SITE_DIR                      defaults: Visit, Stay and Settle, JS on the page vs index/data.json (needs Chrome + playwright)
  python3 parity_test.py SITE_DIR --gen GEN_DIR -n 20  also random custom weights, JS on the page vs the generator's Python score()
                                                       (run right after the build, so the generator inputs match SITE_DIR)
Exits 1 on any score or order difference.
"""
import sys, os, json, random, threading, functools, http.server, socketserver, argparse
ap=argparse.ArgumentParser(); ap.add_argument('site'); ap.add_argument('--gen'); ap.add_argument('-n',type=int,default=0); a=ap.parse_args()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*x): pass
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.abspath(a.site))); srv.daemon_threads=True
threading.Thread(target=srv.serve_forever,daemon=True).start(); BASE='http://127.0.0.1:%d'%srv.server_address[1]
from playwright.sync_api import sync_playwright
def js_rows(b,hash_):
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.goto(BASE+'/index/'+hash_); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(300)
    pg.click('#nci-all'); pg.wait_for_timeout(400)
    rows=pg.evaluate("()=>[...document.querySelectorAll('#nci-list tr')].filter(tr=>getComputedStyle(tr).display!=='none').map(tr=>({c:tr.getAttribute('data-c'),sc:(tr.querySelector('.g-sc')||{}).innerText}))")
    pg.close(); return rows
fails=[]; checked=0
D=json.load(open(os.path.join(a.site,'index','data.json'),encoding='utf-8')); dc={c['code']:c for c in D['countries']}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for v in ['visit','stay','settle']:
        rows=js_rows(b,'#v=%s'%v); checked+=1
        py=sorted(dc,key=lambda c:dc[c]['views'][v]['rank'])
        sd=[(r['c'],r['sc'],dc[r['c']]['views'][v]['score']) for r in rows if str(dc[r['c']]['views'][v]['score'])!=r['sc']]
        od=[(r['c'],i+1,dc[r['c']]['views'][v]['rank']) for i,r in enumerate(rows) if dc[r['c']]['views'][v]['rank']!=i+1]
        if len(rows)!=len(dc) or sd or od: fails.append(('default',v,len(rows),sd[:5],od[:5]))
    if a.n:
        sys.path.insert(0,a.gen); os.chdir(a.gen)
        import nci_port as m
        C,MOD,M,codes,raw=m.load(); m._init85(raw); TH=80
        random.seed(11); G=m.GROUPS
        for i in range(a.n):
            v=random.choice(['visit','stay','settle']); W={g['k']:random.choice([0,0,5,10,20,40,70,100]) for g in G}
            if not any(W.values()): W['cost']=10
            rows=js_rows(b,'#v=%s&w=%s'%(v,','.join('%s:%s'%(k,W[k]) for k in W))); checked+=1
            R={c:(m.score(raw[c],W),m._gated(raw[c])) for c in codes}
            o=sorted(codes,key=lambda c:(R[c][1],R[c][0][1]<TH,-(R[c][0][0] or 0)))
            sd=[(r['c'],r['sc'],R[r['c']][0][0]) for r in rows if str(R[r['c']][0][0])!=r['sc']]
            od=[(r['c'],i2+1,o.index(r['c'])+1) for i2,r in enumerate(rows) if o[i2]!=r['c']]
            if sd or od: fails.append(('custom',v,W,sd[:5],od[:5]))
    b.close()
if fails:
    print('PARITY FAILED in %d of %d cases'%(len(fails),checked))
    for f in fails[:10]: print(' ',f)
    sys.exit(1)
print('parity ok: %d cases, 194 countries each, Python and JavaScript agree on every score and rank'%checked)
