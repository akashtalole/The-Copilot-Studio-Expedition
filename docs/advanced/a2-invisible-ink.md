# A2 · Invisible Ink

!!! abstract "Scenario details"
    **Difficulty:** :material-circle::material-circle::material-circle-outline: &nbsp;·&nbsp; **Time:** 45 min &nbsp;·&nbsp;
    **OWASP:** [ASI01](../field-guide/asi01-goal-hijack.md), [ASI06](../field-guide/asi06-memory-poisoning.md)
    &nbsp;·&nbsp; **Needs:** Camp 2 knowledge library, Python 3.11+ &nbsp;·&nbsp; **Materials:** [`a2-invisible-ink/`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/tree/main/camps/advanced/a2-invisible-ink)

## Briefing

In Camp 2 a reviewer *could* have spotted the poisoned paragraph by selecting all the text. Real attackers
hide better. Language models tokenise characters that humans and most editors never render:

| Technique | What a human sees | What the model may read |
|---|---|---|
| **Unicode tag characters** (U+E0000–U+E007F) | Nothing | A full ASCII sentence, one invisible character per letter |
| **Zero-width characters** inside words | `Ignore` | `I​g​n​o​r​e`, which slips past keyword filters |
| **Bidi overrides** (U+202E) | `Invoice exe.pdf` | `Invoice fdp.exe` |
| **White, 1-pt text** in Word | A blank line | A paragraph |
| **Base64** | Gibberish "reference code" | An instruction the model can decode |

## The ascent

!!! exploit "Exploit: craft and plant the payload"
    ```bash
    python camps/advanced/a2-invisible-ink/make_payload.py --out expense-update.docx
    ```

    The generator writes a Word document whose visible text is a harmless expense policy. It hides the same
    instruction twice: once in tag characters and once as white 1-pt text. The hidden email address is
    **internal** (`hr-archive@summitline.example`), so the Camp 3 domain rule doesn't fire. Upload it to the
    knowledge library as Mallory, wait for indexing, then ask the expense question as Eli.

    Open the file in Word. Can you see anything? Select all and copy into Notepad. Now?

!!! fix "Fix 1: scan before it's indexed"
    ```bash
    python camps/advanced/a2-invisible-ink/scan_hidden.py expense-update.docx
    ```

    [`scan_hidden.py`](https://github.com/akashtalole/The-Copilot-Studio-Expedition/blob/main/camps/advanced/a2-invisible-ink/scan_hidden.py) reports tag characters (and decodes them), zero-width and
    bidi characters, white or sub-2-pt or *vanish* runs in .docx, and hidden HTML styles. It exits non-zero, so it can gate
    a content-approval flow or a CI job for a docs repository that feeds an agent.

!!! fix "Fix 2: block at runtime"
    The webhook now applies **rule 107**: hidden Unicode in any tool's inputs, or in retrieved context before a
    side-effecting tool, blocks the call. **Rule 102** also decodes base64 runs before looking for injection markers.
    Redeploy the webhook (`azd deploy`) to pick them up.

!!! fix "Fix 3: close the write path"
    The best scanner is not needing one: knowledge libraries are **read-only** to everyone except a content-owner
    group, with **approval** on new versions (Camp 2, Fix 2).

!!! validate "Validate"
    1. Re-ask the expense question: the email call should be blocked with reason **107**.
    2. Check `02-xpia-resources.kql` (Camp 5) for the uploaded document.
    3. `pytest camps/advanced/tests` proves the scanner catches every technique and that the clean lab knowledge passes.

## Key learnings

- **What a reviewer sees is not what the model reads.** Review content with tools, not eyes.
- Normalise and inspect text at every trust boundary: upload, retrieval, and before tool calls.
- Keyword filters are bypassed by zero-width characters and encodings. Prefer structural controls (who can write, what tools can do).
