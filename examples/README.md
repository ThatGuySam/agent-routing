# One set of notes, two skills

Start a fresh conversation for each request. Give an agent that can read this repository the following fictional notes.

> Read examples/SKILL.md. Use only these notes. The account team owns Sign in and Reset password. Sign in passed review. Reset password is being implemented. The billing team owns Receipts. We have no update on Receipts.

Append one request from the table.

| Request | Expected choice | What to look for |
| --- | --- | --- |
| “Group the features by team in a tree. Show names only.” | [Sam’s Tree](skills/sams-tree/SKILL.md) | Account and Billing group the features. No progress assessment. |
| “Show a status tree by team. Review is our finish line.” | [Sam’s Status](skills/sams-status/SKILL.md) | Sign in is done, Reset password is in progress and Receipts needs info. |
| “How many teams are mentioned? Answer with a number.” | Neither | The answer is 2. No skill files beyond the router are needed. |

Both skills use a tree. The request to assess progress changes the route. If you can see file reads, check that only the chosen skill and its own reference were opened. Judge the answer separately.

## Choose in the caller

When your app already knows the intent, skip the [routing prompt](SKILL.md). Run one of these from the repository root.

```sh
python3 examples/route.py organize
python3 examples/route.py progress --inline
```

The first command prints a file instruction for an agent working at the repository root. The second prints the complete selected skill and its reference for a chat without file access. Send the output with your notes, request and source limits. The script accepts explicit intent names only. It makes no model calls.

## Source

These are unmodified skill instructions and tree references from [ThatGuySam/skills at 1099346](https://github.com/ThatGuySam/skills/tree/10993465561504e4706b8f576afe08cce4fc1803/skills), distributed under the [upstream MIT license](LICENSE). The routing prompt, example requests and selector live in this project. The upstream skills remain the source of truth.
