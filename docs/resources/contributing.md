# Contributing

Contributions are welcome: new attack prompts, better fixes, corrections when Copilot Studio changes.

## Run the site locally

```bash
python -m pip install -r requirements-docs.txt
```

```bash
mkdocs serve
```

Open <http://127.0.0.1:8000>. Before opening a pull request, build in strict mode:

```bash
mkdocs build --strict
```

## Run the webhook tests

```bash
python -m pip install -r camps/camp3-tools/threat-detection-webhook/src/requirements.txt pytest
```

```bash
python -m pytest -q camps/camp3-tools/threat-detection-webhook/tests
```

## Writing guidelines

- Every camp follows **build → exploit → fix → validate**. Every exploit needs a matching validation.
- Link each step to the Microsoft Learn page it relies on. Copilot Studio UI changes often; docs links age better than screenshots.
- Mark preview features as preview.
- Paraphrase OWASP text and link to the source (CC BY-SA 4.0).
- Keep all sample data fictitious. Use `*.example` domains.
