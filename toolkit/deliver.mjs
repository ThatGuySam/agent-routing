import { compose, prompt } from "./compose.mjs"

const [task, mode, state, tested_task] = process.argv.slice(2)
if (process.argv.length > 3 && (mode !== "--prompt" || process.argv.length > 6)) {
  console.error("Usage: deliver.mjs TASK [--prompt [STATE [TESTED_TASK]]]")
  process.exit(2)
}
const event = { task, state, tested_task }
console.log(mode === "--prompt" ? prompt(event) : compose(event))
