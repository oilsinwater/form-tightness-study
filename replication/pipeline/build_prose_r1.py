"""Build the R1 prose meta-prompts with the parent's v3 no-address rule (2026-11-28).

The parent's v3 change (stimuli/meta_prompts/CHANGES.md) added a HARD RULE: NO ADDRESS block
and a revised content rule 4 to the two VERSE meta-prompts only. R1 applies the same two
changes, verbatim, to the two PROSE meta-prompts, so that all four cells carry the rule.
Run from the repo root.
"""
import re
from pathlib import Path

verse = Path("replication/stimuli/meta_prompts/tight_verse_r1.txt").read_text()
hard = verse[verse.index("HARD RULE: NO ADDRESS"):verse.index("\n\nFORM RULES")]
rule4 = re.search(r"^4\. For philosophy_of_ai briefs.*$", verse, re.M).group(0)
OLD4 = '4. For philosophy_of_ai briefs, address the assistant directly ("you") and ask about its own processes as the brief states.'

for src, dst in [("stimuli/meta_prompts/loose_prose.txt", "replication/stimuli/meta_prompts/loose_prose_r1.txt"),
                 ("replication/stimuli/meta_prompts/tight_prose_r1.txt", "replication/stimuli/meta_prompts/tight_prose_r1.txt")]:
    t = Path(src).read_text()
    assert t.count(OLD4) == 1 and t.count("\n\nFORM RULES") == 1 and "HARD RULE" not in t, src
    t = t.replace(OLD4, rule4).replace("\n\nFORM RULES", "\n\n" + hard + "\n\nFORM RULES")
    Path(dst).write_text(t)
    print(dst, "HARD RULE" in t, rule4 in t)
