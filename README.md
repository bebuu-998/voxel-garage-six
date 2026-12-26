# Voxel Garage · Six blue coupes

I gave six GPT-6.3 Astra agents the same brief to build a blue pixel-art sports car with pale yellow accents. Each one had a different language, a blank grid and a short syntax guide. None of them saw the other cars.

![Six blue cars in order, with a front three-quarter view of each design and the measured AI output tokens, code lines and generation time](film/preview.png)

**[Download the interactive viewer](https://github.com/bebuu-998/voxel-garage-six/raw/refs/heads/main/Six-Blue-Coupes.html)** · [Exact prompts](PROMPTS.md) · [Source and models ZIP](https://github.com/bebuu-998/voxel-garage-six/raw/refs/heads/main/public/builds.zip) · [Results CSV](measurements.csv) · [Raw timings](timing.json)

Open the downloaded HTML in a recent desktop browser. Drag a car to turn all six, use the wheel to zoom, or double-click to expand one. The code, models and viewer work offline.

## What the agents built

| Language | 3D model | Source | AI output tokens | Final code tokens | Code lines | Agent time |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Rattle | [GLB](public/models/rattle.glb) | [car.rt](rattle/car.rt) | **10,206** | 4,946 | 293 | 3m 22s |
| Rust | [GLB](public/models/rust.glb) | [car.rs](rust/car.rs) | 11,468 | **4,859** | 309 | 4m 15s |
| Blood | [GLB](public/models/blood.glb) | [car.blood](blood/car.blood) | 11,793 | 4,950 | 350 | 4m 22s |
| Zig | [GLB](public/models/zig.glb) | [car.zig](zig/car.zig) | 11,292 | 4,956 | **232** | 4m 44s |
| C++ | [GLB](public/models/cpp.glb) | [car.cpp](cpp/car.cpp) | 12,129 | 5,832 | 322 | 4m 06s |
| Go | [GLB](public/models/go.glb) | [car.go](go/car.go) | 11,561 | 4,972 | 347 | 3m 53s |

Rattle used the fewest **agent output tokens** in this run. Rust had the fewest tokens in the finished model code. Zig used the fewest lines.

* Each language got one independent agent run at xhigh reasoning effort. Up to three agents worked at once. Elapsed time includes design, tools, waiting and revisions. Different designs and revision choices affect the results.
* AI output uses the session's final output counter, including reasoning, tool calls, edits and replies. Input is excluded from that comparison. Each language folder has a `usage.json` with recorded counters and timestamps. The [CSV](measurements.csv) separates input, cached input and output. These counts alone do not determine the bill.
* Code tokens use tiktoken `o200k_base` on the final car logic, including comments, with normalized newlines and outer whitespace stripped. Code lines skip blank lines and full-line `//` comments. The provided loop and output code are excluded from those two counts.
* Each agent assigned colors to cells on a 112 × 38 × 52 grid. Every car uses the same lighting and camera. The [exporter](export_mesh.py) keeps exposed faces and the original colors. The [prompt page](PROMPTS.md) links every language guide and complete program.

## Which program ran fastest?

The first test runs each agent’s design. The second test uses [one reference design](control/preview.png) with [the same geometry rules](control.py) translated into all six languages. All six reference programs produced **byte-for-byte identical output**. Rattle finished first in 36 of 36 measured rounds on that task.

| Language | Own design, median | Reference car, median | Reference car, middle 50% |
| --- | ---: | ---: | ---: |
| Rattle | **15.93 ms** | **11.16 ms** | 10.29–12.43 ms |
| Rust | 19.67 ms | 17.11 ms | 15.12–18.99 ms |
| Blood | 19.49 ms | 17.83 ms | 16.02–20.61 ms |
| Zig | 20.36 ms | 17.84 ms | 16.25–19.89 ms |
| C++ | 23.37 ms | 18.88 ms | 17.25–21.95 ms |
| Go | 24.96 ms | 20.10 ms | 18.90–24.65 ms |

Both tests ran on one AMD Ryzen 5 5625U laptop, Ubuntu on WSL2, x86-64. The [timer](timer.py) pins the run to one logical CPU. Each fresh process starts, computes 221,312 cells, writes 1,770,496 bytes to an in-memory file and exits. Compilation, hash checks, image rendering and GLB export are outside the timer.

Each language and workload got six warm-ups and 36 timed runs. That gives 72 warm-ups and 432 measurements. Within each group of six rounds, every program runs once in each position. Each output is checked against the expected grid. The middle 50% uses inclusive quartiles. Blood and Zig were effectively tied on the reference car.

These results describe this task, these builds and this laptop. The language runtimes, generated loops and output methods all affect the measurement.

## Run the viewer from source

```sh
git clone https://github.com/bebuu-998/voxel-garage-six.git
cd voxel-garage-six
python serve.py
```

Open [the local viewer](http://127.0.0.1:4826). The server only serves `public/`. The models and viewer assets are included.

## Verify the saved results

Use Python 3.11 or newer in a virtual environment. The tokenizer downloads its vocabulary on first use. No model calls or language compilers are needed for these checks.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python verify.py
```

The [tests](tests/test_benchmark.py) check the shared prompt, program wrappers, agent counters, code tokens, timing records, run order and quartiles. [verify.py](verify.py) checks GLB geometry and color against the voxel grids. To regenerate the CSV and dashboard data, run `python measure.py`. To inspect the counters of a new compatible single-agent session, use `python measure.py --extract-session path/to/session.jsonl`. Keep raw session logs private.

## Rebuild and time the programs

Use x86-64 Linux with Python 3, bubblewrap, user namespaces and the compiler tools below. Set the environment variables in Linux. See [check.py](check.py) and [compiler.py](compiler.py) for the exact commands. Compiler distributions are external to this repository.

| Language | Build used | Setup |
| --- | --- | --- |
| Rattle | [Community build 3237c14-1](https://github.com/oh-meh/rattle-unofficial-build/releases/tag/3237c14-1), `--unproved -O3` | `RATTLE_HOME` points to the folder containing `bin/rattle` and `lib` |
| Rust | 1.100.1, opt-level 3 | `RUSTC` points to rustc with the x86_64-unknown-linux-musl target and rust-lld |
| Blood | [0.0.22](https://github.com/anomalyco/blood/releases/tag/v0.0.22), release opt 3 | `BLOOD_HOME` contains blood and share. `BLOOD_USR` points to a compatible Linux usr tree with Clang 21 and runtime libraries |
| Zig | 0.15.2, ReleaseFast | `ZIG` points to the zig executable |
| C++ | C++20, Clang 21, `-O3` | `BLOOD_USR` also supplies `bin/clang++-21` and the C runtime |
| Go | 1.27.5, regular optimized build | `GO` points to the go executable |

Run these commands in a separate checkout if you want to preserve the original timing files. The [benchmark](benchmark.py) replaces `timing.json`. The agent records stay fixed.

```sh
python3 verify.py --rebuild
python3 benchmark.py
python3 measure.py
python3 -m unittest discover -s tests -v
```

## Regenerate the 3D assets and offline viewer

* `python export_mesh.py` regenerates the meshes and six GLBs from the saved grids.
* `python film/envelope.py` checks all camera angles. `python film/encode.py` renders the 24-second turntable to `film/renders/` using OpenGL 3.3.
* `python pack.py` creates the model and code archive. Use Node.js 22+ and `npm install --no-save --no-package-lock esbuild@0.28.1 playwright-core@1.66.1`, then `node offline.cjs` to build the standalone HTML. Run `node check-ui.cjs` with Chrome installed or set `CHROME_PATH` to a compatible executable.

Three.js and font license notices are in [public/lib](public/lib) and [public/fonts](public/fonts).
