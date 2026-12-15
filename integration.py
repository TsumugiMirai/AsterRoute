"""Offline smoke test with the local subscription's reviewed script and fake server."""
import json
import pathlib
import subprocess
import tempfile
import sys
import manage as m

source = m.current().read_bytes()
if source.startswith(m.MARK.encode()):
    source = m.current().with_suffix('.aster.bak').read_bytes()
pin = next(g for g in m.read_yaml(m.BASE/'clash-verge.yaml')['proxy-groups'] if g['name']=='Claude')['proxies'][0]
core = sys.argv[1]
with tempfile.TemporaryDirectory(dir='.') as t:
    d = pathlib.Path(t).resolve()
    m.BASE = d
    (d/'profiles').mkdir()
    (d/'profiles.yaml').write_text('current: x\nitems: [{uid: x, option: {script: sTest}}]')
    fixture = {'proxies':[{'name':pin,'type':'vless','server':'127.0.0.1','port':4321,
                           'uuid':'10000000-0000-4000-9000-000000000001'}],
               'rules':['MATCH,DIRECT'],'proxy-groups':[]}
    sample = dict(fixture, **{'proxy-groups':[dict(name='Claude',type='select',proxies=[pin])]})
    (d/'clash-verge.yaml').write_text(json.dumps(sample,ensure_ascii=False),encoding='utf8')
    p = m.current()
    p.write_bytes(source)
    sys.argv = ['manage.py','install','--node',pin]
    m.main()
    js = """const vm=require('vm'),fs=require('fs');
    const [source,c]=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(vm.runInNewContext(source+';main(c)',{c},{timeout:2000})))"""
    result = json.loads(subprocess.check_output(['node','-e',js],
                        input=json.dumps([p.read_text('utf8'),fixture]).encode()))
    assert result['proxy-groups'][1]['proxies']==[pin]
    assert [g['name'] for g in result['proxy-groups'] if not g.get('hidden')]==['AsterRoute AI']
    f = d/'test.yaml'
    f.write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
    subprocess.run([core,'-d',str(d),'-t','-f',str(f)],check=True)
    # Simulate choosing another node without stacking wrappers or losing the backup.
    sample['proxies'].append(dict(sample['proxies'][0], name='Second'))
    sample['proxy-groups'][0]['proxies'].append('Second')
    (d/'clash-verge.yaml').write_text(json.dumps(sample),encoding='utf8')
    sys.argv = ['manage.py','install','--pick']
    from unittest.mock import patch
    with patch('builtins.input', return_value='2'):
        m.main()
    assert p.read_text('utf8') == m.render(source.decode('utf-8-sig').replace('\r\n','\n'),'Second')
    assert p.with_suffix('.aster.bak').read_bytes()==source
    sys.argv[1]='restore'
    m.main()
    assert p.read_bytes()==source
    print('Backup and restore verified.')
