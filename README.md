# KiCad Codex Agent

Base agent scaffold for generating reviewable KiCad schematics from circuit specifications through an existing MCP server.

## What is included

- `agent.md`: system prompt and workflow for a circuit-design agent.
- `src/kicad_agent/model.py`: typed intermediate representation for components, nets, and connections.
- `.mcp.json`: client configuration for the existing `mcp-kicad-sch-api` server.
- `src/kicad_agent/model.py`: local spec validation and normalization helper.
- `examples/led_resistor.json`: end-to-end example specification.
- `tests/`: dependency-free tests for the model and writer.

This project does not implement an MCP server. It reuses the established [`circuit-synth/mcp-kicad-sch-api`](https://github.com/circuit-synth/mcp-kicad-sch-api) server, which exposes native schematic operations such as creating schematics, searching symbols, placing components, and adding wires. The local model is only a preflight representation for the agent and tests.

## Setup

```bash
cd electro-harness
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pip install -r requirements-mcp.txt
```

The existing server is started over stdio with:

```bash
python -m mcp_kicad_sch_api
```

Codex can register the server directly as a local stdio MCP server:

```bash
codex mcp add kicad-sch-api -- \
  "$PWD/.venv/bin/python" -m mcp_kicad_sch_api
codex mcp list
```

The registration is stored in the user's Codex configuration and is available
to Codex CLI and its IDE integration. This repository does not currently
contain a `.mcp.json` file or a custom agent runner.

## Running with Codex

Start Codex from the repository after registering the server:

```bash
codex -C "$PWD"
```

Then give Codex a request such as:

```text
Read agent.md and examples/led_resistor.json. Use the configured
kicad-sch-api MCP server to create a native KiCad schematic from that
specification. Validate the design first, use real library symbols, save the
schematic in this repository, inspect it afterward, and report the output path
and assumptions.
```

The intended workflow is for Codex to use `agent.md` as its design contract,
use `src/kicad_agent/model.py` for local preflight validation, and use the MCP
server for native KiCad file operations. After generation, open the schematic
in KiCad and run ERC manually.

## Example spec

The agent uses the JSON object in `examples/led_resistor.json` as its planning input, then calls the existing server tools to:

- create the `.kicad_sch` file;
- search and select real KiCad symbols;
- place symbols and add wires/labels;
- read the resulting schematic for review.

The local preflight model rejects duplicate references, unknown symbols, malformed pins, and disconnected endpoints before the agent mutates a schematic. The MCP server remains responsible for native KiCad file manipulation.

## Safety and review boundary

This project generates design artifacts; it does not claim that a circuit is electrically safe, manufacturable, or suitable for a particular voltage/current regime. The agent must ask for missing ratings and state assumptions in the manifest. A human should open the output in KiCad, run ERC, and review footprints, values, power symbols, and net classes before use.

## Alternative server

For projects that need broader schematic and PCB automation, [`ANamelessDrake/kicad-mcp`](https://github.com/ANamelessDrake/kicad-mcp) is a documented alternative. It directly reads/writes KiCad 8 S-expression files and exposes schematic, PCB, library, ERC, and DRC tools, but this scaffold defaults to the narrower schematic API to keep the agent's tool surface focused.

## Development

```bash
python -m unittest discover -s tests -v
python -m compileall -q src
```
