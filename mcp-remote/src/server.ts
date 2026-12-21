import { McpServer } from "@modelcontextprotocol/server";
import { registerTools } from "./tools";

export const SERVER_INSTRUCTIONS =
  "Skillsmith by Caffeinity: open agent skills and 12 workflows. Search with search_skills or list_workflows, read a skill with read_skill, and give install commands with get_install_command.";

export function createServer(): McpServer {
  const server = new McpServer(
    {
      name: "skillsmith",
      title: "Skillsmith by Caffeinity",
      version: "1.0.0",
    },
    { instructions: SERVER_INSTRUCTIONS },
  );
  registerTools(server);
  return server;
}
