// node q.js <ds|glm|MODEL> <prompt-file> [workdir]  -> runs a local CLI model non-interactively, prints the answer to stdout.
// Pluggable: point QODERCLICN at any CLI binary, or replace this file with your own wrapper that keeps the same CLI
// (`node q.js <lane> <prompt-file> [workdir]` -> answer on stdout).
// Lanes: ds -> QODER_MODEL_DS (default DeepSeek-Flash), glm -> QODER_MODEL_GLM (default GLM-5.3-Flash); any other name is passed through as a model id.
// QODER_TIMEOUT (ms, default 30 min): kill the CLI call after this long.
const { execFileSync } = require('child_process'), fs = require('fs'), path = require('path');
const [m, pf, wd] = process.argv.slice(2);
if (process.env.QODER_BACKEND === 'bohrium') {
  const { getConfig, chatCompletion } = require('./bohrium_api');
  const cfg = getConfig();
  const model = { ds: process.env.BOHRIUM_MODEL_DS || 'deepseek-v4.1-flash', glm: process.env.BOHRIUM_MODEL_GLM || 'glm-5.3-flash' }[m] || m;
  chatCompletion({
    prompt: fs.readFileSync(pf, 'utf8'), model, baseUrl: cfg.baseUrl, apiKey: cfg.apiKey,
    timeoutMs: +(process.env.QODER_TIMEOUT || 1800000), maxTokens: cfg.maxTokens,
  }).then(out => process.stdout.write(out)).catch(err => { console.error(`q.js (bohrium): ${err.message || err}`); process.exit(1); });
} else {
const model = { ds: process.env.QODER_MODEL_DS || 'DeepSeek-Flash', glm: process.env.QODER_MODEL_GLM || 'GLM-5.3-Flash' }[m] || m;
const Q = process.env.QODERCLICN || path.join(process.env.USERPROFILE || process.env.HOME || '', '.qoder-cn/bin/qoderclicn/qoderclicn.exe');
const out = execFileSync(Q, ['-p', '-m', model, '--no-session-persistence', '--permission-mode', 'bypass_permissions', '-w', wd || process.cwd(), fs.readFileSync(pf, 'utf8')], { encoding: 'utf8', maxBuffer: 1 << 26, timeout: +(process.env.QODER_TIMEOUT || 1800000) });
process.stdout.write(out);
}
