import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const APP_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
// BCN layout: the room lives in roast_room/app/, the skill and agents in the repo's .claude/.
export const ROOM_ROOT = path.resolve(APP_ROOT, "..");
export const REPO_ROOT = path.resolve(ROOM_ROOT, "..");
export const BRAINS_DIR = path.join(REPO_ROOT, ".claude", "skills", "roast-room", "brains");
export const ROSTER = path.join(REPO_ROOT, ".claude", "skills", "roast-room", "roster.json");
export const AGENTS_DIR = path.join(REPO_ROOT, ".claude", "agents");
export const SESSIONS_DIR = path.join(ROOM_ROOT, "sessions");

let cache = null;
export function env(key) {
  if (process.env[key]) return process.env[key];
  if (!cache) {
    cache = {};
    const p = path.join(ROOM_ROOT, ".env");
    if (fs.existsSync(p)) {
      for (const line of fs.readFileSync(p, "utf8").split(/\r?\n/)) {
        const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
        if (m && !(m[1] in cache)) cache[m[1]] = m[2].trim();
      }
    }
  }
  return cache[key] || "";
}
