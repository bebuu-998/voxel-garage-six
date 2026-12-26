# The exact prompts

Each of the six agents started with a fresh context. Only the folder in the dispatch message changed. The [design brief](brief.txt) is the identical beginning of every GUIDE.txt. Each guide then adds syntax notes, a small example and the command for that language.

| Agent | Complete prompt and language guide | Submitted car | Full program |
| --- | --- | --- | --- |
| Rattle | [Guide](rattle/GUIDE.txt) | [car.rt](rattle/car.rt) | [main.rt](rattle/main.rt) |
| Rust | [Guide](rust/GUIDE.txt) | [car.rs](rust/car.rs) | [main.rs](rust/main.rs) |
| Blood | [Guide](blood/GUIDE.txt) | [car.blood](blood/car.blood) | [main.blood](blood/main.blood) |
| Zig | [Guide](zig/GUIDE.txt) | [car.zig](zig/car.zig) | [main.zig](zig/main.zig) |
| C++ | [Guide](cpp/GUIDE.txt) | [car.cpp](cpp/car.cpp) | [main.cpp](cpp/main.cpp) |
| Go | [Guide](go/GUIDE.txt) | [car.go](go/car.go) | [main.go](go/main.go) |

## Message sent to each agent

Replace `<folder>` with `rattle`, `rust`, `blood`, `zig`, `cpp` or `go`.

```text
Read car-six/<folder>/GUIDE.txt from the workspace root. Follow the design brief and language guide exactly, work independently only within that folder, and complete the car including the prescribed checks. Use only that guide as your creative input. Do not delegate. Finish with one short sentence.
```

## Repeat the design challenge

Run `python fresh_run.py ../new-round`. This creates `../new-round/car-six` with empty model bodies, the original guides, the three extra wrapper templates and the preview harness. Open `../new-round` as the agents’ workspace. The guide paths are relative to this location. Give each agent a fresh context and its own folder. The original runs used GPT-6.3 Astra at xhigh effort. The first three started together, followed by Zig, C++ and Go as slots became free.

Each agent could inspect up to three successful previews, with two extra repairs for errors. The harness draws four views of the agent’s own grid. See the [compiler requirements](README.md#rebuild-and-time-the-programs) before attempting a fresh run. Different generations can produce different designs.

The [fixed comparison model](control.py) was generated separately for a speed test. It was never an example in the prompt.
