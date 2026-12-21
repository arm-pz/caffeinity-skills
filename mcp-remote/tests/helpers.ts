export const MCP_URL = "https://mcp.skillsmith.tech/mcp";

export async function mcpRpc(
  fetchImpl: (input: RequestInfo | URL, init?: RequestInit) => Promise<Response>,
  method: string,
  params: unknown,
  id = 1,
): Promise<{ status: number; body: any; raw: string }> {
  const response = await fetchImpl(MCP_URL, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      accept: "application/json, text/event-stream",
      "mcp-protocol-version": "2025-03-26",
      host: "mcp.skillsmith.tech",
    },
    body: JSON.stringify({ jsonrpc: "2.0", id, method, params }),
  });
  const raw = await response.text();
  return { status: response.status, body: parseMcpBody(raw), raw };
}

export function parseMcpBody(raw: string): any {
  const trimmed = raw.trim();
  if (!trimmed) return null;
  if (trimmed.startsWith("{") || trimmed.startsWith("[")) {
    return JSON.parse(trimmed);
  }
  const dataLines = trimmed
    .split(/\r?\n/)
    .filter((line) => line.startsWith("data:"))
    .map((line) => line.slice(5).trim())
    .filter(Boolean);
  if (dataLines.length === 0) {
    throw new Error(`Unrecognized MCP body: ${trimmed.slice(0, 200)}`);
  }
  return JSON.parse(dataLines[dataLines.length - 1]);
}

export function toolPayload(body: any): any {
  const result = body?.result ?? body;
  if (result?.structuredContent) return result.structuredContent;
  const text = result?.content?.[0]?.text;
  if (typeof text === "string") {
    try {
      return JSON.parse(text);
    } catch {
      return text;
    }
  }
  return result;
}
