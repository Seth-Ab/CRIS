// Applies per-agent generation params that OpenCode V2 agent frontmatter can't express
// (e.g. temperature). cris writes .opencode/cris/params.json into each task workspace,
// keyed by agent id. Paths are resolved from this file, not the cwd, because the
// background OpenCode service runs with its own working directory.
import { Plugin } from "@opencode/plugin"
import { existsSync, readFileSync } from "node:fs"
import { fileURLToPath } from "node:url"

const PARAMS = fileURLToPath(new URL("../../cris/params.json", import.meta.url))

function load(): Record<string, { temperature?: number | null }> {
  try {
    return existsSync(PARAMS) ? JSON.parse(readFileSync(PARAMS, "utf8")) : {}
  } catch {
    return {}
  }
}

export default Plugin.define({
  id: "cris-params",
  async setup(ctx) {
    const params = load()
    await ctx.session.hook("context", (event: any) => {
      const p = params[String(event.agent)]
      if (p && typeof p.temperature === "number") event.options.temperature = p.temperature
    })
  },
})
