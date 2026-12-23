// node q.js <ds|glm|MODEL> <prompt-file> [workdir]  -> runs a local CLI model non-interactively, prints the answer to stdout.
// Pluggable: point QODERCLICN at any CLI binary, or replace this file with your own wrapper that keeps the same CLI
// (`node q.js <lane> <prompt-file> [workdir]` -> answer on stdout).
// Lanes: ds -> QODER_MODEL_DS (default DeepSeek-Flash), glm -> QODER_MODEL_GLM (default GLM-5.3-Flash); any other name is passed through as a model id.
// QODER_TIMEOUT (ms, default 30 min): kill the CLI call after this long.
const { execFileSync } = require('child_process'), fs = require('fs'), path = require('path');
const [m, pf, wd] = process.argv.slice(2);
const model = { ds: process.env.QODER_MODEL_DS || 'DeepSeek-Flash', glm: process.env.QODER_MODEL_GLM || 'GLM-5.3-Flash' }[m] || m;
const Q = process.env.QODERCLICN || path.join(process.env.USERPROFILE || process.env.HOME || '', '.qoder-cn/bin/qoderclicn/qoderclicn.exe');
const out = execFileSync(Q, ['-p', '-m', model, '--no-session-persistence', '--permission-mode', 'bypass_permissions', '-w', wd || process.cwd(), fs.readFileSync(pf, 'utf8')], { encoding: 'utf8', maxBuffer: 1 << 26, timeout: +(process.env.QODER_TIMEOUT || 1800000) });
process.stdout.write(out);
