# svg2plan

*Transform SVGs into floor plans valid for building energy simulation.*

`svg2plan` is an interactive, command-line tool that converts rasterized floor plans (PDF or image format) into geometrically valid representations — rectangular, hole-free, and overlap-free. The resulting plans are compatible with EnergyPlus and its Airflow Network module. The tool also exports connectivity information to support accurate placement of doors and windows, enabling detailed ventilation analysis.

This module is designed to be paired with [`plan2eplus`](https://github.com/juliet29/plan2eplus), which generates Airflow Network-enabled EnergyPlus models.

---

## Getting Started

### Installation

Clone this repository. The project uses [UV](https://github.com/astral-sh/uv) as its package manager. Run the tests in `/tests` to verify your environment is configured correctly.

### Prepare Your Floor Plan

Mark up your floor plan using rectangular shapes and room name labels, then export an `.svg` file. Tools such as Figma are well-suited for this step. Place the exported file in the `svg_imports` directory.

Each SVG object should include `height`, `width`, `x`, `y`, and `id` attributes. See `/svg_imports` for example files. Note a pixel-length measurement corresponding to a known room dimension (feet and inches supported) — this will be used to rescale the plan to real-world dimensions.

### Initialize

Run the initialization script from the command line. On macOS, make the script executable first:

```bash
chmod +x ./src/svg2plan/cli/scripts/init.sh
```

Then run it with your SVG file as the argument:

```bash
./src/svg2plan/cli/scripts/init.sh <your-svg-file.svg>
```

Dimensional information can be optionally provided to rescale the plan; otherwise, defaults will be used. Run with `--help` for all available options.

The initialization script will:

- Create an output directory at `/outputs3/case_<your-svg-file>`
- Parse the `.svg` file to extract room dimensions and spatial adjacencies
- Iteratively resolve geometric issues (holes and overlaps) — this typically completes in under 10 iterations and takes only seconds. If the process fails due to exceeding the maximum iteration count, consider splitting the plan into sections or using rectangles of more similar sizes.
- Regularize the floor plan boundary to ensure the overall shape is rectangular
- Initialize default door and window assignments
- Prompt you to identify which adjacent room edges correspond to doors and windows. Having the original floor plan open for reference is recommended.

### Assign Doors and Windows

After identifying door and window locations, the following commands are available for further refinement:

```bash
# Iterate on connectivity assignments
uv run svg2plan-cli assign-connectivity <your-svg-file.svg>

# Designate door and window types
uv run svg2plan-cli assign-subsurfaces <your-svg-file.svg>

# Add specific door or window types
uv run svg2plan-cli create-window <your-svg-file.svg>
uv run svg2plan-cli create-door <your-svg-file.svg>
```

> **Note:** These commands are invoked differently from the initialization script. The `init.sh` and `finish.sh` scripts each execute a sequence of commands internally. To view all available commands, run `uv run svg2plan-cli --help`. Append `--help` after any subcommand to see its required arguments.

### Complete Processing

Once all assignments are finalized, run the finish script to assign defaults to any remaining unassigned edges and save the connectivity graph:

```bash
./src/svg2plan/cli/scripts/finish.sh <your-svg-file.svg>
```

Results are saved to `/outputs3/case_<your-svg-file>` and include:

| File | Contents |
|---|---|
| `plan.json` | Corrected floor plan dimensions and room locations |
| `graph.json` | Connectivity graph with door/window assignments |
| `subsurfaces.json` | Door and window properties |
| `config.txt` | Dimensional scaling parameters |
| `*.pkl` | Intermediate processing data |

---

## Output Examples

![Going from marked-up SVG floor plan to EnergyPlus-compliant plan](<figures/red_b1_figs/Closed Gaps.png>)
![Rectangular boundary suitable for use with the Airflow Network](<figures/red_b1_figs/Leveled Sides.png>)
