// Shared zero-dependency helper for the Bohrium OpenAI-compatible model gateway.
// Secrets are read from env at runtime and are never logged or included in errors.
const DEFAULT_BASE_URL = 'https://open.bohrium.com/openapi/model-gateway/v1';
const DEFAULT_MODEL = 'deepseek-v4.1-flash';

function getConfig(env = process.env) {
  const baseUrl = (env.BOHRIUM_BASE_URL || DEFAULT_BASE_URL).replace(/\/+$/, '');
  const rawMax = env.BOHRIUM_MAX_TOKENS;
  const maxTokens = rawMax !== undefined && rawMax !== '' && Number.isFinite(+rawMax) && +rawMax > 0
    ? Math.floor(+rawMax) : undefined;
  return {
    apiKey: env.BOHRIUM_API_KEY || env.API_KEY || '',
    baseUrl,
    model: env.BOHRIUM_MODEL || DEFAULT_MODEL,
    maxTokens,
  };
}

function redact(text, apiKey) {
  const s = String(text || '');
  return apiKey ? s.split(apiKey).join('[REDACTED]') : s;
}

async function chatCompletion({ prompt, model, baseUrl, apiKey, timeoutMs = 600000, maxTokens }) {
  if (!apiKey) throw new Error('Bohrium API key missing: set BOHRIUM_API_KEY or API_KEY');
  if (!model) throw new Error('Bohrium model missing');
  const base = (baseUrl || DEFAULT_BASE_URL).replace(/\/+$/, '');
  const body = { model, messages: [{ role: 'user', content: prompt }] };
  if (maxTokens !== undefined && maxTokens !== null && maxTokens !== '' && Number.isFinite(+maxTokens) && +maxTokens > 0) {
    body.max_tokens = Math.floor(+maxTokens);
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(`${base}/chat/completions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${apiKey}` },
      body: JSON.stringify(body),
      signal: controller.signal,
    });
    const text = await res.text();
    if (!res.ok) {
      const hint = res.status === 429 ? ' (rate limited, retry later)' : '';
      throw new Error(`Bohrium HTTP ${res.status}${hint}: ${redact(text, apiKey).slice(0, 500)}`);
    }
    let data;
    try { data = JSON.parse(text); } catch { throw new Error('Bohrium returned non-JSON response'); }
    const choice = data.choices && data.choices[0];
    const content = choice && choice.message && choice.message.content;
    if (typeof content !== 'string' || content.trim() === '') {
      const fr = choice && choice.finish_reason;
      const extra = fr === 'length'
        ? ' (finish_reason=length: token budget exhausted; unset BOHRIUM_MAX_TOKENS or set it higher for reasoning models)'
        : ` (finish_reason=${fr || 'unknown'})`;
      throw new Error(`Bohrium returned empty message.content${extra}`);
    }
    return content;
  } catch (err) {
    if (err && err.name === 'AbortError') {
      throw new Error(`Bohrium request timed out after ${Math.round(timeoutMs / 1000)}s`);
    }
    err.message = redact(err.message, apiKey);
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

module.exports = { DEFAULT_BASE_URL, DEFAULT_MODEL, getConfig, chatCompletion };
