// Render a ChatGPT conversation JSON (from fetch_chat_json.cjs) to lossless Markdown.
// node render_chat.cjs <conv.json> <out.md>
const fs = require('fs');
const [inFile, outFile] = process.argv.slice(2);
if (!inFile || !outFile) { console.error('usage: node render_chat.cjs <conv.json> <out.md>'); process.exit(1); }
const conv = JSON.parse(fs.readFileSync(inFile, 'utf8'));
const chain = [];
for (let n = conv.current_node; n; n = conv.mapping[n].parent) chain.push(conv.mapping[n]);
chain.reverse();
const out = [
  `# ChatGPT 对话归档：${conv.title || ''}`,
  '',
  `- conversation id: ${conv.conversation_id || ''}`,
  `- create_time: ${conv.create_time ? new Date(conv.create_time * 1000).toISOString() : ''}`,
  `- update_time: ${conv.update_time ? new Date(conv.update_time * 1000).toISOString() : ''}`,
  `- default_model_slug: ${conv.default_model_slug || ''}`,
  '',
];
let turns = 0, nodes = 0;
for (const node of chain) {
  const m = node.message;
  if (!m || !m.content) continue;
  const role = m.author && m.author.role;
  if (!['user', 'assistant'].includes(role)) continue;
  if (m.metadata && m.metadata.is_visually_hidden_from_conversation) continue;
  const ct = m.content.content_type;
  let body = '';
  if (ct === 'text' || ct === 'multimodal_text') {
    body = (m.content.parts || []).map(p => typeof p === 'string' ? p : (p && p.asset_pointer ? `[attachment ${p.asset_pointer}]` : '')).join('\n');
  } else if (ct === 'code') {
    body = '```\n' + (m.content.text || '') + '\n```';
  } else continue;
  const att = ((m.metadata || {}).attachments || []).map(a => `[file: ${a.name}]`).join(' ');
  if (!body.trim() && !att) continue;
  if (role === 'user') turns++;
  nodes++;
  const t = m.create_time ? new Date(m.create_time * 1000).toISOString().slice(0, 16).replace('T', ' ') : '';
  const head = role === 'user' ? `## 用户 #${turns}${t ? ' · ' + t : ''}` : `## ChatGPT${t ? ' · ' + t : ''}`;
  out.push(head, '', att, body.trim(), '');
}
fs.writeFileSync(outFile, out.join('\n'), 'utf8');
console.log('rendered', turns, 'user turns,', nodes, 'messages,', fs.statSync(outFile).size, 'bytes');
