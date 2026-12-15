import json,sys,subprocess,tempfile,time,uuid,pathlib
import manage as m,follow
names=['TW','A1','A2','A3','A10','Other']
source="function main(c){return c}"
script=m.render(source,names[:4])
c={'proxies':[dict(name=n,type='vless',uuid=str(uuid.uuid4()),server='127.0.0.1',port=1) for n in names],
   'proxy-groups':[dict(name='Claude',type='select',proxies=names[:4])],'rules':['MATCH,DIRECT']}
js="""const vm=require('vm'),fs=require('fs');
const [s,c]=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(vm.runInNewContext(s+';main(c)',{c})))"""
config=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps([script,c]).encode()))
import socket
with socket.socket() as sock:
    sock.bind(('127.0.0.1',0))
    config['external-controller']='127.0.0.1:'+str(sock.getsockname()[1])
config['secret']=uuid.uuid4().hex
config['profile']={'store-selected':False}
with tempfile.TemporaryDirectory(dir='.') as t:
    d=pathlib.Path(t).resolve()
    (d/'config.yaml').write_text(json.dumps(config),encoding='utf8')
    with subprocess.Popen([sys.argv[1],'-d',str(d)],creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            time.sleep(1)
            api=lambda *args: follow.request(config,*args)

            for n in ['TW','A1','Other','A2','A10','A3','TW']:
                api('AsterRoute AI',n)
                print(follow.sync(api,names[:4]))
                assert api('Aster Claude')['now']==(n if n in names[:4] else 'TW')
        finally:
            if proc.poll() is None: proc.terminate()
            proc.wait()
