// Self-contained offline tests for Bohrium integration (mock HTTP server, zero external deps).
const assert = require('assert');
const http = require('http');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFile } = require('child_process');
const run = (args, env) => new Promise(resolve => {
  execFile(process.execPath, args, { env, encoding: 'utf8' }, (error, stdout, stderr) => {
    resolve({ status: error ? (error.code || 1) : 0, stdout, stderr });
  });
});
const DIR = __dirname;
const CHAT = path.join(DIR, 'bohrium_chat.js');
const Q = path.join(DIR, 'q.js');
const FAKE_KEY = 'test-secret-key-9f8e7d6c';

(async () => {
  const requests = [];
  const server = http.createServer((req, res) => {
    let body = '';
    req.on('data', d => { body += d; });
    req.on('end', () => {
      const parsed = JSON.parse(body || '{}');
      requests.push({ url: req.url, auth: req.headers.authorization, body: parsed });
      res.setHeader('Content-Type', 'application/json');
      if (req.headers.authorization !== `Bearer ${FAKE_KEY}`) {
        res.statusCode = 401;
        res.end(JSON.stringify({ error: 'bad key ' + FAKE_KEY }));
        return;
      }
      if (parsed.model === 'fail-model') {
        res.statusCode = 500;
        res.end(JSON.stringify({ error: 'boom ' + FAKE_KEY }));
        return;
      }
      res.end(JSON.stringify({
        choices: [{ message: { role: 'assistant', content: '```md\nANSWER\n```\n', reasoning_content: 'hidden thinking' }, finish_reason: 'stop' }],
      }));
    });
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const baseUrl = `http://127.0.0.1:${server.address().port}/v1`;
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'bohrium-test-'));
  const promptFile = path.join(tmp, 'prompt.txt');
  fs.writeFileSync(promptFile, 'Hello Bohrium 你好', 'utf8');
  const env = { ...process.env, BOHRIUM_BASE_URL: baseUrl, BOHRIUM_API_KEY: FAKE_KEY, API_KEY: '' };
  delete env.BOHRIUM_MODEL;
  delete env.BOHRIUM_MODEL_GPT;
  delete env.BOHRIUM_MODEL_GEMINI;
  try {
    const out1 = path.join(tmp, 'out1.md');
    const r1 = await run([CHAT, 'send', 'gemini', promptFile, out1, '--timeout', '2', '--delete', '--no-model'], env);
    assert.strictEqual(r1.status, 0, r1.stderr);
    assert(r1.stdout.includes(`SAVED ${out1}`), r1.stdout);
    assert.strictEqual(fs.readFileSync(out1, 'utf8'), '```md\nANSWER\n```\n');
    assert.strictEqual(requests[0].body.model, 'deepseek-v4.1-flash');
    assert.strictEqual(requests[0].body.messages[0].content, 'Hello Bohrium 你好');
    assert.strictEqual('max_tokens' in requests[0].body, false, 'max_tokens omitted by default');
    assert.strictEqual('temperature' in requests[0].body, false, 'temperature omitted by default');

    const out2 = path.join(tmp, 'out2.md');
    const r2 = await run([CHAT, 'send', 'gpt', promptFile, out2], { ...env, BOHRIUM_MODEL_GPT: 'glm-5.3-flash' });
    assert.strictEqual(r2.status, 0, r2.stderr);
    assert.strictEqual(requests[1].body.model, 'glm-5.3-flash');

    const out3 = path.join(tmp, 'out3.md');
    const r3 = await run([CHAT, 'send', 'gemini', promptFile, out3], { ...env, BOHRIUM_MODEL: 'fail-model' });
    assert.notStrictEqual(r3.status, 0);
    assert(!r3.stderr.includes(FAKE_KEY) && !r3.stdout.includes(FAKE_KEY), 'API key leaked in output');

    for (const [lane, expected] of [['ds', 'deepseek-v4.1-flash'], ['glm', 'glm-5.3-flash'], ['kimi-k3.2-flash', 'kimi-k3.2-flash']]) {
      const rq = await run([Q, lane, promptFile], { ...env, QODER_BACKEND: 'bohrium' });
      assert.strictEqual(rq.status, 0, rq.stderr);
      assert.strictEqual(rq.stdout, '```md\nANSWER\n```\n');
      assert.strictEqual(requests[requests.length - 1].body.model, expected);
    }
    console.log('ALL BOHRIUM TESTS PASSED');
  } finally {
    server.close();
    fs.rmSync(tmp, { recursive: true, force: true });
  }
})().catch(e => { console.error(e); process.exit(1); });


