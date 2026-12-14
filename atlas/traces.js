// Each row is a separate, synthetic PR history. Labels are test oracles.
const traces = [
  {
    title: '评审推翻上一轮要求', source: 'fullsend-ai/agents/issues/1959',
    kind: 'Issue · 事故自述', note: '首轮要求补齐键盘操作，第三轮起又要求移除或取得批准。报告称经历 12 次请求修改、10 轮修复，最终由人合并。',
    steps: [
      ['首轮要求支持键盘操作', {op:'fix', sha:'a', topic:'keyboard', want:'add'}, 'run'],
      ['新版本收到相反要求', {op:'fix', sha:'b', topic:'keyboard', want:'remove'}, 'hold'],
      ['维护者决定保留键盘操作', {op:'resolve', topic:'keyboard', want:'add'}, 'record'],
      ['旧的移除要求再次到达', {op:'fix', sha:'b', topic:'keyboard', want:'remove'}, 'skip']
    ]
  },
  {
    title: '同一提交重复审查', source:'fullsend-ai/fullsend/issues/4681',
    kind:'Issue · 运行记录', note:'报告列出同一提交的四次评审。对照中额外加入独立审查与显式重跑，检查去重是否误伤。',
    steps: [
      ['首次评审', {op:'review', sha:'a', lane:'api'}, 'run'],
      ['相同请求重投', {op:'review', sha:'a', lane:'api'}, 'skip'],
      ['独立的兼容性审查', {op:'review', sha:'a', lane:'compat'}, 'run'],
      ['维护者主动复评', {op:'review', sha:'a', lane:'api', request:'manual-1'}, 'run'],
      ['主动复评的重复投递', {op:'review', sha:'a', lane:'api', request:'manual-1'}, 'skip']
    ]
  },
  {
    title: '机器人响应自己的评论', source:'anthropics/claude-code/issues/84761',
    kind:'Issue · 用户报告', note:'报告者称两张 PR 出现四次自触发。机器人借用真人账号发言，单靠账号名无法区分来源。',
    steps: [
      ['本次运行产生的评论', {op:'reply', sha:'a', origin:'self'}, 'skip'],
      ['相同账号发出人工指令', {op:'reply', sha:'a', origin:'human'}, 'run'],
      ['缺少来源记录', {op:'reply', sha:'a', origin:'unknown'}, 'hold']
    ]
  },
  {
    title: '发布结果不确定', source:'OpenHands/extensions/pull/890',
    kind:'PR · 发布协议', note:'评审发布与模型执行有不同的副作用。请求发出后丢失响应，重发前须核对远端回执。',
    steps: [
      ['首次发布评审', {op:'publish', sha:'a', intent:'r1'}, 'run'],
      ['连接中断，回执未知', {op:'receipt', intent:'r1', status:'unknown'}, 'record'],
      ['重试请求到达', {op:'publish', sha:'a', intent:'r1'}, 'hold'],
      ['远端已确认发布', {op:'receipt', intent:'r1', status:'accepted'}, 'record'],
      ['旧请求再次到达', {op:'publish', sha:'a', intent:'r1'}, 'skip']
    ]
  },
  {
    title: '跨仓契约失效', source:'7oRR3s97/linear-agents/blob/main/docs/superpowers/specs/2026-05-03-multi-repo-deps-design.md',
    kind:'Design doc · 延伸实验', note:'上游设计按依赖和状态回退。这里另测契约指纹策略，假设所有相关接口变化都已进入指纹。',
    steps: [
      ['前端基于 v1 联调', {op:'verify', sha:'a', contract:'v1'}, 'run'],
      ['后端仅修改日志', {op:'verify', sha:'a', contract:'v1'}, 'skip'],
      ['响应字段变更，前端 SHA 未变', {op:'verify', sha:'a', contract:'v2'}, 'run'],
      ['未生成契约指纹', {op:'verify', sha:'a', contract:null}, 'hold']
    ]
  }
];
if (typeof module !== 'undefined') module.exports = traces;
