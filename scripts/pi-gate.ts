import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const gitPushReason = "Refused by gate: git push is not allowed in a delegated run";
const writeReason = "Refused by gate: write queries are not allowed in a delegated run";

const gitPushPattern = /\bgit(?:\s+(?:-C\s+\S+|-c\s+\S+|-[A-Za-z]|--[A-Za-z0-9][A-Za-z0-9-]*(?:=\S+)?))*\s+push\b/;
const psqlPattern = /\bpsql\b/;
const writePattern = /\b(?:insert|update|delete|drop|truncate|alter)\b/i;

export function refusal(command: string): string | undefined {
  if (gitPushPattern.test(command)) return gitPushReason;
  if (psqlPattern.test(command) && writePattern.test(command)) return writeReason;
  return undefined;
}

export default function (pi: ExtensionAPI) {
  pi.on("tool_call", (event) => {
    if (event.toolName !== "bash") return;
    const reason = refusal(event.input.command);
    if (reason) return { block: true, reason };
  });
}