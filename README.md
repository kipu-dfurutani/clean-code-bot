# Clean Code Bot

A CLI tool that accepts a "dirty" or undocumented code file and returns an
optimised version following **SOLID principles** with comprehensive technical
documentation.

Powered by LLMs (OpenAI or Groq) with a **Chain of Thought** prompt strategy
that forces the model to *analyse → plan → refactor* step by step.

---

## Features

| Feature | Details |
|---|---|
| **Chain of Thought prompting** | The LLM analyses the code, writes a refactoring plan, then produces the clean version |
| **SOLID enforcement** | Prompt specifically targets SRP, OCP, LSP, ISP, DIP violations |
| **Prompt-injection protection** | Input is validated and sanitised before reaching the LLM |
| **Provider-agnostic** | Works with OpenAI, Groq, or any OpenAI-compatible API |
| **CLI interface** | Built with Click — simple `cleancode refactor <file>` workflow |

---

## Quick Start

### 1. Clone and install

```bash
git clone <your-repo-url>
cd bot

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
pip install -e .
```

### 2. Configure your LLM provider

```bash
cp .env.example .env
# Edit .env and add your API key
```

**Groq (free tier):**

```
LLM_API_KEY=gsk_...
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.3-70b-versatile
```

**OpenAI (pay-as-you-go):**

```
LLM_API_KEY=sk-...
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

### 3. Run

```bash
# Full analysis + refactored code
cleancode refactor examples/before_calculator.py

# Only the refactored source code
cleancode refactor examples/before_calculator.py --code-only

# Save result to a file
cleancode refactor examples/before_calculator.py --code-only -o clean.py

# Validate a file without calling the LLM
cleancode validate examples/before_calculator.py
```

You can also run without installing the entry-point:

```bash
python -m src refactor examples/before_calculator.py
```

---

## Project Structure

```
bot/
├── src/
│   ├── __init__.py
│   ├── __main__.py      # python -m src entry-point
│   ├── cli.py            # Click CLI commands
│   ├── engine.py          # LLM call + response parsing
│   ├── prompts.py         # System/user prompt templates (CoT)
│   └── sanitizer.py       # Input validation & prompt-injection guard
├── examples/
│   ├── before_calculator.py
│   ├── after_calculator.py
│   ├── before_user_service.py
│   └── after_user_service.py
├── .env.example
├── .gitignore
├── requirements.txt
├── setup.py
└── README.md
```

---

## Security: Prompt-Injection Protection

The sanitiser (`src/sanitizer.py`) applies multiple layers of defence:

1. **Size gate** — rejects files larger than 128 KiB.
2. **Encoding check** — only valid UTF-8 text is accepted.
3. **Injection-pattern scan** — blocks common prompt-override phrases like
   *"ignore previous instructions"*, role-reassignment attempts, and LLM
   special-token injections.
4. **Invisible-character stripping** — removes zero-width Unicode characters
   that could be used to smuggle hidden payloads.

You can test this independently:

```bash
cleancode validate suspicious_file.py
```

---

## Examples

The `examples/` folder contains two before/after pairs:

| Before | After | Key improvements |
|---|---|---|
| `before_calculator.py` | `after_calculator.py` | Strategy pattern, proper error handling, docstrings |
| `before_user_service.py` | `after_user_service.py` | Repository pattern, dependency injection, validation layer |

---

## How the Chain of Thought Prompt Works

The system prompt instructs the LLM to follow three explicit steps:

1. **Analysis** — identify SOLID violations, code smells, missing docs.
2. **Refactoring Plan** — state what will change and why.
3. **Refactored Code** — produce the complete, clean source file.

This structured approach produces higher-quality output than a simple
"clean this code" prompt because the model must *reason* before *acting*.

---

## License

MIT
