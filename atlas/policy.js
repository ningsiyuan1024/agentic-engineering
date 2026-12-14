// State scope: one ordered PR history, one policy, no concurrent writers.
function controller(mode) {
  const seen = new Set(), decisions = new Map(), requests = new Map(), receipts = new Map();
  return e => {
    if (e.op === 'resolve') {
      decisions.set(e.topic, e.want);
      requests.delete(e.topic);
      return 'record';
    }
    if (e.op === 'receipt') {
      if (receipts.get(e.intent) !== 'accepted') receipts.set(e.intent, e.status);
      return 'record';
    }
    if (mode === 'all') return 'run';
    function once(key) {
      if (seen.has(key)) return 'skip';
      seen.add(key);
      return 'run';
    }
    if (mode === 'sha') return once(JSON.stringify([e.op, e.sha]));
    if (mode !== 'context') throw Error('Unknown policy');
    switch (e.op) {
      case 'review':
        return once(JSON.stringify([e.op, e.sha, e.lane, e.request ?? 'auto']));
      case 'verify':
        return e.contract ? once(JSON.stringify([e.op, e.sha, e.contract])) : 'hold';
      case 'reply':
        return e.origin === 'self' ? 'skip' : e.origin === 'human' ? 'run' : 'hold';
      case 'publish':
        if (receipts.has(e.intent)) return receipts.get(e.intent) === 'accepted' ? 'skip' : 'hold';
        receipts.set(e.intent, 'pending');
        return 'run';
      case 'fix':
        if (decisions.has(e.topic) && decisions.get(e.topic) !== e.want) return 'skip';
        if (requests.has(e.topic) && requests.get(e.topic) !== e.want) return 'hold';
        requests.set(e.topic, e.want);
        return once(JSON.stringify([e.op, e.sha, e.topic, e.want]));
      default: throw Error('Unknown operation');
    }
  };
}
function replay(trace, mode) {
  const decide = controller(mode);
  return trace.steps.map(([, event]) => decide(event));
}
if (typeof module !== 'undefined') module.exports = {controller, replay};
