const assert = require('node:assert/strict');
const traces = require('./traces');
const {controller, replay} = require('./policy');
for (const mode of ['all','sha','context']) {
  let extra = 0, missed = 0, holds = 0, correct = 0, total = 0;
  for (const trace of traces) {
    const actions = replay(trace, mode);
    trace.steps.forEach(([, e, expected], i) => {
      const actual = actions[i];
      if (mode === 'context') assert.equal(actual, expected, trace.title);
      if (expected === 'record') return;
      total++;
      correct += actual === expected;
      extra += actual === 'run' && expected !== 'run';
      missed += actual !== 'run' && expected === 'run';
      holds += actual === 'hold';
    });
  }
  console.log(mode, {correct, total, extra, missed, holds});
}
const decide = controller('context');
const event = {op:'publish', intent:'1'};
assert.equal(decide(event),'run');
assert.equal(decide(event),'hold');
assert.equal(decide({...event, intent:'2'}),'run');
assert.equal(controller('context')(event),'run');
assert.throws(() => decide({op:'bad'}));
