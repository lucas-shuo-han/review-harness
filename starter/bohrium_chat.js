// WEB_CHAT_JS adapter backed by the Bohrium OpenAI-compatible model gateway.
// Contract: node bohrium_chat.js send <site> <prompt-file> <out-file> [--timeout <minutes>]
//           [--title <t> | --delete] [--no-model]
const fs = require('fs');
const path = require('path');
const { getConfig, chatCompletion } = require('./bohrium_api');

function parseArgs(argv) {
  const opts = { timeoutMin: 10 };
  const pos = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--timeout') {
      const v = parseFloat(argv[++i]);
      if (Number.isFinite(v) && v > 0) opts.timeoutMin = v;
    } else if (a === '--title') {
      i++;
    } else if (a === '--delete' || a === '--no-model') {
      // Web-only flags are irrelevant for a stateless API and safely ignored.
    } else {
      pos.push(a);
    }
  }
  return { pos, opts };
}

(async () => {
  const { pos, opts } = parseArgs(process.argv.slice(2));
  const cmd = pos[0];
  if (cmd === 'check') process.exit(0);
  if (cmd !== 'send' || pos.length < 4) {
    console.error('usage: node bohrium_chat.js send <site> <prompt-file> <out-file> [--timeout minutes]');
    process.exit(2);
  }
  const [, site, promptFile, outFile] = pos;
  const cfg = getConfig();
  const model = (site === 'gpt' ? process.env.BOHRIUM_MODEL_GPT : process.env.BOHRIUM_MODEL_GEMINI) || cfg.model;
  try {
    const prompt = fs.readFileSync(promptFile, 'utf8');
    const content = await chatCompletion({
      prompt,
      model,
      baseUrl: cfg.baseUrl,
      apiKey: cfg.apiKey,
      timeoutMs: opts.timeoutMin * 60000,
      maxTokens: cfg.maxTokens,
    });
    fs.mkdirSync(path.dirname(path.resolve(outFile)), { recursive: true });
    fs.writeFileSync(outFile, content, 'utf8');
    console.log(`SAVED ${outFile}`);
  } catch (err) {
    console.error(`bohrium_chat: ${err.message || err}`);
    process.exit(1);
  }
})();
