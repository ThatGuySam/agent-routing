import { readFileSync } from "node:fs"

const task = process.argv[2]
const valid = readFileSync(new URL("./routes.txt", import.meta.url), "utf8").trim().split(/\s+/)
process.stdout.write(
  valid.includes(task) && !/[^a-z0-9_-]/.test(task)
    ? readFileSync(new URL(`./record-check/${task}.txt`, import.meta.url), "utf8")
    : "Apply the stated rules and verify the answer against the supplied evidence.\n",
)
