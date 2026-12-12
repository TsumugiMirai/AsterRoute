const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const route = vm.runInNewContext(fs.readFileSync(__dirname+'/route.js','utf8')+'\nasterRoute');
function fixture() {
  return {proxies:[{name:'A',type:'vless'},{name:'B',type:'ss'},{name:'local',type:'direct'}],
    'proxy-groups':[{name:'Claude',type:'select',proxies:['A','DIRECT']}],
    rules:['IP-CIDR,192.0.2.0/24,Claude,no-resolve','MATCH,DIRECT']};
}
for(const pin of ['A','B','local','missing','DIRECT','']) {
  const c=route(fixture(),pin);
  assert.equal(c['proxy-groups'][1].proxies.join(),pin==='A'?'A':'REJECT');
  assert.equal(c['proxy-groups'][2].proxies.join(),'A,B');
  assert.equal(c['proxy-groups'].filter(g=>!g.hidden).map(g=>g.name).join(),'AsterRoute AI');
  assert.equal(c['proxy-groups'][1]['disable-udp'],true);
  assert.equal(c.rules.at(-1),'MATCH,DIRECT');
  for(const item of ['DOMAIN-SUFFIX,claude.ai','PROCESS-NAME,claude.exe']) {
    assert.equal(c.rules[c.rules.indexOf(item+',Aster Claude')-1],'AND,((NETWORK,UDP),('+item+')),REJECT');
  }
  assert.ok(c.rules.includes('IP-CIDR,192.0.2.0/24,Aster Claude,no-resolve'));
  for (const rule of ['DOMAIN-SUFFIX,chatgpt.com','DOMAIN-SUFFIX,gemini.google.com',
                      'PROCESS-NAME,codex.exe','PROCESS-NAME,Antigravity.exe'])
    assert.ok(c.rules.includes(rule+',AsterRoute AI'));
  const before=JSON.stringify(c);
  assert.equal(JSON.stringify(route(c,pin)),before);
}
const switched=fixture();
switched['proxy-groups'][0].proxies.push('B');
route(switched,'B');
switched['proxy-groups'][2].proxies.reverse();
assert.equal(switched['proxy-groups'][1].proxies.join(),'B');
switched.proxies.pop();
switched.proxies.pop();
route(switched,'B');
assert.equal(switched['proxy-groups'][1].proxies.join(),'REJECT');
assert.equal(switched['proxy-groups'][2].proxies.join(),'A');
console.log('Routing, pin isolation and node removal passed');
