#!/usr/bin/env python3
"""Build the Rev 8.3 assembled 3D model, preview renders and the print-dummy STL.

Usage (from the repo root):
    python3 scripts/make_assembled_3d.py [--kicad-3d DIR] [--skip-renders]

Steps
  1. scripts/make_xt60pw_model.py (FreeCAD) writes the simplified J1 body.
  2. A temporary copy of hardware/flatliner.kicad_pcb is made in a temp dir and
     3D-model references are added/replaced there (the design file itself is not touched).
  3. kicad-cli exports the assembly as STEP (for the STL) and GLB (for the renders).
  4. FreeCAD raises the exported board body from the 1.51 mm laminate to the full
     1.60 mm PCB thickness (top-face extrusion, holes kept), fuses all component
     solids into it and meshes the result. The STL is moved so the board corner is
     at (0, 0, 0) with the bottom at Z = 0.
  5. VTK renders the GLB (green mask, white silk, yellow J1) and the STL.
  6. trimesh checks: watertight, body count, volume, bounding box, hole positions
     and sizes against the KiCad drills.

Needs: kicad-cli 9, freecadcmd, and Python with trimesh, vtk, numpy, Pillow.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'hardware', 'flatliner.kicad_pcb')
MODELS = os.path.join(ROOT, 'mechanical', 'models')
MECH = os.path.join(ROOT, 'mechanical')
RENDERS = os.path.join(ROOT, 'renders')
BOARD_T = 1.60

M = '${KICAD9_3DMODEL_DIR}/'
LIB = MODELS.replace(os.sep, '/') + '/'

# footprint library id -> (model path, offset z, scale z, rotate z)
ASSIGN = {
    'Capacitor_SMD:C_0603_1608Metric': (LIB + 'Capacitor_SMD.3dshapes/C_0603_1608Metric.step', 0, 1, 0),
    'Capacitor_SMD:C_0805_2012Metric': (LIB + 'Capacitor_SMD.3dshapes/C_0805_2012Metric.step', 0, 1, 0),
    'Capacitor_SMD:C_1206_3216Metric': (LIB + 'Capacitor_SMD.3dshapes/C_1206_3216Metric.step', 0, 1, 0),
    'Capacitor_SMD:CP_Elec_6.3x7.7': (LIB + 'Capacitor_SMD.3dshapes/CP_Elec_6.3x7.7.step', 0, 1, 0),
    'Resistor_SMD:R_0603_1608Metric': (LIB + 'Resistor_SMD.3dshapes/R_0603_1608Metric.step', 0, 1, 0),
    'Resistor_SMD:R_1206_3216Metric': (LIB + 'Resistor_SMD.3dshapes/R_1206_3216Metric.step', 0, 1, 0),
    'Inductor_SMD:L_Sunlord_SWPA5040S': (LIB + 'Inductor_SMD.3dshapes/L_Sunlord_SWPA5040S.step', 0, 1, 0),
    'ltc4368:L_Abracon_ASPI-0630LR': (LIB + 'EasyEDA/IND-SMD_L7.1-W6.6_SLO0630H.step', 0, 1, 0),
    'Package_TO_SOT_SMD:SOT-23': (LIB + 'Package_TO_SOT_SMD.3dshapes/SOT-23.step', 0, 1, 0),
    'Diode_SMD:D_SOD-323': (LIB + 'Diode_SMD.3dshapes/D_SOD-323.step', 0, 1, 0),
    'Package_TO_SOT_SMD:SOT-23-6': (LIB + 'Package_TO_SOT_SMD.3dshapes/SOT-23-6.step', 0, 1, 0),
    'ltc4368:MSOP-10_3x3mm_P0.5mm_MaskWeb': (LIB + 'Package_SO.3dshapes/MSOP-10_3x3mm_P0.5mm.step', 0, 1, 0),
    # D_SMA body 2.22 mm -> 2.29 mm (SMAJ18A datasheet D max)
    'Diode_SMD:D_SMA': (LIB + 'Diode_SMD.3dshapes/D_SMA.step', 0, 2.29 / 2.22, 0),
    # D_SMB body 2.15 mm -> 2.61 mm (SMBJ datasheet D max)
    'Diode_SMD:D_SMB': (LIB + 'Diode_SMD.3dshapes/D_SMB.step', 0, 2.61 / 2.15, 0),
    # PDFN5x6 model: Z -0.264..0.706; scale/offset put the body on the board at 1.10 mm tall
    # (APG095N01G datasheet A = 1.03..1.17 mm). Model is turned 90 deg to match the footprint.
    'Package_SO:PowerPAK_SO-8_Single': (LIB + 'EasyEDA/PDFN-8_L5.8-W4.9-P1.27-LS6.1-BL.step', 0.2948453608, 1.134020619, 90),
    'ltc4368:TI_WSON-12_DRR_3x3mm': (LIB + 'EasyEDA/WSON-12_L3.0-W3.0-P0.50-TL-EP-2.step', 0, 1, 0),
    # SOT-23-5 model 1.55 mm -> 1.25 mm (TLV757P DYD "1.25 mm max height")
    'ltc4368:TI_SOT-23-5_DYD_EP': (LIB + 'Package_TO_SOT_SMD.3dshapes/SOT-23-5.step', 0, 1.25 / 1.55, 0),
    'ltc4368:AMASS_XT60PW-M_XT30PW-M_Combo_Horizontal': (LIB + 'generated/AMASS_XT60PW-M_Horizontal_simplified.step', 0, 1, 0),
    # not fitted / no body: J3 header (DNP), test pads, solder jumpers, mounting holes
    'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical': None,
    'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical': None,
    # silkscreen-only logo footprint, no 3D body
    'ltc4368:Flatliner_Logo': None,
}


def log(*a):
    print(*a, flush=True)


def run(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        sys.stderr.write(r.stdout + r.stderr)
        raise SystemExit('failed: ' + ' '.join(cmd))
    return r.stdout


def model_block(path, oz, sz, rz, indent='\t\t'):
    i = indent
    return (f'{i}(model "{path}"\n{i}\t(offset\n{i}\t\t(xyz 0 0 {oz:.10g})\n{i}\t)\n'
            f'{i}\t(scale\n{i}\t\t(xyz 1 1 {sz:.10g})\n{i}\t)\n'
            f'{i}\t(rotate\n{i}\t\t(xyz 0 0 {rz})\n{i}\t)\n{i})\n')


def split_footprints(text):
    starts = [m.start() for m in re.finditer(r'\n\t\(footprint "', text)]
    return starts


def assign_models(text):
    starts = split_footprints(text)
    out = [text[:starts[0]]]
    report = {}
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(text)
        chunk = text[s:e]
        # the footprint ends where parenthesis depth returns to zero
        depth = 0
        end = None
        in_str = False
        for idx, ch in enumerate(chunk):
            if ch == '"' and chunk[idx - 1] != '\\':
                in_str = not in_str
            if in_str:
                continue
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0:
                    end = idx + 1
                    break
        fp, rest = chunk[:end], chunk[end:]
        lib = re.match(r'\n\t\(footprint "([^"]+)"', fp).group(1)
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp).group(1)
        fp2 = re.sub(r'\n\t\t\(model "[^"]*".*?\n\t\t\)', '', fp, flags=re.S)
        if lib in ASSIGN:
            a = ASSIGN[lib]
        elif lib.startswith(('TestPoint:', 'ltc4368:TestPoint', 'Jumper:', 'MountingHole:')) or 'MountingSlot' in lib:
            a = None
        else:
            raise SystemExit(f'no model rule for {lib} ({ref})')
        if a is not None:
            close = fp2.rfind(')')
            fp2 = fp2[:close].rstrip() + '\n' + model_block(*a) + '\t)'
            report[ref] = a[0].replace(LIB, 'mechanical/models/')
        else:
            report[ref] = None
        out.append(fp2 + rest)
    return ''.join(out), report


FREECAD_FUSE = r'''
import Part, MeshPart, json
from FreeCAD import Vector
cfg = json.load(open(%r))
board = Part.Shape(); board.read(cfg['board'])
asm = Part.Shape(); asm.read(cfg['asm'])
ztop = board.BoundBox.ZMax
tops = [f for f in board.Faces if f.Surface.TypeId == 'Part::GeomPlane' and abs(f.CenterOfMass.z - ztop) < 1e-4 and f.normalAt(0, 0).z > 0.99]
b2 = board.fuse([f.extrude(Vector(0, 0, cfg['thickness'] - ztop)) for f in tops]).removeSplitter()
comps = [s for s in asm.Solids if s.BoundBox.XLength < 70]
fused = b2.multiFuse(comps).removeSplitter()
print('FUSED solids', len(fused.Solids), 'valid', fused.isValid())
fused.exportStep(cfg['step'])
m = MeshPart.meshFromShape(Shape=fused, LinearDeflection=0.02, AngularDeflection=0.25, Relative=False)
m.write(cfg['stl'])
print('MESH facets', m.CountFacets, 'solid', m.isSolid())
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kicad-3d', default=os.environ.get('KICAD9_3DMODEL_DIR', '/tmp/k3d'))
    ap.add_argument('--skip-renders', action='store_true')
    args = ap.parse_args()
    env = dict(os.environ, KICAD9_3DMODEL_DIR=args.kicad_3d)
    os.makedirs(MECH, exist_ok=True)
    os.makedirs(RENDERS, exist_ok=True)

    run(['freecadcmd', os.path.join(ROOT, 'scripts', 'make_xt60pw_model.py')])

    tmp = tempfile.mkdtemp(prefix='assembled3d_')
    try:
        text = open(PCB).read()
        new, report = assign_models(text)
        proj = os.path.join(tmp, 'assembled.kicad_pcb')
        open(proj, 'w').write(new)
        shutil.copy(os.path.join(ROOT, 'hardware', 'flatliner.kicad_pro'), os.path.join(tmp, 'assembled.kicad_pro'))
        # footprint libraries used by the board
        for f in ('fp-lib-table',):
            src = os.path.join(ROOT, 'hardware', f)
            if os.path.exists(src):
                shutil.copy(src, tmp)
        if os.path.isdir(os.path.join(ROOT, 'hardware', 'ltc4368.pretty')):
            shutil.copytree(os.path.join(ROOT, 'hardware', 'ltc4368.pretty'), os.path.join(tmp, 'ltc4368.pretty'))
        fitted = sorted(r for r, v in report.items() if v)
        log('bodies assigned:', len(fitted))
        json.dump(report, open(os.path.join(MECH, 'assembled_model_assignment.json'), 'w'), indent=1, sort_keys=True)

        asm_step = os.path.join(tmp, 'asm.step')
        board_step = os.path.join(tmp, 'board.step')
        run(['kicad-cli', 'pcb', 'export', 'step', '--subst-models', '--force', '-o', asm_step, proj], env)
        run(['kicad-cli', 'pcb', 'export', 'step', '--subst-models', '--board-only', '--force', '-o', board_step, proj], env)
        glb = os.path.join(tmp, 'asm.glb')
        run(['kicad-cli', 'pcb', 'export', 'glb', '--subst-models', '--include-silkscreen', '--include-soldermask',
             '--include-pads', '--force', '-o', glb, proj], env)
        # KiCad's GLB export can drop a body without a warning: add it back and check every fitted part
        log(run([sys.executable, os.path.join(ROOT, 'scripts', 'complete_glb.py'), glb, proj,
                 os.path.join(MECH, 'assembled_model_assignment.json'), ROOT], env).strip())
        # assembly STEP with separate bodies (board + one body per part), for CAD viewing
        shutil.copy(asm_step, os.path.join(MECH, 'rev8.3_assembled.step'))

        fused_step = os.path.join(tmp, 'fused.step')
        fused_stl = os.path.join(tmp, 'fused.stl')
        cfg = dict(board=board_step, asm=asm_step, step=fused_step, stl=fused_stl, thickness=BOARD_T)
        script = os.path.join(tmp, 'fuse.py')
        open(script, 'w').write(FREECAD_FUSE % os.path.join(tmp, 'cfg.json'))
        json.dump(cfg, open(os.path.join(tmp, 'cfg.json'), 'w'))
        log(run(['freecadcmd', script]).strip().splitlines()[-2:])
        shutil.copy(fused_step, os.path.join(MECH, 'rev8.3_assembled_fused.step'))

        import trimesh
        mesh = trimesh.load(fused_stl)
        mesh.apply_translation(-mesh.bounds[0])
        stl_path = os.path.join(MECH, 'rev8.3_assembled_dummy.stl')
        mesh.export(stl_path)

        if not args.skip_renders:
            rr = os.path.join(ROOT, 'scripts', 'render_assembled_3d.py')
            for view, name in (('iso', 'assembled-iso.png'), ('iso_conn', 'assembled-iso-connector.png'), ('top', 'assembled-top.png')):
                run([sys.executable, rr, 'glb', glb, os.path.join(RENDERS, name), view])
            for view, name in (('iso', 'stl-dummy-iso.png'), ('iso_conn', 'stl-dummy-iso-connector.png'), ('bottom', 'stl-dummy-bottom.png')):
                run([sys.executable, rr, 'stl', stl_path, os.path.join(RENDERS, name), view])
        run([sys.executable, os.path.join(ROOT, 'scripts', 'check_assembled_stl.py'), stl_path, PCB])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
