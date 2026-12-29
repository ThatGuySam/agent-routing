/** Host-side selection. Send only the returned text to the agent. */
import { readFileSync } from "node:fs"

function read(path) {
  let text
  try {
    text = readFileSync(new URL(path, import.meta.url), "utf8")
  } catch {
    throw new Error(`Cannot read ${path}`)
  }
  if (!text.trim()) throw new Error(`Empty file: ${path}`)
  return text
}

const routes = read("./routes.txt").replace(/\r?\n$/, "").split(/\r?\n/)
if (new Set(routes).size !== routes.length || routes.some(name => !/^[a-z0-9_-]+$/.test(name))) {
  throw new Error("Use one unique route per line in routes.txt")
}

function field(record, name) {
  if (record && typeof record === "object" && !Array.isArray(record) && Object.hasOwn(record, name)) {
    return record[name]
  }
}

function canOmit(event, registry, task) {
  if (Object.hasOwn(event, "tested_task")) {
    return !Object.hasOwn(event, "model") && !Object.hasOwn(event, "confirmed")
      && field(event, "state") === "ready" && event.tested_task === task
  }
  const model = field(event, "model")
  if (typeof model !== "string" || !model.trim() || field(event, "confirmed") !== true) {
    return false
  }
  const profile = field(registry, model)
  return field(field(profile, "lean"), task) === true
}

export function compose(event, registry) {
  const task = field(event, "task")
  const state = field(event, "state")
  let rule
  if (!routes.includes(task)) {
    rule = read("./guidance/unknown.txt").trim()
  } else if ((state === undefined || state === "ready") && canOmit(event, registry, task)) {
    return ""
  } else {
    rule = read(`./record-check/${task}.txt`).trim()
  }
  if (state === "missing-evidence" || state === "failed-check") {
    return read(`./guidance/${state}.txt`).trim() + "\n" + rule
  }
  return rule
}

export function prompt(event, registry) {
  const current = field(event, "state") === "ready" ? registry : undefined
  return [read("./guidance/always.txt").trim(), compose(event, current)].filter(Boolean).join("\n")
}
