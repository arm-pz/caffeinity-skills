const INFO = {
  name: "Skillsmith by Caffeinity",
  description: "Read-only MCP connector for Skillsmith agent skills and 12 workflows.",
  endpoint: "https://mcp.skillsmith.tech/mcp",
  transport: "streamable-http",
  auth: "none",
  docs: "https://skillsmith.tech/mcp/",
  privacy: "https://skillsmith.tech/privacy/",
  terms: "https://skillsmith.tech/terms/",
  support: "https://skillsmith.tech/support/",
};

export function infoResponse(request: Request): Response {
  const accept = request.headers.get("accept") || "";
  if (accept.includes("application/json") && !accept.includes("text/html")) {
    return Response.json(INFO);
  }
  const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Skillsmith by Caffeinity MCP</title>
  <style>
    body { font-family: ui-sans-serif, system-ui, sans-serif; max-width: 40rem; margin: 3rem auto; padding: 0 1.25rem; line-height: 1.5; color: #1b1b1b; }
    a { color: #0b57d0; }
    code { font-size: 0.95em; }
  </style>
</head>
<body>
  <h1>Skillsmith by Caffeinity</h1>
  <p>Read-only MCP server for Skillsmith agent skills and 12 workflows. No sign-in. Streamable HTTP at <code>https://mcp.skillsmith.tech/mcp</code>.</p>
  <ul>
    <li><a href="https://skillsmith.tech/mcp/">Documentation</a></li>
    <li><a href="https://skillsmith.tech/privacy/">Privacy</a></li>
    <li><a href="https://skillsmith.tech/terms/">Terms</a></li>
    <li><a href="https://skillsmith.tech/support/">Support</a></li>
  </ul>
</body>
</html>`;
  return new Response(html, {
    headers: { "content-type": "text/html; charset=utf-8" },
  });
}

export function challengeResponse(env: { OPENAI_APPS_CHALLENGE?: string }): Response {
  const token = env.OPENAI_APPS_CHALLENGE?.trim();
  if (!token) {
    return new Response("Not found", { status: 404, headers: { "content-type": "text/plain; charset=utf-8" } });
  }
  return new Response(token, {
    headers: { "content-type": "text/plain; charset=utf-8" },
  });
}
