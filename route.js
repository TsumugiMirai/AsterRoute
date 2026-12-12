// Clash Verge Rev subscription script. Install after the subscription's own main().
function main(config) {
  return asterRoute(config, "");
}

function asterRoute(config, pin) {
  const groups = config["proxy-groups"] || (config["proxy-groups"] = []);
  const nodes = (config.proxies || []).filter(p =>
    p && p.name && /^(ss|ssr|vmess|vless|trojan|hysteria2?|tuic|wireguard|anytls|snell|mieru)$/i.test(p.type)
    && !p["dialer-proxy"] && !/^(DIRECT|REJECT|PASS|GLOBAL|COMPATIBLE|REJECT-DROP)$/i.test(p.name)
    && !groups.some(g => g.name === p.name)
  ).map(p => p.name);
  const original = groups.find(g => g.name === "Claude");
  const selected = pin && nodes.includes(pin) && (!original ||
    (original.type === "select" && (original.proxies || []).includes(pin)));
  const strict = selected ? pin : "REJECT";
  const normal = selected ? [pin].concat(nodes.filter(n => n !== pin)) : nodes;
  function group(name, list, blockUDP) {
    if ((config.proxies || []).some(p => p.name === name)) return "REJECT";
    const entry = {name, type:"select", proxies:list.length ? list : ["REJECT"],
      hidden:blockUDP, "disable-udp":blockUDP};
    const index = groups.findIndex(g => g.name === name);
    if (index === -1) groups.push(entry);
    else groups[index] = entry;
    return name;
  }
  // The original group may still be referenced by subscription DNS settings.
  if (original) original.hidden = true;
  const claude = group("Aster Claude", [strict], true);
  const ai = group("AsterRoute AI", normal, false);
  const rules = [];
  function add(target, conditions) {
    for (const condition of conditions) {
      if (target === claude) rules.push("AND,((NETWORK,UDP),(" + condition + ")),REJECT");
      rules.push(condition + "," + target);
    }
  }
  const domains = list => list.split(" ").map(d => "DOMAIN-SUFFIX," + d);
  add(claude, [
    "PROCESS-NAME,claude.exe",
    "PROCESS-PATH-WILDCARD,C:\\Program Files\\WindowsApps\\Claude_*__pzs8sxrjxfjjc\\*",
    "DOMAIN,anthropic.auth0.com", "DOMAIN,anthropic.com.cdn.cloudflare.net",
    "DOMAIN,servd-anthropic-website.b-cdn.net", "DOMAIN,anthropic-com.ghost.io"
  ].concat(domains("claude.ai claude.com anthropic.com clau.de claudemcpclient.com claudemcpcontent.com claudeusercontent.com claudeassets.com claude.site claudeusercontent.net")));
  // Keep prior subscription IP matches, including no-resolve, on the pinned route.
  for (const rule of config.rules || []) {
    const match = /^(IP-CIDR6?,[^,]+),Claude(,no-resolve)?$/.exec(rule);
    if (match) {
      rules.push("AND,((NETWORK,UDP),(" + match[1] + (match[2] || "") + ")),REJECT");
      rules.push(match[1] + "," + claude + (match[2] || ""));
    }
  }
  add(ai, domains("openai.com chatgpt.com oaistatic.com oaiusercontent.com chatgpt.live openaiapi-site.azureedge.net"));
  add(ai, domains("gemini.google.com aistudio.google.com ai.google.dev generativelanguage.googleapis.com proactivebackend-pa.googleapis.com cloudcode-pa.googleapis.com daily-cloudcode-pa.googleapis.com antigravity.google antigravity.googleapis.com bard.google.com alkalimakersuite-pa.clients6.google.com"));
  add(ai, ["PROCESS-NAME,ChatGPT.exe","PROCESS-NAME,codex.exe",
    "PROCESS-PATH-WILDCARD,C:\\Program Files\\WindowsApps\\OpenAI.Codex_*__2p2nqsd0c76g0\\*"]);
  add(ai, ["PROCESS-NAME,Gemini.exe","PROCESS-NAME,Antigravity.exe","PROCESS-NAME,language_server_windows_x64.exe"]);
  config["find-process-mode"] = "always";
  config.rules = Array.from(new Set(rules.concat(config.rules || [])));
  return config;
}
