"""maestro's first end-to-end slice: implement -> review -> fix -> done.

Run with:
    cao workflow run maestro_task --input task="<what to do>" --input directory=<repo path> --wait

Provider/account/model routing for this slice (maestro's default preferences,
see profiles installed via `cao profile list`):
    implement -> claude_code, profile "developer"          (account: default)
    review    -> claude_code, profile "reviewer_account2"  (account: account2)
    fix       -> codex,       profile "fixer"               (default account)

Each step only receives the compact prior step's .output, not the whole
run's history -- the artifacts under <directory>/.ai/ are the durable,
inspectable record of what happened, matching maestro's token-saving handoff
requirement (spec section 10).
"""

from pathlib import Path

from cao_workflow import emit_output, get_inputs, run_step

INPUTS = {
    "task": {"type": "string", "required": True},
    "directory": {"type": "path", "required": True},
    "implementer_profile": {"type": "string", "required": False, "default": "developer"},
    "reviewer_profile": {"type": "string", "required": False, "default": "reviewer_account2"},
    "fixer_profile": {"type": "string", "required": False, "default": "fixer"},
}

inputs = get_inputs()
task = inputs["task"]
directory = str(Path(inputs["directory"]).expanduser().resolve())

implementer_profile = inputs.get("implementer_profile", "developer")
reviewer_profile = inputs.get("reviewer_profile", "reviewer_account2")
fixer_profile = inputs.get("fixer_profile", "fixer")

ai_dir = Path(directory) / ".ai"
ai_dir.mkdir(exist_ok=True)
(ai_dir / "task.md").write_text(task, encoding="utf-8")

implement_prompt = (
    f"Task:\n{task}\n\n"
    f"Work only inside {directory}. Run `git status` first. When finished, "
    "run `git diff` yourself to confirm your change, then summarize what you "
    "changed (absolute file paths) and how to verify it."
)
implementation = run_step(
    "claude_code",
    implementer_profile,
    implement_prompt,
    working_directory=directory,
)
(ai_dir / "implementation.md").write_text(implementation.output, encoding="utf-8")

review_prompt = (
    f"A developer just made changes in {directory} for this task:\n{task}\n\n"
    f"Their own summary of the change:\n{implementation.output}\n\n"
    "Run `git diff` yourself in that directory to see the actual changes -- "
    "do not trust the summary alone. List concrete issues with file/line "
    "references, or reply with the single word APPROVED if there are none."
)
review = run_step(
    "claude_code",
    reviewer_profile,
    review_prompt,
    working_directory=directory,
)
(ai_dir / "review.md").write_text(review.output, encoding="utf-8")

fixed = False
if "APPROVED" not in review.output.upper():
    fix_prompt = (
        f"A reviewer found issues with changes in {directory} for this task:\n{task}\n\n"
        f"Review findings:\n{review.output}\n\n"
        "Fix every finding directly in the working tree. Re-run any relevant "
        "build/test command afterward and report the result."
    )
    fix = run_step(
        "codex",
        fixer_profile,
        fix_prompt,
        working_directory=directory,
    )
    (ai_dir / "fix.md").write_text(fix.output, encoding="utf-8")
    fixed = True

emit_output(
    {
        "task": task,
        "directory": directory,
        "review_approved": not fixed,
        "fixed": fixed,
        "artifacts": [str(p) for p in sorted(ai_dir.glob("*.md"))],
    }
)
