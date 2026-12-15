// Used only by --follow. The allowlist is embedded in the local script.
function asterRoute(config, allowed) {
  const result = fixedRoute(config, allowed[0]);
  const groups = result["proxy-groups"];
  const original = groups.find(g => g.name === "Claude");
  const ai = groups.find(g => g.name === "AsterRoute AI");
  const target = groups.find(g => g.name === "Aster Claude");
  if (target && ai && original && original.type === "select") {
    const eligible = allowed.filter(n => ai.proxies.includes(n) && original.proxies.includes(n));
    target.proxies = eligible.includes(allowed[0]) ? eligible.concat("REJECT") : ["REJECT"].concat(eligible);
  }
  return result;
}
