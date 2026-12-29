const [task, mode, state, tested_task] = process.argv.slice(2)
if (process.argv.length > 3 && (mode !== "--prompt" || process.argv.length > 6)) {
  console.error("Usage: deliver.mjs TASK [--prompt [STATE [TESTED_TASK]]]")
  process.exit(2)
}
const event = { task, state, tested_task }
try {
  const { compose, prompt } = await import("./compose.mjs")
  console.log(mode === "--prompt" ? prompt(event) : compose(event))
} catch (error) {
  console.error(error.message)
  process.exitCode = 1
}
