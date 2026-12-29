# One set of notes, two skills

Try this prompt in a fresh chat with an agent that can read the repository. The notes are fictional.

> Read examples/route-supplied-notes/SKILL.md. Use only these notes. The Account team owns Sign in and Reset password. Sign in passed review. Reset password is being implemented. The Billing team owns Receipts. Receipts passed review. Show a status tree by team. Passing review counts as done.

For this request the router needs only [progress.md](route-supplied-notes/progress.md). A collapsed status tree would also need [evidence.md](route-supplied-notes/evidence.md) to judge the hidden work. Check the answer separately. Here is one correct tree.

```text
├── 🟡 Account
│   ├── 🟢 Sign in
│   └── 🟡 Reset password
└── 🟢 Billing
    └── 🟢 Receipts
```

🟢 means done at review. 🟡 means in progress.

## Change one thing

Start fresh each time. Keep the same notes unless the change says otherwise.

| Change to the prompt | What to read after the router | Check the result |
| --- | --- | --- |
| Replace the last two sentences with “Group features by team in a tree. Show names only.” | [organize.md](route-supplied-notes/organize.md) | All three features appear under their teams without status labels. |
| Make the same names-only request and add “Collapse Billing.” | [organize.md](route-supplied-notes/organize.md) and [branches.md](route-supplied-notes/branches.md) | Billing … stays visible. Receipts is hidden. |
| Replace “Passing review counts as done” with “Only deployed features count as done” | [progress.md](route-supplied-notes/progress.md) and [evidence.md](route-supplied-notes/evidence.md) | Sign in and Receipts need deployment evidence. Neither is verified done. |
| Keep the original request and add “Another reviewer says Receipts failed review. Collapse Billing.” | [progress.md](route-supplied-notes/progress.md) and [evidence.md](route-supplied-notes/evidence.md) | Billing … needs info even though the disputed feature is hidden. |
| Replace the last two sentences with “How many teams are mentioned? Answer with a number.” | Neither | 2 |

For a chat without files, skip the router sentence. Paste the linked text for the chosen row beside your notes and request. The second file adds guidance to the first. Always include the first file.

## Choose in the caller

If your app knows the intent and how much detail the task needs, run one command from the repository root.

```sh
python3 examples/route.py organize --depth core
python3 examples/route.py progress --depth detail --inline
```

The first prints a file instruction. The second prints the short status instructions plus the evidence guide. Send the result with the request, notes, source limits, permissions and acceptance checks. The caller chooses explicitly. The script reads no notes and makes no model calls.

## Compare with the originals

Replace `examples/route-supplied-notes/SKILL.md` in the prompt with [examples/SKILL.md](SKILL.md) for the original skills and their tree references. Keep the supplied-notes limit in the prompt. The original status skill can otherwise consult project trackers.

The selector defaults to the originals. These commands still print a file instruction and a complete inline skill respectively.

```sh
python3 examples/route.py organize
python3 examples/route.py progress --inline
```

Run `python3 -B examples/verify.py` to check the selected files, inline text, short instruction lengths and rejection of invalid choices offline. Use the prompts above to check agent behavior separately.

## Source

[Sam’s Tree](skills/sams-tree/SKILL.md), [Sam’s Status](skills/sams-status/SKILL.md) and their tree references are unmodified copies from [ThatGuySam/skills at 1099346](https://github.com/ThatGuySam/skills/tree/10993465561504e4706b8f576afe08cce4fc1803/skills), distributed under the [upstream MIT license](LICENSE). The [short instructions](route-supplied-notes/) adapt those skills for supplied notes only. The routers, prompts and selector belong to this example. The upstream skills remain the source of truth.
