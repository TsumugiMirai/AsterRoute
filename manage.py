"""Local installer for Clash Verge Rev on Windows."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

import yaml

ROOT = Path(__file__).resolve().parent
BASE = Path(os.environ['APPDATA']) / 'io.github.clash-verge-rev.clash-verge-rev'
MARK = '// AsterRoute v1\n'


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding='utf-8-sig'))


def current():
    profiles = read_yaml(BASE / 'profiles.yaml')
    item = next(i for i in profiles['items'] if i['uid'] == profiles['current'])
    uid = item['option']['script']
    if not re.fullmatch(r's[a-zA-Z0-9]+', uid):
        sys.exit('Expected a subscription-specific script.')
    return BASE / 'profiles' / (uid + '.js')


def render(source, pin):
    if not re.search(r'function\s+main\s*\(', source):
        sys.exit('Unsupported subscription script.')
    # Keep the previous main isolated from the new functions.
    route = (ROOT / 'route.js').read_text(encoding='utf8')
    route = route[route.index('function asterRoute('):]
    if isinstance(pin, list):
        route = ((ROOT / 'follow.js').read_text(encoding='utf8') + '\n'
                 + route.replace('function asterRoute(', 'function fixedRoute(', 1))
    return (MARK + 'function main(config, name) {\n'
            '  const prior = (function() {\n' + source + '\nreturn main;\n})();\n'
            '  return asterRoute(prior(config, name), ' + json.dumps(pin) + ');\n}\n'
            + route)


def replace(path, data):
    tmp = path.with_name(uuid.uuid4().hex + '.tmp')
    with tmp.open('xb') as out:
        out.write(data)
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['check', 'install', 'restore', 'status'])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--node')
    choice.add_argument('--pick', action='store_true')
    choice.add_argument('--follow', action='store_true')
    args = parser.parse_args()
    path = current()
    backup = path.with_suffix('.aster.bak')
    raw = path.read_bytes()
    source = raw.decode('utf-8-sig').replace('\r\n', '\n')
    installed = source.startswith(MARK)
    if args.action == 'restore':
        if not installed or not backup.exists():
            sys.exit('No active installation with backup.')
        if path.read_bytes() != raw:
            sys.exit('Script changed. Retry.')
        replace(path, backup.read_bytes())
        print('Restored. Reload subscription in Verge.')
        return
    config = read_yaml(BASE / 'clash-verge.yaml')
    groups = {g['name']: g for g in config['proxy-groups']}
    if args.action == 'status':
        print('Installed:', installed, 'mode:', config.get('mode'), 'port:', config.get('mixed-port'))
        for key in ['Aster Claude', 'AsterRoute AI']:
            print(key, 'candidates:', groups.get(key, {}).get('proxies', []) if key == 'Aster Claude'
                  else len(groups.get(key, {}).get('proxies', [])))
        return
    if installed:
        if not backup.exists():
            sys.exit('Original backup missing. No changes made.')
        source = backup.read_text(encoding='utf-8-sig')
        match = re.search(r'return asterRoute\(prior\(config, name\), (.+)\);', raw.decode('utf8'))
        if not match or raw != render(source, json.loads(match[1])).encode('utf8'):
            sys.exit('Installed script differs from this version. Review and restore before upgrading.')
    candidates = {p['name']: p for p in config['proxies'] if not p.get('dialer-proxy')}
    options = [n for n in groups.get('Claude', {}).get('proxies', list(candidates)) if n in candidates]
    if not options:
        sys.exit('No eligible Claude nodes.')
    pin = args.node
    if args.follow:
        local = ROOT/'nodes.local.json'
        if not local.exists():
            sys.exit('Create nodes.local.json first. See README.md.')
        pin = json.loads(local.read_text(encoding='utf-8-sig'))
        if (not isinstance(pin, list) or len(pin)!=4 or not all(n in options for n in pin)
                or len(set(pin))!=4 or 'Claude' not in groups):
            sys.exit('Expected four distinct local Claude nodes. No changes made.')
    elif args.pick or (args.action == 'install' and pin is None):
        for index, name in enumerate(options, 1):
            print(f'[{index}] {name}')
        number = input('Claude node number (Enter to cancel): ').strip()
        if number not in map(str, range(1, len(options)+1)):
            sys.exit('Cancelled. No changes made.')
        pin = options[int(number)-1]
    elif pin is None:
        pin = json.loads(match[1]) if installed else options[0]
    data = render(source, pin)
    if isinstance(pin, list):
        pin = pin[0]
    if pin not in options:
        sys.exit('Specify an available node using --node.')
    node = next((p for p in config['proxies'] if p['name'] == pin), None)
    if not node:
        sys.exit('Node unavailable.')
    # Test only with synthetic addresses. Never execute the previous script in Node.
    sample = {'proxies': [dict(name=pin, type=node['type'], server='127.0.0.1', port=1)],
              'proxy-groups': [{'name':'Claude','type':'select','proxies':[pin]}],
              'rules':['MATCH,DIRECT']}
    if node.get('dialer-proxy'):
        sys.exit('Chained node unsupported.')
    code = """const fs=require('fs'),vm=require('vm');
    const [source,sample,pin]=JSON.parse(fs.readFileSync(0,'utf8'));
    new vm.Script(source);
    const route=vm.runInNewContext(fs.readFileSync('route.js','utf8')+'\\nasterRoute');
    const result=route(sample,pin);
    if(result['proxy-groups'][1].proxies[0]!==pin) throw Error('Node not eligible');
    """
    subprocess.run(['node','-e',code], input=json.dumps([data,sample,pin]).encode(), cwd=ROOT, check=True)
    print('Script syntax OK. Claude default:', pin)
    if args.action == 'install':
        if current() != path or path.read_bytes() != raw:
            sys.exit('Subscription changed. Retry.')
        if not installed:
            if backup.exists():
                if backup.read_bytes() != raw:
                    sys.exit('Different backup exists. Review it before installing.')
            else:
                try:
                    with backup.open('xb') as out:
                        out.write(raw)
                except PermissionError:
                    sys.exit('Cannot write subscription backup. Run Install.cmd locally.')
        if data.encode('utf8') == raw:
            print('Already installed.')
            return
        replace(path, data.encode('utf8'))
        print('Installed. Reload the subscription in Verge and run status.')


if __name__ == '__main__':
    main()
