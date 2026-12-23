// node q.js <ds|glm> <prompt-file> [workdir]  -> runs Qoder CLI non-interactively, prints result
// QODER_TIMEOUT (ms, default 30 min): kill the CLI call after this long.
const { execFileSync } = require('child_process'), fs = require('fs'), path = require('path');
const [m, pf, wd] = process.argv.slice(2);
const model = { ds: 'DeepSeek-Flash', glm: 'GLM-5.3-Flash' }[m];
const Q = process.env.QODERCLICN || path.join(process.env.USERPROFILE || process.env.HOME || '', '.qoder-cn/bin/qoderclicn/qoderclicn.exe');
const out = execFileSync(Q, ['-p', '-m', model, '--no-session-persistence', '--permission-mode', 'bypass_permissions', '-w', wd || process.cwd(), fs.readFileSync(pf, 'utf8')], { encoding: 'utf8', maxBuffer: 1 << 26, timeout: +(process.env.QODER_TIMEOUT || 1800000) });
process.stdout.write(out);
