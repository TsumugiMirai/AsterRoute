"""Keep the hidden Claude selector aligned with the live Mihomo selector."""
import http.client
import io
import json
import re
import sys
import time
from urllib.parse import quote

import manage


class Pipe:
    def __init__(self, path):
        self.stream = open(path, 'r+b', buffering=0)

    def makefile(self, mode):
        return io.BufferedReader(self.stream)


def request(config, group, target=None):
    method = 'GET' if target is None else 'PUT'
    path = '/proxies/' + quote(group, safe='')
    body = b'' if target is None else json.dumps({'name': target}).encode()
    pipe = config.get('external-controller-pipe', '')
    if re.fullmatch(r'\\\\\.\\pipe\\[A-Za-z0-9_-]+', pipe):
        for name in dict.fromkeys([pipe.replace('sidecar-release', 'production'), pipe]):
            try:
                client = Pipe(name)
            except OSError:
                continue
            with client.stream:
                client.stream.write((f'{method} {path} HTTP/1.1\r\nHost: localhost\r\n'
                                     'Connection: close\r\nContent-Type: application/json\r\n'
                                     f'Content-Length: {len(body)}\r\n\r\n').encode() + body)
                with http.client.HTTPResponse(client) as response:
                    response.begin()
                    return parse(response)
    address = config.get('external-controller', '')
    if not re.fullmatch(r'127\.0\.0\.1:\d+', address) or not config.get('secret'):
        raise RuntimeError('Cannot open Verge pipe. Check local controller access.')
    conn = http.client.HTTPConnection(address, timeout=3)
    try:
        conn.request(method, path, body, {'Authorization': 'Bearer '+config['secret'],
                                         'Content-Type': 'application/json'})
        return parse(conn.getresponse())
    finally:
        conn.close()


def parse(response):
    if response.status == 204:
        return None
    if response.status != 200:
        raise RuntimeError(f'Mihomo HTTP {response.status}')
    return json.loads(response.read())


def sync(api, allowed):
    ai = api('AsterRoute AI')
    claude = api('Aster Claude')
    candidates = claude['all']
    if (ai['type'] != 'Selector' or claude['type'] != 'Selector'
            or 'REJECT' not in candidates or not set(candidates) <= set(allowed) | {'REJECT'}):
        raise RuntimeError('Reload the updated subscription in Verge.')
    selected = ai['now']
    target = selected if selected in allowed else allowed[0]
    if target not in candidates or target not in ai['all']:
        target = 'REJECT'
    if claude['now'] != target:
        api('Aster Claude', target)
        if api('Aster Claude')['now'] != target:
            raise RuntimeError('Claude selection not confirmed.')
    return f'AI: {selected} -> Claude: {target}'


def watch():
    allowed = json.loads((manage.ROOT/'nodes.local.json').read_text(encoding='utf-8-sig'))
    if not isinstance(allowed, list) or len(allowed) != 4 or len(set(allowed)) != 4:
        sys.exit('Invalid local allowlist.')
    path = manage.BASE/'clash-verge.yaml'
    stamp = previous = None
    while True:
        try:
            changed = path.stat().st_mtime_ns
            if changed != stamp:
                config = manage.read_yaml(path)
                stamp = changed
            message = sync(lambda *args: request(config, *args), allowed)
        except (OSError, http.client.HTTPException, KeyError, ValueError, TypeError,
                RuntimeError, manage.yaml.YAMLError) as error:
            message = 'NOT SYNCED: ' + (str(error) if isinstance(error, RuntimeError)
                                       else type(error).__name__)
            stamp = None
        if message != previous:
            print(message, flush=True)
            previous = message
        time.sleep(1)


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')
    try:
        watch()
    except KeyboardInterrupt:
        pass
