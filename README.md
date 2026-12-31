# pipekit

pipekit runs small teams of AI agents. You write the agents and the steps in a JSON file. pipekit runs the steps one after another and hands each answer to the next step.

It has no outside packages. You only need Python 3.10 or newer.

## How it fits together

    pipeline.json                      pipekit run
         |                                  |
         v                                  v
    +-----------+   valid config   +----------------+
    |  config   |----------------->|    pipeline    |
    | load and  |                  | runs the steps |
    |   check   |                  |  in order      |
    +-----------+                  +-------+--------+
                                           |
                          step input       |       answer
                                           v
                                   +----------------+
                                   |     agent      |
                                   | instructions   |
                                   | and its tools  |
                                   +---+--------+---+
                              prompt   |        |   tool call
                                       v        v
                        +--------------+      +--------------+
                        | model client |      |   registry   |
                        | mock or real |      | built in and |
                        |     API      |      | your plugins |
                        +--------------+      +--------------+

    The answer of each step goes to the next step.
    The answer of the last step is printed, with an optional trace.

## Install

    pip install -e ".[dev]"

## Try it

The example below uses a fake model, so you do not need an account or a key.

    pipekit run examples/summarize.json --input "some text" --mock

To see the tools you can use:

    pipekit tools

To talk to a real model, copy `.env.example`, set `PIPEKIT_API_KEY`, and run the same command without `--mock`. Any OpenAI compatible API works.

## How a pipeline file looks

A file has a name, a list of agents and a list of steps.

An agent has a name, some instructions and the tools it may use.

A step says which agent runs and what text it gets. In that text you can write `{input}` for what you passed in, `{previous}` for the last answer, or the name of anything you saved with `save_as`.

To call a tool inside a prompt, write `{{tool:name|argument}}`.

## Add your own tool

A tool is a plain function that takes text and gives back text.

    from pipekit.registry import default_registry

    @default_registry.register("shout")
    def shout(text: str) -> str:
        return text.upper() + "!"

Save it in a module and load it with `pipekit run my_pipeline.json --plugin my_module`.

## Tests

    pytest

## License

MIT. See the LICENSE file.
