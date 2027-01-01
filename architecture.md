# Architecture

This page explains how pipekit is put together and what happens during a run.

## Components

| Component | File | Job |
|---|---|---|
| CLI | `cli.py` | Parses arguments, loads the config, picks an LLM backend, prints the result |
| Config loader | `config.py` | Reads a `.json`, `.yaml`/`.yml` or `.md` file and turns it into `AgentSpec`, `StepSpec` and `PipelineConfig`; raises `ConfigError` when something is off |
| Pipeline runner | `pipeline.py` | Walks the steps in order, fills in variables, keeps a trace, returns a `RunResult` |
| Agent | `agent.py` | Wraps one agent spec: builds the prompt, resolves inline tool calls, asks the LLM |
| LLM backends | `llm.py` | `MockLLM` (offline) and `OpenAICompatLLM` (any OpenAI style API) behind the `LLMBackend` protocol |
| Tool registry | `registry.py` | Holds named tools, registered with a decorator; raises `ToolError` for unknown tools or bad input |
| Built-in tools | `tools/builtin.py` | `calculator` (safe math, no eval), `word_count`, `uppercase` |
| Errors | `errors.py` | `PipekitError` plus `ConfigError` and `ToolError` |

## Big picture

```
  pipeline file ---> [ Config loader ] ---> PipelineConfig
  (.json/.yaml/.md)                            |
   CLI (--input) ---------------------------> [ Pipeline runner ]
                                               |
                       for each step, in order |
                                               v
                                         [ Agent ]
                                          |      |
                          inline tool call|      | prompt
                                          v      v
                                 [ Tool registry ]  [ LLM backend ]
                                          |            (mock or API)
                                          v
                                   built-in / plugin tools
                                               |
                                               v
                          step output -> variables -> next step
                                               |
                                               v
                                         RunResult + trace -> CLI prints it
```

## Config formats

The loader picks a parser from the file extension:

| Extension | How it is read |
|---|---|
| `.json` | plain JSON |
| `.yaml`, `.yml` | YAML (PyYAML, `safe_load`) |
| `.md` | YAML front matter if the file starts with `---`, otherwise the first fenced `yaml` or `json` block |

All formats end up as the same dict and go through the same validation, so they give identical configs. Any other extension is a `ConfigError`.

## A run, step by step

Using `examples/summarize.yaml` (or the `.json` / `.md` twin) as the example:

1. **Start.** `pipekit run examples/summarize.yaml --input "some text"` calls `main()` in `cli.py`.
2. **Load config.** `load_config` reads the file, parses it by extension and validates it. Unknown agents or missing fields stop the run with a `ConfigError`.
3. **Pick a backend.** The CLI uses `MockLLM` with `--mock`, or `OpenAICompatLLM` with API settings from the environment (see `.env.example`).
4. **Seed variables.** The runner starts with `input` set to the text from the command line.
5. **Step 1 (`summarizer`).**
   - The step's input template is rendered, replacing `{input}` and similar variables.
   - The agent resolves inline tool calls like `{{tool:word_count|...}}` through the registry and swaps in the results.
   - The agent sends its instructions plus the prompt to the LLM and gets a reply.
   - The reply is saved under `save_as` (here `summary`) and also becomes `{previous}`.
6. **Step 2 (`formatter`).** Same loop. Its template uses `{summary}` from step 1.
7. **Finish.** The runner returns a `RunResult` with the final output and a trace of every step. The CLI prints the final output.

## Variables

- `{input}` is the original input.
- `{previous}` is the output of the step before.
- `{name}` is any earlier step's `save_as` name.

Substitution is done with a small regex, not `str.format`, so stray braces in text won't break it.

## Extending it

- **New tool:** write a function and register it with the registry decorator, then list its name in an agent's `tools`.
- **New backend:** any class with the `LLMBackend` method works.
- **New pipeline:** just a new `.json`, `.yaml` or `.md` file with agents and steps.

## Errors

Everything inherits from `PipekitError`, so the CLI catches one type, prints a short message and exits non-zero.
