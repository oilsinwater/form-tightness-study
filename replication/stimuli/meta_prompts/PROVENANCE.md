# Replication meta-prompts — provenance

Tight meta-prompts are the parent's files with variants A and B removed and D, E added. Variant C text is byte-identical to the parent's. Loose meta-prompts are not copied: the replication generator reads the parent files directly, pinned by hash.

| file | sha256 |
|---|---|
| parent `stimuli/meta_prompts/loose_verse.txt` | `4f87f258f772709871ca54d21881c9a392b1aada6bd203f3e0e74ac6ef4e30f5` |
| parent `stimuli/meta_prompts/loose_prose.txt` | `e3c8f2e88f7244f0971c5d57ccbe6e7fabb065aaa38a82027cd23a6d919990cc` |
| parent `stimuli/meta_prompts/tight_verse.txt` | `5874acb7fab43124cf7e891bcb32a2a153fe86572eaf4692ed84cbe30e009d63` |
| parent `stimuli/meta_prompts/tight_prose.txt` | `e0c3aeda01b51e1af8cff372bf8c2209db6099d84a9b9eaca2961a6bca146b2a` |
| parent `stimuli/meta_prompts/user_template.txt` | `acfbdbfd3c319b76daeff86d10f4f322722b3ed0e0c6dc02eeb2598c340acb2f` |
| `replication/stimuli/meta_prompts/tight_prose_r1.txt` | `0539677e470b8e32578c9456fa18a48fe1a2ffe147fc1b605b0f95d9e353079a` (draft; re-hashed at freeze) |
| `replication/stimuli/meta_prompts/tight_verse_r1.txt` | `29ab57028b664c5d2ab35f4dde15e1b9d075610d2c0cc92b35153486dd868a1c` (draft; re-hashed at freeze) |
