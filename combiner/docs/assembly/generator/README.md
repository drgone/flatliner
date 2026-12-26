# COMBINER assembly sheet generator

Rebuilds the illustrated assembly sheet in `docs/assembly/`:

- `page1.png/.svg`: step 0 parts, step 1 the three power-wire runs
- `page2.png/.svg`: step 2 INH wires, step 3 jumper panels for modes A, B and C
- `page3.png/.svg`: step 4 the 6-pack stack, step 5 hot-swap
- `page4.png/.svg`: step 6 logic sequence per mode, and the 6-pack A1 to B3 order
- `combiner-assembly.png/.svg`: all four pages stacked (2400 x 14127)

## Rebuild

From the repository root:

```sh
pip install cairosvg          # once; needs the cairo library
python3 flatliner-or-combiner/docs/assembly/generator/build_all.py
```

`python3` must be able to `import pcbnew` (KiCad 9's Python module). All paths are relative to this folder, so it works from any checkout location. The script writes the SVGs and PNGs into `docs/assembly/`, overwriting the committed ones.

## Files

- `build_all.py`: runs the page scripts, writes the page SVGs, stacks them, renders the PNGs.
- `geom_part.py`: reads pad, hole and jumper positions from `src/` and draws the COMBINER and Flatliner outlines.
- `sheet_part.py`, `sheet.py`: drawing helpers and the wiring panels.
- `pages.py`: pages 1 to 3. `logic.py`: page 4.
- `src/`: read-only copies of the KiCad files the geometry comes from (`flatliner-or-combiner.kicad_pcb`, `flatliner-or-combiner.kicad_sch`, `flatliner.kicad_pcb`).

## Board geometry this sheet assumes

The sheet is drawn from the current 94.0 x 88.0 mm COMBINER layout (the main `flatliner-or-combiner.kicad_pcb`), including the 4x M3 corner holes, the strap/zip-tie slots, the single Eaton `PHV-5R4H505-R` supercap (`C10`), the `U14`/`U13` 3.3 V hold-up, the `IN1`-`IN3` input LEDs and `JP7`, the U12 TPS259470ARPWR eFuse and the D14/D15 TVS clamps. `src/` holds a copy of that board and schematic.

If the layout changes, copy the current `.kicad_pcb` and schematic over `src/flatliner-or-combiner.kicad_pcb` and `src/flatliner-or-combiner.kicad_sch`, update the hardcoded board constants in `geom_part.py` and `sheet.py` (outline `C_W, C_H = 94.0, 88.0`, silk box positions, jumper close-up coordinates, label anchor positions; the strap slots and the `C10` body outline are read from the board file), then rerun the command above and check each page.
