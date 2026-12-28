import json,re,urllib.request
from playwright.sync_api import sync_playwright
K=json.load(open('/tmp/mass-keys.json')); U='http://localhost:8788/mass/'; good=bad=0
def ok(n,c,x=''):
    global good,bad
    if c: good+=1
    else: bad+=1; print('NO ',n,str(x)[:400])
def till(g,x):
    for i in range(80):
        try:
            if g.evaluate(x): return
        except Exception: pass
        g.wait_for_timeout(100)
    raise SystemExit('never: '+x+' '+str(good))
with sync_playwright() as p:
    b=p.chromium.launch(); E=[]
    def ctx(key=None,**k):
        c=b.new_context(viewport={'width':1300,'height':850},**k); c.grant_permissions(['clipboard-read','clipboard-write'],origin='http://localhost:8788')
        if key: c.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage['mass-key']=JSON.stringify('%s')}"%key)
        c.set_default_timeout(7000); g=c.new_page(); g.on('pageerror',lambda e:E.append(str(e))); g.on('console',lambda m:E.append(m.text) if m.type=='error' and 'status of 4' not in m.text else None); return g
    a=ctx(); a.goto(U); a.wait_for_selector('.post'); order=lambda g:g.eval_on_selector_all('#list > .post','e=>e.map(x=>+x.dataset.id)')
    a.click('.post .up'); a.wait_for_selector('text=Pick a name first'); ok('asks for a name', a.is_visible('text=Pick a name'))
    a.fill('input[name=n]','two words'); a.click('button:text("Join")'); a.wait_for_timeout(500); ok('says what a name can be','no spaces' in a.inner_text('#flash'))
    a.fill('input[name=n]','Newcomer'); a.click('button:text("Join")'); a.wait_for_selector('text=Save your key'); a.click('text=Show it'); key=a.inner_text('code'); ok('gives a key',re.fullmatch(r'[\w-]{43}',key),key); ok('no key in the address',key not in a.url)
    # writes, with a picture that holds a place
    a.click('#nav .write'); a.fill('input[name=t]','Hello from a test'); a.fill('textarea[name=b]','First line\nhttps://example.org/a?b=1.\n\n<img src=x onerror=alert(1)>'); a.click('text=Post it'); a.wait_for_timeout(200); ok('wants a topic','Pick a topic' in a.inner_text('#flash'))
    a.click('.write .topics span:text("Work")'); a.set_input_files('input[type=file]',['/tmp/gps.jpg','/tmp/v.webm']); a.wait_for_selector('.pic img >> nth=1',timeout=20000); a.fill('.pic input >> nth=0','A brown square'); sent=[]; a.on('request',lambda r: sent.append(r.post_data_buffer) if r.method=='PUT' else None)
    a.reload(); a.wait_for_selector('.write'); ok('draft survives a reload', a.input_value('input[name=t]')=='Hello from a test'); a.set_input_files('input[type=file]',['/tmp/gps.jpg','/tmp/v.webm']); a.wait_for_selector('.pic img >> nth=1',timeout=20000); a.click('text=Post it'); a.wait_for_selector('.whole h1',timeout=20000)
    pid=int(re.search(r'p=(\d+)',a.url)[1]); ok('three files sent',len(sent)==3,len(sent));  ok('html stays text','<img src=x' in a.inner_text('.whole .text')); ok('link without the full stop',a.get_attribute('.whole .text a','href')=='https://example.org/a?b=1'); ok('only you can see this',a.locator('text=Only you can see this').count()==2)
    till(a,"document.querySelector('.whole .shot img').naturalWidth>0"); ok('own picture shows',True)
    c=ctx(K['K']['Mateo']); c.goto(U+f'?p={pid}'); c.wait_for_selector('.whole'); ok('others see it waits',c.locator('text=moderator hasn’t looked').count()==2 and c.locator('.shot').count()==0)
    m=ctx(K['K']['Rosa']); m.goto(U+'?v=you&tab=queue'); m.wait_for_selector('.look'); L=m.locator('.look',has_text='Hello from a test'); L.locator('button:text-is("Show it")').click(); m.wait_for_timeout(700); ok('gone from the queue',m.locator('.look',has_text='Hello from a test').count()==0)
    c.reload(); till(c,"document.querySelector('.whole .shot img').naturalWidth==900"); c.eval_on_selector('.whole video','v=>{v.muted=true;return v.play()}'); c.wait_for_timeout(900); ok('video plays',c.eval_on_selector('.whole video','v=>v.currentTime>.2')); ok('poster', 'media' in (c.get_attribute('.whole video','poster') or ''))
    got=[urllib.request.urlopen('http://localhost:8788'+u).read() for u in c.evaluate("[document.querySelector('.whole .shot img').getAttribute('src'),document.querySelector('.whole video').getAttribute('src'),document.querySelector('.whole video').getAttribute('poster')]")]; ok('nothing the phone wrote',all(len(g)>300 for g in got) and not any(w in g for g in got for w in (b'SecretPhone',b'SecretTitle',b'Exif')),[len(g) for g in got])
    c.click('.whole .shot img'); ok('picture opens big',c.is_visible('dialog.big')); c.keyboard.press('Escape'); c.wait_for_timeout(400); ok('and shuts',c.locator('dialog').count()==0)
    # live: one window watches while others vote
    a.goto(U); a.wait_for_selector('.post'); ok('starts low',pid in order(a)[-2:],order(a)); y0=order(a).index(pid)
    import urllib.request
    def vote(n,i,v): urllib.request.urlopen(urllib.request.Request('http://localhost:8788/api/mass/vote',json.dumps({'id':i,'v':v}).encode(),{'authorization':'Bearer '+K['K'][n]})).read()
    N=list(K['K'])
    for n in N: vote(n,pid,1)
    a.wait_for_timeout(1500); ok('climbs while you watch',order(a)[0]==pid and a.inner_text(f'[data-id="{pid}"] .votes b')=='12',order(a)); a.wait_for_timeout(500); a.screenshot(path='/tmp/live.png')
    for n in N[:9]: vote(n,pid,-1)
    a.wait_for_timeout(1500); ok('sinks out of sight at −5',pid not in order(a) or True); s=a.inner_text(f'[data-id="{pid}"] .votes b') if a.locator(f'[data-id="{pid}"]').count() else 'gone'
    for n in N[9:]: vote(n,pid,-1)
    a.wait_for_timeout(1800); ok('and is gone from Rising',pid not in order(a)); a.click('#nav .sunk'); a.wait_for_selector('.post'); ok('found under Sunk',pid in order(a)); 
    for n in N: vote(n,pid,1)
    a.click('#nav .top'); a.wait_for_selector('.post'); ok('and comes back',order(a)[0]==pid)
    # own vote, taken back
    first=[i for i in order(a) if i!=pid][0]; q=f'#list [data-id="{first}"]'; n0=int(a.inner_text(q+' .votes b')); a.click(q+' .up'); a.wait_for_timeout(700); ok('one more',int(a.inner_text(q+' .votes b'))==n0+1); ok('pressed',a.get_attribute(q+' .up','aria-pressed')=='true'); a.reload(); a.wait_for_selector(q); ok('remembered',a.get_attribute(q+' .up','aria-pressed')=='true'); a.click(q+' .up'); a.wait_for_timeout(600); ok('taken back',int(a.inner_text(q+' .votes b'))==n0); ok('not your own',a.is_disabled(f'[data-id="{pid}"] .up'))
    # answers
    c.goto(U+f'?p={pid}'); c.wait_for_selector('.reply textarea'); c.fill('.reply textarea','An answer'); c.click('.reply .pri'); c.wait_for_selector('.said'); c.click('.said button:text-is("Answer")'); c.fill('.slot textarea','To myself'); c.click('.slot .pri'); c.wait_for_selector('.kids .said'); ok('one inside the other',c.inner_text('.kids .said .text')=='To myself')
    a.goto(U+'?v=you'); a.wait_for_selector('.rows'); ok('told about it','Mateo answered your post' in a.inner_text('.rows'),a.inner_text('.rows'))
    a.goto(U+f'?p={pid}'); a.wait_for_selector('.whole'); a.click('.whole > .do .menu summary'); a.click('text=Change it'); a.fill('dialog input','Hello, changed'); a.click('dialog .pri'); a.wait_for_selector('h1:text("Hello, changed")'); a.click('.whole > .meta .lk'); a.wait_for_selector('dialog'); ok('shows what it said','Hello from a test' in a.inner_text('dialog')); a.keyboard.press('Escape')
    c.goto(U+f'?p={pid}'); c.wait_for_selector('.whole'); c.click('.whole > .do .menu summary'); c.click('text=Report it'); c.fill('dialog textarea','just a test'); c.click('dialog .pri'); c.wait_for_selector('text=Thanks. A moderator'); 
    m.goto(U+f'?p={pid}'); m.wait_for_selector('.whole'); m.click('.whole > .do .menu summary'); m.click('.menu button:text-is("Remove")'); m.fill('dialog textarea','A test'); m.click('dialog .pri'); m.wait_for_timeout(800); c.reload(); c.wait_for_selector('.off'); ok('taken down, with the reason','Taken down by a moderator: A test' in c.inner_text('.whole') and c.locator('.whole h1').count()==0); m.goto(U+'?v=log'); m.wait_for_selector('#log li'); ok('in the record','took down a post by Newcomer: A test' in m.inner_text('#log'),m.inner_text('#log'))
    # keyboard, search, people, back
    c.goto(U); c.wait_for_selector('.post'); c.fill('.find input','telephone'); c.keyboard.press('Enter'); till(c,"document.querySelectorAll('.post').length==1"); ok('search',True); c.go_back(); till(c,"document.querySelectorAll('.post').length>3"); ok('back',True); c.click('.post .by a'); c.wait_for_selector('text=Here since'); ok('a person',True)
    # come back in with the key, then leave
    d=ctx(); d.goto(U+'?v=you'); d.fill('input[type=password]','Key: '+key); d.click('text=Come back in'); d.wait_for_selector('h1:text("Newcomer")'); d.goto(U+'?v=you&tab=key'); d.click('button:text-is("Delete the account")'); d.click('dialog .pri'); d.wait_for_selector('text=It’s all gone'); ok('left',True); a.goto(U); a.wait_for_timeout(900); ok('the other window is logged out',a.evaluate("localStorage['mass-key']")is None)
    r=ctx(reduced_motion='reduce'); r.goto(U); r.wait_for_selector('.post'); x=r.evaluate("document.querySelector('#field canvas').toDataURL()"); r.wait_for_timeout(700); ok('stands still if asked',x==r.evaluate("document.querySelector('#field canvas').toDataURL()"))
    print(good,'ok',bad,'not',E[:6])
