# Summarize and shout

A pipeline written as a markdown doc. The first yaml block is the config,
everything else is just notes for humans.

```yaml
name: summarize-and-shout
agents:
  - name: summarizer
    instructions: Summarize the text in one sentence.
    tools: [word_count]
  - name: formatter
    instructions: Rewrite the text in a friendly tone.
    tools: [uppercase]
steps:
  - agent: summarizer
    input: "Words: {{tool:word_count|{input}}}. Text: {input}"
    save_as: summary
  - agent: formatter
    input: "Polish this: {summary}"
```
