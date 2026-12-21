# OpenAI plugin scaffold

This folder is ready to zip after `https://mcp.skillsmith.tech/mcp` is deployed.

## Contents

- `plugin.json` — portable plugin manifest
- `mcp.json` — Streamable HTTP connection to `https://mcp.skillsmith.tech/mcp` with `"auth": { "type": "none" }`

## Package

From `mcp-remote/`:

```sh
cd openai-plugin
zip -r ../skillsmith-openai-plugin.zip plugin.json mcp.json
```

Upload the ZIP at [https://platform.openai.com/plugins](https://platform.openai.com/plugins).

Domain verification uses `GET https://mcp.skillsmith.tech/.well-known/openai-apps-challenge`. Set the token with:

```sh
npx wrangler secret put OPENAI_APPS_CHALLENGE
```

The Worker returns 404 on that path until the secret or env var is set.
