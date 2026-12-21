import { createMcpHandler } from "agents/mcp/server";
import { challengeResponse, infoResponse } from "./http";
import { createServer } from "./server";

const mcpHandler = createMcpHandler(createServer, {
  route: "/mcp",
  allowedHostnames: ["mcp.skillsmith.tech", "localhost", "127.0.0.1"],
  allowedOriginHostnames: [
    "mcp.skillsmith.tech",
    "skillsmith.tech",
    "www.skillsmith.tech",
    "localhost",
    "127.0.0.1",
    "claude.ai",
    "claude.com",
    "chatgpt.com",
    "chat.openai.com",
    "platform.openai.com",
  ],
});

type WorkerEnv = Env & { OPENAI_APPS_CHALLENGE?: string };

export default {
  async fetch(request: Request, env: WorkerEnv, ctx: ExecutionContext): Promise<Response> {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/") {
      return infoResponse(request);
    }
    if (request.method === "GET" && url.pathname === "/.well-known/openai-apps-challenge") {
      return challengeResponse(env);
    }
    if (url.pathname === "/mcp") {
      return mcpHandler(request, env, ctx);
    }
    return new Response("Not found", { status: 404 });
  },
} satisfies ExportedHandler<WorkerEnv>;
