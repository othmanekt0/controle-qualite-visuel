import os, sys, csv, json, secrets, subprocess, tempfile, time, socket
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from io import BytesIO
from types import SimpleNamespace
from threading import Barrier
import requests
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
out = Path.cwd()
files = [next((root/'data/sample').rglob('*'+n+'.jpeg')) for n in ('1450','238')]
ctrl, read = secrets.token_hex(20), secrets.token_hex(20)
tmp = tempfile.TemporaryDirectory()
bad = Path(tmp.name)/'illisible.jpeg'
bad.write_bytes(b'Pas une image')
photos = [('photos',(f.name,f.read_bytes(),'image/jpeg')) for f in files+[bad]]
env = dict(os.environ,CQ_CLE_CONTROLEUR=ctrl,CQ_CLE_LECTEUR=read,
           CQ_BASE_LOTS=str(Path(tmp.name)/'test.sqlite3'),CQ_OLLAMA_MODELE='')

trace = {}
def save(k,x):
    trace[k]=x
    (out/'barra-traces.json').write_text(json.dumps(trace,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(k,flush=True)

def start():
    global base
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}'
    global proc
    proc=subprocess.Popen([sys.executable,'-c','from controle_qualite_visuel.cli import main; main()','api','--port',str(port)],env=env)
    for _ in range(180):
        if proc.poll() is not None: raise RuntimeError('API')
        with socket.socket() as s:
            if not s.connect_ex(('127.0.0.1',port)): return
        time.sleep(1)
    raise TimeoutError()

def call(method,path='',key=ctrl,**kwargs):
    r=requests.request(method,base+'/v1/lots'+path,headers={'X-API-Key':key} if key else {},timeout=90,**kwargs)
    return [r.status_code,r.json()]

def lot(p,key=ctrl):
    return call('POST',files=p,key=key)

try:
    start()
    for n,p in [('01',photos[:1]),('02',photos[1:2]),('03',photos[:2])]:
        save(n,lot(p))
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe'))
        page=b.new_page(viewport={'width':1450,'height':1200})
        page.goto(base+'/web/')
        page.fill('#key',ctrl)
        page.locator('#photos').set_input_files([str(f) for f in files+[bad]])
        page.get_by_text('Analyser le lot').click()
        page.locator('#result').wait_for(timeout=60000)
        path='/'+page.input_value('#lot-id')
        draft=call('GET',path)[1]
        save('04-13',draft)
        page.locator('#result').screenshot(path='barra-brouillon.png')
        save('14',call('GET',path,read))
        confirm=path+'/confirmation'
        def post(payload,key=ctrl): return call('POST',confirm,key,json=payload)
        save('15',[post(x) for x in [{},{'confirmer':False},{'confirmer':'true'}]]+[call('GET',path)[1]['etat']])
        yes={'confirmer':True}
        save('16',post(yes,read))
        page.click('#confirm')
        page.locator('#confirm').wait_for(state='hidden')
        final=call('GET',path)[1]
        save('17',final)
        page.locator('#result').screenshot(path='barra-confirme.png')
        with page.expect_download() as dl: page.click('#export')
        dl.value.save_as('barra-export.csv')
        b.close()
    with open('barra-export.csv',encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f,delimiter=';'))
    assert len(rows)==3 and draft['resume']==final['resume'] and draft['photos']==final['photos']
    for row,line in zip(rows,final['photos']):
        assert row['lot']==final['id'] and all(row[k]==str(final[k]) for k in ['etat','confirme_le','version','seuil'])
        assert all(row[k]==str(line.get(k,'')) for k in ['numero','nom','score_defaut','verdict','erreur'])
    gate=Barrier(4)
    def repeat(i):
        gate.wait()
        code,data=post(yes)
        return [code,data['id'],data['confirme_le'],data==final]
    with ThreadPoolExecutor(4) as pool: save('18',list(pool.map(repeat,range(4))))
    save('05',lot([photos[2],('photos',('autre.jpeg',b'abc','image/jpeg'))]))
    save('06',lot([]))
    save('07',lot(photos[:1]*21))
    large=('photos',('grand.jpeg',bytes(8*1024**2+1),'image/jpeg'))
    save('08',lot([large]*5))
    save('09',lot(photos[:1]*2))
    save('10',lot([photos[0],('photos',('invalide.txt',b'abc','text/plain'))]))
    save('12',[lot(photos[:1],key) for key in [read,None]])
    proc.terminate()
    proc.wait()
    start()
    save('19',call('GET',path,read))
    save('20',call('GET','/inconnu'))
finally:
    if 'proc' in globals() and proc.poll() is None:
        proc.terminate()
        proc.wait()
    tmp.cleanup()

from controle_qualite_visuel.api import main
from controle_qualite_visuel.src import agent_lots
state=SimpleNamespace(seuil=0.5,modele=None,version='candidat-v2')
req=SimpleNamespace(app=SimpleNamespace(state=state))
photo=SimpleNamespace(content_type='image/jpeg',file=BytesIO(files[0].read_bytes()))
with patch.object(main,'scores',return_value=[0.5]):
    save('11',main.classer_photo(req,photo).model_dump())
def valid(req,timeout):
    choices=json.loads(req.data)['format']['properties']
    text={k:v['enum'][1] for k,v in choices.items()}
    return BytesIO(json.dumps({'message':{'content':json.dumps(text)}}).encode())
for k,response in [('21',valid),('22a',OSError()),('22b',lambda *a,**kw: BytesIO(b'{"message":{"content":"{}"}}'))]:
    with patch.object(agent_lots,'urlopen',side_effect=response):
        save(k,agent_lots.rediger(final['compteurs'],'simulation',11434))

for count,size in [(21,1),(5,8388609)]:
    with patch.object(main,'classer_photo') as classify:
        try:
            main.analyser_lot(None,[SimpleNamespace(size=size)]*count)
        except main.HTTPException as e:
            assert e.status_code==413 and classify.call_count==0
            print(count,size,e.status_code,classify.call_count)
        else:
            raise AssertionError
