// Curated single-fault mutations on the controller, evaluated in memory.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const traces = require('./traces');
const extra = [
  [
    [{op:'fix', sha:'a', topic:'keyboard', want:'add'}, 'run'],
    [{op:'resolve', topic:'keyboard', want:'remove'}, 'record'],
    [{op:'fix', sha:'b', topic:'keyboard', want:'remove'}, 'run']
  ],
  [
    [{op:'receipt', intent:'x', status:'accepted'}, 'record'],
    [{op:'receipt', intent:'x', status:'unknown'}, 'record'],
    [{op:'publish', intent:'x'}, 'skip']
  ],
  [
    [{op:'review', lane:'api', sha:'a'}, 'run'],
    [{op:'review', lane:'api', sha:'b'}, 'run']
  ],
  [
    [{op:'publish', intent:'x'}, 'run'],
    [{op:'publish', intent:'x'}, 'hold'],
    [{op:'publish', intent:'y'}, 'run']
  ]
];
const faults = [
  ['ignore lane', 'e.sha, e.lane,', 'e.sha,'],
  ['ignore request', "e.request ?? 'auto'", "'auto'"],
  ['ignore contract', 'e.sha, e.contract]', 'e.sha]'],
  ['allow self reply', "e.origin === 'self' ? 'skip'", "e.origin === 'self' ? 'run'"],
  ['blind retry', "=== 'accepted' ? 'skip' : 'hold'", "=== 'accepted' ? 'skip' : 'run'"],
  ['discard conflict', "requests.get(e.topic) !== e.want) return 'hold'", "requests.get(e.topic) !== e.want) return 'skip'"],
  ['ignore revision', 'e.sha, e.lane,', 'e.lane,'],
  ['forget pending', "receipts.set(e.intent, 'pending');", ''],
  ['stale request', 'requests.delete(e.topic);', ''],
  ['late timeout', "if (receipts.get(e.intent) !== 'accepted')", '']
];
const code = fs.readFileSync(path.join(__dirname,'policy.js'),'utf8');
const base = traces.map(t=>t.steps.map(([,e,a])=>[e,a]));
function check(src, groups) {
  const factory = vm.runInNewContext(src+'\ncontroller');
  return groups.map(group=>{
    const choose = factory('context');
    return group.every(([e,a])=>choose(e)===a);
  });
}
const original = check(code,base.concat(extra));
if (original.includes(false)) throw Error('Failed histories: '+original.map((v,i)=>v?'':i+1).filter(Boolean));
let before=0, after=0;
for (const [name, target, replacement] of faults) {
  if (code.split(target).length !== 2) throw Error('Invalid mutation: '+name);
  const variant = code.replace(target, replacement);
  const result = check(variant, base.concat(extra));
  const old = result.slice(0,base.length).includes(false);
  const full = result.includes(false);
  before+=old;
  after+=full;
  console.log(name, old?'base':full?'extended':'survives');
}
console.log({before,after,total:faults.length});
if (after !== faults.length) process.exitCode=1;
