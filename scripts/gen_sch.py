#!/usr/bin/env python3
"""Generate clean KiCad 9 project & schematic for Flatliner, the LTC4368-1 1S-4S LiPo cutoff board (Rev 8.4).
2-layer 1oz FR4, one-sided Top SMD (+ J1 THT XT60PW-M), 74 x 35.8 mm.
- 5V / 5A continuous: TI LMR51450SDRRR (1MHz, 3.3uH SLO0630H3R3MTT Isat=12A)
- 12V / 9V @ 1A: TI LMR54410DBVR (1.1MHz, 10uH SWPA5040S100MT Isat=2.9A)
- 3.3V switching buck fed from protected /VOUT: TI LMR54410DBVR (U4, 1.1MHz, 10uH L3), replaces the 6V rail and the TLV75733 LDO
- Protection: LTC4368IMS-1#PBF + 2x APG095N01G (100V 9.5mOhm) + 8mOhm 1W shunt (6.25A nom OC)
- 100% JLCPCB Basic passives (all 21 passive BOM lines = $0 extended feeder fee).
"""
import json, os, uuid

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hardware")
os.makedirs(OUT_DIR, exist_ok=True)

def uid(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"ltc4368-4s-xt60.rev8.{seed}"))

# 1. Generate .kicad_pro (2-layer 1oz rules: 0.15mm track/clearance, 0.05mm mask clearance, 0.08mm mask web)
pro = {
  "board": {
    "3dviewports": [],
    "design_settings": {
      "defaults": {
        "board_outline_line_width": 0.1,
        "copper_line_width": 0.25,
        "copper_text_italic": False,
        "copper_text_size_h": 1.5,
        "copper_text_size_v": 1.5,
        "copper_text_thickness": 0.3,
        "copper_text_upright": False,
        "courtyard_line_width": 0.05,
        "dimension_precision": 4,
        "dimension_units": 3,
        "dimensions": {
          "arrow_length": 1270000,
          "extension_offset": 500000,
          "keep_text_aligned": True,
          "suppress_zeroes": False,
          "text_position": 0,
          "units_format": 1
        },
        "fab_line_width": 0.1,
        "fab_text_italic": False,
        "fab_text_size_h": 1.0,
        "fab_text_size_v": 1.0,
        "fab_text_thickness": 0.15,
        "fab_text_upright": False,
        "other_line_width": 0.1,
        "other_text_italic": False,
        "other_text_size_h": 1.0,
        "other_text_size_v": 1.0,
        "other_text_thickness": 0.15,
        "other_text_upright": False,
        "pads": {"drill": 0.762, "height": 1.524, "width": 1.524},
        "silk_line_width": 0.15,
        "silk_text_italic": False,
        "silk_text_size_h": 1.0,
        "silk_text_size_v": 1.0,
        "silk_text_thickness": 0.15,
        "silk_text_upright": False,
        "zones": {"min_clearance": 0.25}
      },
      "drc_exclusions": [],
      "rules": {
        "min_clearance": 0.15,
        "min_connection": 0.0,
        "min_copper_edge_clearance": 0.3,
        "min_hole_clearance": 0.25,
        "min_hole_to_hole": 0.25,
        "min_microvia_diameter": 0.2,
        "min_microvia_drill": 0.1,
        "min_resolved_spokes": 1,
        "min_silk_clearance": 0.15,
        "min_text_height": 0.8,
        "min_text_thickness": 0.1,
        "min_through_hole_diameter": 0.3,
        "min_track_width": 0.15,
        "min_via_annular_width": 0.15,
        "min_via_diameter": 0.6,
        "solder_mask_clearance": 0.05,
        "solder_mask_min_width": 0.08
      }
    },
    "layer_presets": [],
    "viewports": []
  },
  "meta": {"filename": "flatliner.kicad_pro", "version": 3},
  "net_settings": {
    "classes": [{
      "bus_width": 12, "clearance": 0.15, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
      "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1,
      "name": "Default", "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
      "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3, "wire_width": 6
    }],
    "meta": {"version": 4},
    "net_colors": None,
    "netclass_assignments": None,
    "netclass_patterns": []
  },
  "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
  "schematic": {
    "annotate_start_num": 0,
    "drawing": {
      "dashed_lines_dash_length_ratio": 12.0, "dashed_lines_gap_length_ratio": 3.0,
      "default_line_thickness": 6.0, "default_text_size": 50.0, "field_names": [],
      "intersheets_ref_own_page": False, "intersheets_ref_prefix": "",
      "intersheets_ref_short": False, "intersheets_ref_show": False,
      "intersheets_ref_suffix": "", "junction_size_choice": 3,
      "label_size_ratio": 0.375, "operating_point_overlay_i_precision": 3,
      "operating_point_overlay_i_range": "~A", "operating_point_overlay_v_precision": 3,
      "operating_point_overlay_v_range": "~V", "overbar_offset_ratio": 1.23,
      "pin_symbol_size": 25.0, "text_offset_ratio": 0.15
    },
    "legacy_lib_dir": "", "legacy_lib_list": [], "meta": {"version": 1},
    "net_format_name": "", "page_layout_descr_file": "", "plot_directory": "",
    "spice_current_sheet_as_root": False, "spice_external_command": "spice \"%I\"",
    "spice_model_current_sheet_as_root": True, "spice_save_all_currents": False,
    "spice_save_all_dissipations": False, "spice_save_all_voltages": False,
    "subpart_first_id": 65, "subpart_id_separator": 0
  },
  "sheets": [[uid("root_sheet"), "Root"]],
  "text_variables": {}
}

with open(os.path.join(OUT_DIR, "flatliner.kicad_pro"), "w") as f:
    json.dump(pro, f, indent=2)

# 2. Build KiCad 9 schematic (A2 sheet)
LIB_SYMBOLS = """	(lib_symbols
		(symbol "power:GND"
			(power)
			(pin_numbers (hide yes))
			(pin_names (offset 0) (hide yes))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "#PWR" (at 0 -6.35 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Value" "GND" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "GND_0_1"
				(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))
			)
			(symbol "GND_1_1"
				(pin power_in line (at 0 0 270) (length 0) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "power:PWR_FLAG"
			(power)
			(pin_numbers (hide yes))
			(pin_names (offset 0) (hide yes))
			(exclude_from_sim no) (in_bom no) (on_board no)
			(property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "PWR_FLAG_0_0"
				(pin power_out line (at 0 0 90) (length 0) (name "pwr" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
			)
			(symbol "PWR_FLAG_0_1"
				(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))
			)
		)
		(symbol "Device:R"
			(pin_numbers (hide yes)) (pin_names (offset 0))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "R" (at 2.032 0 90) (effects (font (size 1.27 1.27))))
			(property "Value" "R" (at 0 0 90) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at -1.778 0 90) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "R_0_1" (rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none))))
			(symbol "R_1_1"
				(pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Device:C"
			(pin_numbers (hide yes)) (pin_names (offset 0.254))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "C" (at 0.635 2.54 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Value" "C" (at 0.635 -2.54 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Footprint" "" (at 0.9652 -3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "C_0_1"
				(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))
				(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))
			)
			(symbol "C_1_1"
				(pin passive line (at 0 3.81 270) (length 2.794) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 0 -3.81 90) (length 2.794) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Device:C_Polarized"
			(pin_numbers (hide yes)) (pin_names (offset 0.254))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "C" (at 0.635 2.54 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Value" "C_Polarized" (at 0.635 -2.54 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Footprint" "" (at 0.9652 -3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "C_Polarized_0_1"
				(rectangle (start -2.032 0.762) (end 2.032 1.27) (stroke (width 0.254) (type default)) (fill (type none)))
				(rectangle (start -2.032 -1.27) (end 2.032 -0.762) (stroke (width 0.254) (type default)) (fill (type outline)))
				(text "+" (at -2.54 2.032 0) (effects (font (size 1.27 1.27))))
			)
			(symbol "C_Polarized_1_1"
				(pin passive line (at 0 3.81 270) (length 2.794) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 0 -3.81 90) (length 2.794) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Device:L"
			(pin_numbers (hide yes)) (pin_names (offset 1.016) (hide yes))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "L" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "L" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "L_0_1"
				(arc (start -3.81 0) (mid -2.8575 0.9525) (end -1.905 0) (stroke (width 0.254) (type default)) (fill (type none)))
				(arc (start -1.905 0) (mid -0.9525 0.9525) (end 0 0) (stroke (width 0.254) (type default)) (fill (type none)))
				(arc (start 0 0) (mid 0.9525 0.9525) (end 1.905 0) (stroke (width 0.254) (type default)) (fill (type none)))
				(arc (start 1.905 0) (mid 2.8575 0.9525) (end 3.81 0) (stroke (width 0.254) (type default)) (fill (type none)))
			)
			(symbol "L_1_1"
				(pin passive line (at -5.08 0 0) (length 1.27) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 5.08 0 180) (length 1.27) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Device:D_TVS"
			(pin_numbers (hide yes)) (pin_names (offset 1.016) (hide yes))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "D" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Value" "SMBJ26CA" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Footprint" "Diode_SMD:D_SMB" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "D_TVS_0_1"
				(polyline (pts (xy -1.27 2.54) (xy 1.27 2.54) (xy 0 0) (xy -1.27 2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
				(polyline (pts (xy -1.27 -2.54) (xy 1.27 -2.54) (xy 0 0) (xy -1.27 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
				(polyline (pts (xy -1.524 0.508) (xy -1.27 0) (xy 1.27 0) (xy 1.524 -0.508)) (stroke (width 0.254) (type default)) (fill (type none)))
			)
			(symbol "D_TVS_1_1"
				(pin passive line (at 0 3.81 270) (length 1.27) (name "A1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 0 -3.81 90) (length 1.27) (name "A2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Local:D_TVS_Uni"
			(pin_numbers (hide yes)) (pin_names (offset 1.016) (hide yes))
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "D" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Value" "SMAJ18A" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
			(property "Footprint" "Diode_SMD:D_SMA" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "D_TVS_Uni_0_1"
				(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
				(polyline (pts (xy -1.524 1.778) (xy -1.27 1.27) (xy 1.27 1.27) (xy 1.524 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))
			)
			(symbol "D_TVS_Uni_1_1"
				(pin passive line (at 0 3.81 270) (length 2.54) (name "K" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 0 -3.81 90) (length 2.54) (name "A" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Connector_Generic:Conn_01x02"
			(exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "J" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
			(property "Value" "Conn_01x02" (at 0 -5.08 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "Conn_01x02_0_1" (rectangle (start -1.27 2.54) (end 1.27 -2.54) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "Conn_01x02_1_1"
				(pin passive line (at -3.81 1.27 0) (length 2.54) (name "-" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at -3.81 -1.27 0) (length 2.54) (name "+" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Connector_Generic:Conn_01x04"
			(exclude_from_sim no) (in_bom no) (on_board yes)
			(property "Reference" "J" (at 0 5.08 0) (effects (font (size 1.27 1.27))))
			(property "Value" "Conn_01x04" (at 0 -7.62 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "Conn_01x04_0_1" (rectangle (start -1.27 3.81) (end 1.27 -6.35) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "Conn_01x04_1_1"
				(pin passive line (at -3.81 2.54 0) (length 2.54) (name "1" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at -3.81 0 0) (length 2.54) (name "2" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
				(pin passive line (at -3.81 -2.54 0) (length 2.54) (name "3" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
				(pin passive line (at -3.81 -5.08 0) (length 2.54) (name "4" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Jumper:SolderJumper_2_Open"
			(pin_numbers (hide yes)) (exclude_from_sim no) (in_bom no) (on_board yes)
			(property "Reference" "JP" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "SolderJumper_2_Open" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "SolderJumper_2_Open_0_1" (rectangle (start -1.524 1.016) (end 1.524 -1.016) (stroke (width 0.254) (type default)) (fill (type none))))
			(symbol "SolderJumper_2_Open_1_1"
				(pin passive line (at -3.81 0 0) (length 2.286) (name "A" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
				(pin passive line (at 3.81 0 180) (length 2.286) (name "B" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
			)
		)
		(symbol "Mechanical:MountingHole"
			(pin_numbers (hide yes)) (pin_names (offset 0) (hide yes))
			(exclude_from_sim no) (in_bom no) (on_board yes)
			(property "Reference" "H" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
			(property "Value" "MountingHole" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "MountingHole_0_1" (circle (center 0 0) (radius 1.27) (stroke (width 0.254) (type default)) (fill (type none))))
		)
		(symbol "Local:LTC4368-1"
			(pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "U" (at 0 11.43 0) (effects (font (size 1.27 1.27))))
			(property "Value" "LTC4368IMS-1" (at 0 -11.43 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "ltc4368:MSOP-10_3x3mm_P0.5mm_MaskWeb" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "https://www.analog.com/media/en/technical-documentation/data-sheets/LTC4368.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "LTC4368-1_0_1" (rectangle (start -7.62 10.16) (end 7.62 -10.16) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "LTC4368-1_1_1"
				(pin power_in line (at -10.16 7.62 0) (length 2.54) (name "VIN" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
				(pin input line (at -10.16 2.54 0) (length 2.54) (name "UV" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
				(pin input line (at -10.16 0 0) (length 2.54) (name "OV" (effects (font (size 1.016 1.016)))) (number "3" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -10.16 -2.54 0) (length 2.54) (name "RETRY" (effects (font (size 1.016 1.016)))) (number "4" (effects (font (size 1.016 1.016)))))
				(pin power_in line (at -10.16 -7.62 0) (length 2.54) (name "GND" (effects (font (size 1.016 1.016)))) (number "5" (effects (font (size 1.016 1.016)))))
				(pin output line (at 10.16 7.62 180) (length 2.54) (name "GATE" (effects (font (size 1.016 1.016)))) (number "10" (effects (font (size 1.016 1.016)))))
				(pin input line (at 10.16 2.54 180) (length 2.54) (name "SENSE" (effects (font (size 1.016 1.016)))) (number "9" (effects (font (size 1.016 1.016)))))
				(pin input line (at 10.16 0 180) (length 2.54) (name "VOUT" (effects (font (size 1.016 1.016)))) (number "8" (effects (font (size 1.016 1.016)))))
				(pin open_collector line (at 10.16 -2.54 180) (length 2.54) (name "~{FAULT}" (effects (font (size 1.016 1.016)))) (number "7" (effects (font (size 1.016 1.016)))))
				(pin input line (at 10.16 -7.62 180) (length 2.54) (name "~{SHDN}" (effects (font (size 1.016 1.016)))) (number "6" (effects (font (size 1.016 1.016)))))
			)
		)
		(symbol "Local:APG095N01G"
			(pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "Q" (at 0 6.35 0) (effects (font (size 1.27 1.27))))
			(property "Value" "APG095N01G" (at 0 -6.35 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "Package_SO:PowerPAK_SO-8_Single" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "APG095N01G_0_1" (rectangle (start -5.08 5.08) (end 5.08 -5.08) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "APG095N01G_1_1"
				(pin passive line (at -7.62 2.54 0) (length 2.54) (name "S" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -7.62 0 0) (length 2.54) (name "S" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -7.62 -2.54 0) (length 2.54) (name "S" (effects (font (size 1.016 1.016)))) (number "3" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 0 -7.62 90) (length 2.54) (name "G" (effects (font (size 1.016 1.016)))) (number "4" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 7.62 0 180) (length 2.54) (name "D" (effects (font (size 1.016 1.016)))) (number "5" (effects (font (size 1.016 1.016)))))
			)
		)
		(symbol "Local:LMR54410DBVR"
			(pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "U" (at 0 8.89 0) (effects (font (size 1.27 1.27))))
			(property "Value" "LMR54410DBVR" (at 0 -8.89 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "Package_TO_SOT_SMD:SOT-23-6" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "https://www.ti.com/lit/ds/symlink/lmr54410.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "LMR54410DBVR_0_1" (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "LMR54410DBVR_1_1"
				(pin passive line (at -10.16 5.08 0) (length 2.54) (name "VIN" (effects (font (size 1.016 1.016)))) (number "5" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -10.16 0 0) (length 2.54) (name "EN" (effects (font (size 1.016 1.016)))) (number "4" (effects (font (size 1.016 1.016)))))
				(pin power_in line (at -10.16 -5.08 0) (length 2.54) (name "GND" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 5.08 180) (length 2.54) (name "CB" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 0 180) (length 2.54) (name "SW" (effects (font (size 1.016 1.016)))) (number "6" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 -5.08 180) (length 2.54) (name "FB" (effects (font (size 1.016 1.016)))) (number "3" (effects (font (size 1.016 1.016)))))
			)
		)
		(symbol "Local:LMR51450SDRRR"
			(pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
			(property "Reference" "U" (at 0 12.7 0) (effects (font (size 1.27 1.27))))
			(property "Value" "LMR51450SDRRR" (at 0 -12.7 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "ltc4368:TI_WSON-12_DRR_3x3mm" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "https://www.ti.com/lit/ds/symlink/lmr51450.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "LMR51450SDRRR_0_1" (rectangle (start -7.62 11.43) (end 7.62 -11.43) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "LMR51450SDRRR_1_1"
				(pin passive line (at -10.16 7.62 0) (length 2.54) (name "VIN" (effects (font (size 1.016 1.016)))) (number "10" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -10.16 5.08 0) (length 2.54) (name "VIN" (effects (font (size 1.016 1.016)))) (number "11" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -10.16 2.54 0) (length 2.54) (name "VIN" (effects (font (size 1.016 1.016)))) (number "12" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -10.16 0 0) (length 2.54) (name "EN" (effects (font (size 1.016 1.016)))) (number "9" (effects (font (size 1.016 1.016)))))
				(pin passive line (at -10.16 -2.54 0) (length 2.54) (name "RT" (effects (font (size 1.016 1.016)))) (number "6" (effects (font (size 1.016 1.016)))))
				(pin power_in line (at -10.16 -5.08 0) (length 2.54) (name "AGND" (effects (font (size 1.016 1.016)))) (number "8" (effects (font (size 1.016 1.016)))))
				(pin power_in line (at -10.16 -7.62 0) (length 2.54) (name "PGND" (effects (font (size 1.016 1.016)))) (number "13" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 7.62 180) (length 2.54) (name "BOOT" (effects (font (size 1.016 1.016)))) (number "4" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 2.54 180) (length 2.54) (name "SW" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 0 180) (length 2.54) (name "SW" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 -2.54 180) (length 2.54) (name "SW" (effects (font (size 1.016 1.016)))) (number "3" (effects (font (size 1.016 1.016)))))
				(pin passive line (at 10.16 -5.08 180) (length 2.54) (name "FB" (effects (font (size 1.016 1.016)))) (number "7" (effects (font (size 1.016 1.016)))))
				(pin open_collector line (at 10.16 -7.62 180) (length 2.54) (name "PG" (effects (font (size 1.016 1.016)))) (number "5" (effects (font (size 1.016 1.016)))))
			)
		)
		(symbol "Local:SolderPad"
			(pin_numbers (hide yes)) (pin_names (offset 0.508) (hide yes))
			(exclude_from_sim no) (in_bom no) (on_board yes)
			(property "Reference" "P" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
			(property "Value" "PAD" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
			(property "Footprint" "TestPoint:TestPoint_Pad_2.5x2.5mm" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
			(symbol "SolderPad_0_1" (rectangle (start -1.016 1.016) (end 1.016 -1.016) (stroke (width 0.254) (type default)) (fill (type background))))
			(symbol "SolderPad_1_1" (pin passive line (at -2.54 0 0) (length 1.524) (name "1" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016))))))
		)
	(symbol "Transistor_BJT:Q_NPN_BEC"
			(pin_names
				(offset 0)
				(hide yes)
			)
			(exclude_from_sim no)
			(in_bom yes)
			(on_board yes)
			(property "Reference" "Q"
				(at 5.08 1.27 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(justify left)
				)
			)
			(property "Value" "Q_NPN_BEC"
				(at 5.08 -1.27 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(justify left)
				)
			)
			(property "Footprint" ""
				(at 5.08 2.54 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Datasheet" "~"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Description" "NPN transistor, base/emitter/collector"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "ki_keywords" "BJT"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(symbol "Q_NPN_BEC_0_1"
				(polyline
					(pts
						(xy -2.54 0) (xy 0.635 0)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.635 1.905) (xy 0.635 -1.905)
					)
					(stroke
						(width 0.508)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(circle
					(center 1.27 0)
					(radius 2.8194)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
			)
			(symbol "Q_NPN_BEC_1_1"
				(polyline
					(pts
						(xy 0.635 0.635) (xy 2.54 2.54)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.635 -0.635) (xy 2.54 -2.54)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 1.27 -1.778) (xy 1.778 -1.27) (xy 2.286 -2.286) (xy 1.27 -1.778)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type outline)
					)
				)
				(pin input line
					(at -5.08 0 0)
					(length 2.54)
					(name "B"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "1"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
				(pin passive line
					(at 2.54 5.08 270)
					(length 2.54)
					(name "C"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "3"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
				(pin passive line
					(at 2.54 -5.08 90)
					(length 2.54)
					(name "E"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "2"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
			)
			(embedded_fonts no)
		)
	(symbol "Transistor_FET:Q_NMOS_GSD"
			(pin_names
				(offset 0)
				(hide yes)
			)
			(exclude_from_sim no)
			(in_bom yes)
			(on_board yes)
			(property "Reference" "Q"
				(at 5.08 1.905 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(justify left)
				)
			)
			(property "Value" "Q_NMOS_GSD"
				(at 5.08 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(justify left)
				)
			)
			(property "Footprint" ""
				(at 5.08 2.54 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Datasheet" "~"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Description" "N-MOSFET transistor, gate/source/drain"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "ki_keywords" "transistor NMOS N-MOS N-MOSFET"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(symbol "Q_NMOS_GSD_0_1"
				(polyline
					(pts
						(xy 0.254 1.905) (xy 0.254 -1.905)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.254 0) (xy -2.54 0)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.762 2.286) (xy 0.762 1.27)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.762 0.508) (xy 0.762 -0.508)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.762 -1.27) (xy 0.762 -2.286)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 0.762 -1.778) (xy 3.302 -1.778) (xy 3.302 1.778) (xy 0.762 1.778)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 1.016 0) (xy 2.032 0.381) (xy 2.032 -0.381) (xy 1.016 0)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type outline)
					)
				)
				(circle
					(center 1.651 0)
					(radius 2.794)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 2.54 2.54) (xy 2.54 1.778)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(circle
					(center 2.54 1.778)
					(radius 0.254)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type outline)
					)
				)
				(circle
					(center 2.54 -1.778)
					(radius 0.254)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type outline)
					)
				)
				(polyline
					(pts
						(xy 2.54 -2.54) (xy 2.54 0) (xy 0.762 0)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 2.921 0.381) (xy 3.683 0.381)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 3.302 0.381) (xy 2.921 -0.254) (xy 3.683 -0.254) (xy 3.302 0.381)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
			)
			(symbol "Q_NMOS_GSD_1_1"
				(pin input line
					(at -5.08 0 0)
					(length 2.54)
					(name "G"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "1"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
				(pin passive line
					(at 2.54 5.08 270)
					(length 2.54)
					(name "D"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "3"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
				(pin passive line
					(at 2.54 -5.08 90)
					(length 2.54)
					(name "S"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "2"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
			)
			(embedded_fonts no)
		)
	(symbol "Device:D"
			(pin_numbers
				(hide yes)
			)
			(pin_names
				(offset 1.016)
				(hide yes)
			)
			(exclude_from_sim no)
			(in_bom yes)
			(on_board yes)
			(property "Reference" "D"
				(at 0 2.54 0)
				(effects
					(font
						(size 1.27 1.27)
					)
				)
			)
			(property "Value" "D"
				(at 0 -2.54 0)
				(effects
					(font
						(size 1.27 1.27)
					)
				)
			)
			(property "Footprint" ""
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Datasheet" "~"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Description" "Diode"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Sim.Device" "D"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Sim.Pins" "1=K 2=A"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "ki_keywords" "diode"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "ki_fp_filters" "TO-???* *_Diode_* *SingleDiode* D_*"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(symbol "D_0_1"
				(polyline
					(pts
						(xy -1.27 1.27) (xy -1.27 -1.27)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 1.27 1.27) (xy 1.27 -1.27) (xy -1.27 0) (xy 1.27 1.27)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 1.27 0) (xy -1.27 0)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
			)
			(symbol "D_1_1"
				(pin passive line
					(at -3.81 0 0)
					(length 2.54)
					(name "K"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "1"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
				(pin passive line
					(at 3.81 0 180)
					(length 2.54)
					(name "A"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "2"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
			)
			(embedded_fonts no)
		)
	(symbol "Device:D_Zener"
			(pin_numbers
				(hide yes)
			)
			(pin_names
				(offset 1.016)
				(hide yes)
			)
			(exclude_from_sim no)
			(in_bom yes)
			(on_board yes)
			(property "Reference" "D"
				(at 0 2.54 0)
				(effects
					(font
						(size 1.27 1.27)
					)
				)
			)
			(property "Value" "D_Zener"
				(at 0 -2.54 0)
				(effects
					(font
						(size 1.27 1.27)
					)
				)
			)
			(property "Footprint" ""
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Datasheet" "~"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "Description" "Zener diode"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "ki_keywords" "diode"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(property "ki_fp_filters" "TO-???* *_Diode_* *SingleDiode* D_*"
				(at 0 0 0)
				(effects
					(font
						(size 1.27 1.27)
					)
					(hide yes)
				)
			)
			(symbol "D_Zener_0_1"
				(polyline
					(pts
						(xy -1.27 -1.27) (xy -1.27 1.27) (xy -0.762 1.27)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 1.27 0) (xy -1.27 0)
					)
					(stroke
						(width 0)
						(type default)
					)
					(fill
						(type none)
					)
				)
				(polyline
					(pts
						(xy 1.27 -1.27) (xy 1.27 1.27) (xy -1.27 0) (xy 1.27 -1.27)
					)
					(stroke
						(width 0.254)
						(type default)
					)
					(fill
						(type none)
					)
				)
			)
			(symbol "D_Zener_1_1"
				(pin passive line
					(at -3.81 0 0)
					(length 2.54)
					(name "K"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "1"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
				(pin passive line
					(at 3.81 0 180)
					(length 2.54)
					(name "A"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
					(number "2"
						(effects
							(font
								(size 1.27 1.27)
							)
						)
					)
				)
			)
			(embedded_fonts no)
		)
	)
"""

root_uuid = uid("root_sheet")
elements = []
pwr_idx = 0

def add_sym(lib_id, ref, val, x, y, rot=0, fp="", dnp=False, mpn="", lcsc="", in_bom=True, mirror=""):
    u = uid(f"sym.{ref}.{x}.{y}")
    dnp_str = "yes" if dnp else "no"
    bom_str = "yes" if in_bom else "no"
    mir_str = f" (mirror {mirror})" if mirror else ""
    extra = ""
    if mpn:
        extra += f'\n\t\t(property "MPN" "{mpn}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))'
    if lcsc:
        extra += f'\n\t\t(property "LCSC" "{lcsc}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes)))'
    rx, ry = x, y - 4.5
    vx, vy = x, y + 4.5
    if lib_id == "Local:LTC4368-1":
        rx, ry, vx, vy = x, y - 11.43, x, y + 11.43
    elif lib_id == "Local:APG095N01G":
        rx, ry, vx, vy = x, y - 6.35, x, y + 6.35
    elif lib_id == "Local:LMR54410DBVR":
        rx, ry, vx, vy = x, y - 9.0, x, y + 9.0
    elif lib_id == "Local:LMR51450SDRRR":
        rx, ry, vx, vy = x, y - 12.7, x, y + 12.7
    elif lib_id == "Local:SolderPad":
        rx, ry, vx, vy = x + 3.5, y - 1.0, x + 3.5, y + 1.2
    elif lib_id in ("Device:R", "Device:C", "Device:C_Polarized", "Device:D_TVS", "Local:D_TVS_Uni"):
        if rot in (0, 180):
            rx, ry, vx, vy = x + 2.8, y - 1.2, x + 2.8, y + 1.2
        else:
            rx, ry, vx, vy = x, y - 2.6, x, y + 2.6
    elif lib_id == "Device:L":
        rx, ry, vx, vy = x, y - 3.0, x, y + 2.8
    elif lib_id == "power:GND":
        rx, ry, vx, vy = x, y + 6.35, x, y + 3.81
    elif lib_id == "power:PWR_FLAG":
        rx, ry, vx, vy = x, y - 1.9, x, y - 3.81
    elements.append(f"""\t(symbol (lib_id "{lib_id}") (at {x} {y} {rot}){mir_str} (unit 1) (exclude_from_sim no) (in_bom {bom_str}) (on_board yes) (dnp {dnp_str})
\t\t(uuid "{u}")
\t\t(property "Reference" "{ref}" (at {rx} {ry} 0) (effects (font (size 1.27 1.27)){' (hide yes)' if ref.startswith('#') else ''}))
\t\t(property "Value" "{val}" (at {vx} {vy} 0) (effects (font (size 1.27 1.27))))
\t\t(property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))){extra}
\t\t(instances (project "flatliner" (path "/{root_uuid}" (reference "{ref}") (unit 1))))
\t)""")

def next_gnd(x, y):
    global pwr_idx
    pwr_idx += 1
    add_sym("power:GND", f"#PWR{pwr_idx:02d}", "GND", x, y)

wires = []
juncs = []
label_pts = []

def add_wire(x1, y1, x2, y2):
    wires.append((round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)))

def add_junc(x, y):
    juncs.append((round(x, 4), round(y, 4)))

def add_label(name, x, y, rot=0):
    label_pts.append((round(x, 4), round(y, 4)))
    elements.append(f'\t(label "{name}" (at {x} {y} {rot}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid(f"l.{name}.{x}.{y}.{len(elements)}")}"))')

def add_nc(x, y):
    elements.append(f'\t(no_connect (at {x} {y}) (uuid "{uid(f"nc.{x}.{y}.{len(elements)}")}"))')

def add_text(txt, x, y, size=1.5):
    t = txt.replace('"', '\\"')
    elements.append(f'\t(text "{t}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid(f"t.{x}.{y}.{len(elements)}")}"))')

# Title banner
add_text("FLATLINER: LTC4368-1 1S-4S LIPO CUTOFF BOARD (REV 8.4) — 74 x 35.8 mm, 2-LAYER 1oz, ONE-SIDED TOP SMD", 25.4, 20.32, 2.2)
add_text("5V 4A cont/5A pk (LMR51450) | 12V/9V 1A (LMR54410) | 3.3V 1A buck from protected battery (LMR54410) | 6.25A OC (8mOhm) | CERN-OHL-S v2 | SRC: github.com/drgone/flatliner", 25.4, 25.4, 1.3)

# --- INPUT & MAIN POWER PATH (TOP, Y=50.8) ---
add_sym("Connector_Generic:Conn_01x02", "J1", "XT60PW-M / XT30PW-M", 35.56, 52.07, rot=180,
        fp="ltc4368:AMASS_XT60PW-M_XT30PW-M_Combo_Horizontal", mpn="XT60PW-M", lcsc="C98732")
# Pin 2 (+) at (39.37, 50.8), Pin 1 (-) at (39.37, 53.34)
add_wire(39.37, 50.8, 76.2, 50.8)
add_label("VIN", 43.18, 50.8)
add_sym("power:PWR_FLAG", "#FLG01", "PWR_FLAG", 41.91, 50.8)
add_wire(39.37, 53.34, 41.91, 53.34)
add_wire(41.91, 53.34, 41.91, 66.04)
next_gnd(41.91, 66.04)
add_sym("power:PWR_FLAG", "#FLG02", "PWR_FLAG", 41.91, 66.04)

# D1 SMBJ26CA on VIN
add_sym("Device:D_TVS", "D1", "SMBJ26CA", 50.8, 58.42, rot=180, fp="Diode_SMD:D_SMB", mpn="SMBJ26CA", lcsc="C83332")
add_wire(50.8, 50.8, 50.8, 54.61); add_junc(50.8, 50.8)
add_wire(50.8, 62.23, 50.8, 66.04); next_gnd(50.8, 66.04)

# VIN ceramic bypass C7, C15 (2x 1uF 50V X7R 1206 Basic C1848)
for cref, cx in [("C7", 60.96), ("C15", 68.58)]:
    add_sym("Device:C", cref, "1uF 50V", cx, 58.42, rot=180, fp="Capacitor_SMD:C_1206_3216Metric", mpn="CL31B105KBHNNNE", lcsc="C1848")
    add_wire(cx, 50.8, cx, 54.61); add_junc(cx, 50.8)
    add_wire(cx, 62.23, cx, 66.04); next_gnd(cx, 66.04)

# Back-to-back N-MOSFETs Q2 (D->VIN, S->FET_MID) and Q3 (S->FET_MID, D->SENSE): APG095N01G (100V, 9.5mOhm, PDFN5x6)
# Q2 mirrored X so pin 5 (D) is left (76.2, 50.8) and pins 1-3 (S) are right (91.44, 48.26..53.34), pin 4 (G) bottom (83.82, 58.42)
add_sym("Local:APG095N01G", "Q2", "APG095N01G", 83.82, 50.8, rot=0, mirror="y",
        fp="Package_SO:PowerPAK_SO-8_Single", mpn="APG095N01G", lcsc="C2840979")
add_sym("Local:APG095N01G", "Q3", "APG095N01G", 109.22, 50.8, rot=0,
        fp="Package_SO:PowerPAK_SO-8_Single", mpn="APG095N01G", lcsc="C2840979")
# Connect Q2 S (91.44) to Q3 S (101.6)
for sy in (48.26, 50.8, 53.34):
    add_wire(91.44, sy, 101.6, sy)
add_wire(96.52, 48.26, 96.52, 53.34)
add_junc(96.52, 50.8)
add_label("FET_MID", 93.98, 48.26)
# Common GATE
add_wire(83.82, 58.42, 83.82, 63.5)
add_wire(109.22, 58.42, 109.22, 63.5)
add_wire(83.82, 63.5, 109.22, 63.5)
add_label("GATE", 93.98, 63.5)

# Q3 D (116.84, 50.8) -> SENSE -> R4 (8mOhm 1% 1W 1206) -> VOUT
add_wire(116.84, 50.8, 129.54, 50.8)
add_label("SENSE", 120.65, 50.8)
add_sym("Device:R", "R4", "8mOhm 1% 1W", 133.35, 50.8, rot=90,
        fp="Resistor_SMD:R_1206_3216Metric", mpn="HoJLR1206-1W-8mR-1%", lcsc="C2904215")
add_wire(137.16, 50.8, 170.18, 50.8)
add_label("VOUT", 142.24, 50.8)

# VOUT bulk C2 (10uF 50V 1206 Basic), C1 (47uF 50V SMD D6.3x7.7), D2 (SMAJ18A)
add_sym("Device:C", "C2", "10uF 50V", 149.86, 58.42, rot=0,
        fp="Capacitor_SMD:C_1206_3216Metric", mpn="CL31A106KBHNNNE", lcsc="C13585")
add_wire(149.86, 50.8, 149.86, 54.61); add_junc(149.86, 50.8)
add_wire(149.86, 62.23, 149.86, 66.04); next_gnd(149.86, 66.04)

add_sym("Device:C_Polarized", "C1", "47uF 50V SMD", 157.48, 58.42, rot=0,
        fp="Capacitor_SMD:CP_Elec_6.3x7.7", mpn="RVT1H470M0607", lcsc="C970679")
add_wire(157.48, 50.8, 157.48, 54.61); add_junc(157.48, 50.8)
add_wire(157.48, 62.23, 157.48, 66.04); next_gnd(157.48, 66.04)

add_sym("Local:D_TVS_Uni", "D2", "SMAJ18A", 165.10, 58.42, rot=0,
        fp="Diode_SMD:D_SMA", mpn="SMAJ18A", lcsc="C148219")
add_wire(165.10, 50.8, 165.10, 54.61)
add_wire(165.10, 62.23, 165.10, 66.04); next_gnd(165.10, 66.04)

# --- CONTROLLER U1 (LTC4368IMS-1#PBF) AT (162.56, 106.68) ---
add_sym("Local:LTC4368-1", "U1", "LTC4368IMS-1", 162.56, 106.68, rot=0,
        fp="ltc4368:MSOP-10_3x3mm_P0.5mm_MaskWeb", mpn="LTC4368IMS-1#PBF", lcsc="")
add_wire(152.4, 99.06, 147.32, 99.06); add_label("VIN", 147.32, 99.06)
add_wire(152.4, 104.14, 147.32, 104.14); add_label("UV", 147.32, 104.14)
add_wire(152.4, 106.68, 147.32, 106.68); add_label("OV", 147.32, 106.68)

# RETRY -> C5 (220nF 50V 0805 Basic C5378) -> GND
add_wire(152.4, 109.22, 144.78, 109.22)
add_wire(144.78, 109.22, 144.78, 111.76)
add_sym("Device:C", "C5", "220nF 50V", 144.78, 115.57, rot=0,
        fp="Capacitor_SMD:C_0805_2012Metric", mpn="CL21B224KBFNNNE", lcsc="C5378")
add_wire(144.78, 119.38, 144.78, 121.92); next_gnd(144.78, 121.92)

add_wire(152.4, 114.3, 149.86, 114.3)
add_wire(149.86, 114.3, 149.86, 121.92); next_gnd(149.86, 121.92)

# Right pins: GATE + snubber R13 (22k 0603 Basic) + C11 (3.3nF 50V 0603 Basic)
add_wire(172.72, 99.06, 185.42, 99.06); add_label("GATE", 177.8, 99.06)
add_sym("Device:R", "R13", "22k", 185.42, 104.14, rot=0,
        fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF2202T5E", lcsc="C31850")
add_wire(185.42, 99.06, 185.42, 100.33)
add_sym("Device:C", "C11", "3.3nF 50V", 185.42, 114.30, rot=0,
        fp="Capacitor_SMD:C_0603_1608Metric", mpn="CL10B332KB8NNNC", lcsc="C1613")
add_wire(185.42, 107.95, 185.42, 110.49)
add_wire(185.42, 118.11, 185.42, 121.92); next_gnd(185.42, 121.92)

add_wire(172.72, 104.14, 177.8, 104.14); add_label("SENSE", 177.8, 104.14)
add_wire(172.72, 106.68, 177.8, 106.68); add_label("VOUT", 177.8, 106.68)
add_nc(172.72, 109.22)
add_wire(172.72, 114.3, 177.8, 114.3); add_label("SHDN", 177.8, 114.30)

# --- UV DIVIDER BANK (100% JLCPCB BASIC 0603 1%: ALL OPEN = 4S 13.37V) ---
uv_x = 40.64
add_text("UV BANK (OPEN=4S 13.37V | JPU3=3S 10.03V | JPU2=2S 6.70V | JPU1=1S 3.37V)", 27.94, 76.2, 1.2)
add_label("VIN", uv_x, 81.28)
add_wire(uv_x, 81.28, uv_x, 83.82)
uv_res = [
    ("R7",    "150k 1%",  87.63, "0603WAF1503T5E", "C22807"),
    ("RUV4",  "1M 1%",    97.79, "0603WAF1004T5E", "C22935"),
    ("RUV3",  "1M 1%",   107.95, "0603WAF1004T5E", "C22935"),
    ("RUV2",  "1M 1%",   118.11, "0603WAF1004T5E", "C22935"),
    ("RUV1A", "510k 1%", 128.27, "0603WAF5103T5E", "C23192"),
    ("RUV1B", "200k 1%", 138.43, "0603WAF2003T5E", "C25811"),
    ("RUV0",  "150k 1%", 148.59, "0603WAF1503T5E", "C22807"),
]
for i, (ref, val, ry, rmpn, rlcsc) in enumerate(uv_res):
    add_sym("Device:R", ref, val, uv_x, ry, rot=0, fp="Resistor_SMD:R_0603_1608Metric", mpn=rmpn, lcsc=rlcsc)
    if i < len(uv_res) - 1:
        add_wire(uv_x, ry + 3.81, uv_x, uv_res[i+1][2] - 3.81)
add_wire(uv_x, 148.59 + 3.81, uv_x, 154.94); next_gnd(uv_x, 154.94)

# SHDN bus & jumpers JPU3 (3S), JPU2 (2S), JPU1 (1S)
add_junc(uv_x, 92.71)
add_wire(uv_x, 92.71, 63.5, 92.71)
add_label("SHDN", 63.5, 92.71)
add_wire(63.5, 92.71, 63.5, 123.19)
for jref, jval, jy in [("JPU3", "3S (10.03V)", 102.87), ("JPU2", "2S (6.70V)", 113.03), ("JPU1", "1S (3.37V)", 123.19)]:
    add_junc(uv_x, jy)
    add_wire(uv_x, jy, 49.53, jy)
    add_sym("Jumper:SolderJumper_2_Open", jref, jval, 53.34, jy, rot=0,
            fp="Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", in_bom=False)
    add_wire(57.15, jy, 63.5, jy)
    if jy != 123.19:
        add_junc(63.5, jy)

# UV tap between RUV1B (138.43) and RUV0 (148.59) -> Y=143.51
add_junc(uv_x, 143.51)
add_wire(uv_x, 143.51, 50.8, 143.51)
add_label("UV", 50.8, 143.51)

# --- FIXED OV DIVIDER (100% JLCPCB BASIC 0603 1%: 17.57V nom [16.98-18.19V WC]) ---
ov_x = 91.44
add_text("FIXED OV CEILING (17.57V nom)", 81.28, 76.2, 1.2)
add_label("VIN", ov_x, 81.28)
add_wire(ov_x, 81.28, ov_x, 83.82)
ov_res = [
    ("ROV1A", "2M 1%",   87.63, "0603WAF2004T5E", "C22976"),
    ("ROV1B", "510k 1%", 97.79, "0603WAF5103T5E", "C23192"),
    ("ROV1C", "51k 1%", 107.95, "0603WAF5102T5E", "C23196"),
    ("ROV2",  "75k 1%", 118.11, "0603WAF7502T5E", "C23242"),
]
for i, (ref, val, ry, rmpn, rlcsc) in enumerate(ov_res):
    add_sym("Device:R", ref, val, ov_x, ry, rot=0, fp="Resistor_SMD:R_0603_1608Metric", mpn=rmpn, lcsc=rlcsc)
    if i < len(ov_res) - 1:
        add_wire(ov_x, ry + 3.81, ov_x, ov_res[i+1][2] - 3.81)
add_wire(ov_x, 118.11 + 3.81, ov_x, 124.46); next_gnd(ov_x, 124.46)
add_junc(ov_x, 113.03)
add_wire(ov_x, 113.03, 101.6, 113.03)
add_label("OV", 101.6, 113.03)

# --- TELEMETRY / REMOTE SHDN / INH HEADER J3 (DNP 4-PIN 2.54mm PADS) ---
add_text("SENSE / ON-OFF / INH HEADER (DNP: 1=SENSE 2=ON/OFF 3=INH 4=GND)", 81.28, 134.62, 1.1)
add_sym("Device:R", "R14", "1k 1%", 91.44, 142.24, rot=90,
        fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF1001T5E", lcsc="C21190")
add_label("VOUT", 85.09, 142.24)
add_wire(85.09, 142.24, 87.63, 142.24)
add_wire(95.25, 142.24, 104.14, 142.24)
add_label("VOUT_TEL", 96.52, 142.24)
add_sym("Connector_Generic:Conn_01x04", "J3", "SENSE/ON-OFF/INH/GND (DNP)", 107.95, 144.78, rot=0,
        fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", dnp=True, in_bom=False)
add_wire(99.06, 144.78, 104.14, 144.78); add_label("ON", 99.06, 144.78)
add_wire(99.06, 147.32, 104.14, 147.32); add_label("INH", 99.06, 147.32)
add_wire(101.6, 149.86, 104.14, 149.86)
add_wire(101.6, 149.86, 101.6, 154.94); next_gnd(101.6, 154.94)


# --- REV 8.2 ON/OFF INPUT (J3.2 = ON) + START-OFF JUMPER JPOFF ---
add_text("REV 8.4 ON/OFF + INH: ON=3.3/5V->ON, GND->OFF, OPEN->JPOFF; INH (J3.3): 3.3-12V (16.8V MAX)->OFF (PULLS ONB LOW), OPEN/GND->NORMAL", 25.4, 262.0, 1.2)
add_text("Q5 ONLY PULLS SHDN LOW (Q6 PULLS ONB LOW -> ZERO SHDN LEAKAGE). UV/OV/OC STILL OVERRIDE. D3 CLAMPS REV BATT; D4 CLAMPS Q5 GATE.", 25.4, 264.54, 1.1)
# Rev 8.4 active-high INH input: R19 22k gate pull-down + Q6 2N7002 pulling ONB (Q4 base) low
add_label("INH", 30.48, 245.11)
add_wire(30.48, 245.11, 58.42, 245.11)
add_junc(45.72, 245.11)
add_wire(45.72, 245.11, 45.72, 247.65)
add_sym("Device:R", "R19", "22k", 45.72, 251.46, rot=0, fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF2202T5E", lcsc="C31850")
add_wire(45.72, 255.27, 45.72, 257.81); next_gnd(45.72, 257.81)
add_sym("Transistor_FET:Q_NMOS_GSD", "Q6", "2N7002", 63.50, 245.11, fp="Package_TO_SOT_SMD:SOT-23", mpn="2N7002", lcsc="C8545")
add_wire(66.04, 250.19, 66.04, 254.00); next_gnd(66.04, 254.00)
add_wire(66.04, 240.03, 66.04, 223.52)
# ON input, D3 clamp, R16
add_label("ON", 30.48, 223.52)
add_wire(30.48, 223.52, 50.8, 223.52)
add_junc(40.64, 223.52)
add_sym("Device:D", "D3", "1N4148WS", 40.64, 227.33, rot=270, fp="Diode_SMD:D_SOD-323", mpn="1N4148WS", lcsc="C2128")
add_wire(40.64, 231.14, 40.64, 233.68); next_gnd(40.64, 233.68)
add_sym("Device:R", "R16", "22k", 54.61, 223.52, rot=90, fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF2202T5E", lcsc="C31850")
add_wire(58.42, 223.52, 66.04, 223.52)
# base node
add_junc(66.04, 223.52)
add_label("VIN", 66.04, 210.82)
add_wire(66.04, 210.82, 66.04, 213.36)
add_sym("Device:R", "R15", "2M", 66.04, 217.17, rot=0, fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF2004T5E", lcsc="C22976")
add_wire(66.04, 220.98, 66.04, 223.52)
add_wire(66.04, 223.52, 78.74, 223.52)
add_label("ONB", 68.58, 223.52)
add_sym("Transistor_BJT:Q_NPN_BEC", "Q4", "MMBT3904", 83.82, 223.52, fp="Package_TO_SOT_SMD:SOT-23", mpn="MMBT3904", lcsc="C20526")
add_wire(86.36, 228.60, 86.36, 232.41); next_gnd(86.36, 232.41)
# start-off jumper
add_junc(73.66, 223.52)
add_wire(73.66, 223.52, 73.66, 238.76)
add_sym("Jumper:SolderJumper_2_Open", "JPOFF", "START OFF", 73.66, 242.57, rot=270, fp="Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm", in_bom=False)
add_wire(73.66, 246.38, 73.66, 247.65)
add_label("JPOFF", 73.66, 247.65)
add_sym("Device:R", "R17", "22k", 73.66, 251.46, rot=0, fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF2202T5E", lcsc="C31850")
add_wire(73.66, 255.27, 73.66, 257.81); next_gnd(73.66, 257.81)
add_text("JPOFF OPEN = START ON", 78.74, 242.95, 1.0)
# Q4 collector = QG
add_wire(86.36, 218.44, 86.36, 214.63)
add_wire(86.36, 214.63, 106.68, 214.63)
add_label("VIN", 106.68, 203.20)
add_wire(106.68, 203.20, 106.68, 205.74)
add_sym("Device:R", "R18", "2M", 106.68, 209.55, rot=0, fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF2004T5E", lcsc="C22976")
add_wire(106.68, 213.36, 106.68, 214.63)
add_junc(106.68, 214.63)
add_wire(106.68, 214.63, 121.92, 214.63)
add_label("QG", 109.22, 214.63)
add_junc(114.3, 214.63)
add_wire(114.3, 214.63, 114.3, 219.71)
add_sym("Device:D_Zener", "D4", "MM3Z12V", 114.3, 223.52, rot=270, fp="Diode_SMD:D_SOD-323", mpn="MM3Z12VT1G", lcsc="C236177")
add_wire(114.3, 227.33, 114.3, 229.87); next_gnd(114.3, 229.87)
add_sym("Transistor_FET:Q_NMOS_GSD", "Q5", "2N7002", 127.0, 214.63, fp="Package_TO_SOT_SMD:SOT-23", mpn="2N7002", lcsc="C8545")
add_wire(129.54, 219.71, 129.54, 223.52); next_gnd(129.54, 223.52)
add_wire(129.54, 209.55, 129.54, 205.74)
add_label("SHDN", 129.54, 205.74)

# --- MOUNTING SLOTS H1..H4 ---
add_sym("Mechanical:MountingHole", "H1", "M3 slot 3.2x6.0", 35.56, 170.18, fp="ltc4368:MountingSlot_3.2x6.0mm_M3_NPTH", in_bom=False)
add_sym("Mechanical:MountingHole", "H2", "M3 slot 3.2x6.0", 50.80, 170.18, fp="ltc4368:MountingSlot_3.2x6.0mm_M3_NPTH", in_bom=False)
add_sym("Mechanical:MountingHole", "H3", "M3 slot 3.2x6.0", 66.04, 170.18, fp="ltc4368:MountingSlot_3.2x6.0mm_M3_NPTH", in_bom=False)
add_sym("Mechanical:MountingHole", "H4", "M3 slot 3.2x6.0", 81.28, 170.18, fp="ltc4368:MountingSlot_3.2x6.0mm_M3_NPTH", in_bom=False)

# --- THREE LMR54410DBVR BUCK REGULATORS: 12V (U2), 9V (U3), 3.3V (U4, fed from protected /VOUT) ---
RAIL_TITLE = {"3V3": "3.3V 1A (from protected /VOUT)"}
def add_small_buck(bx, by, uref, rail, lref, cin, cbt, cout1, cout2, rtop, rtop_val, rtop_mpn, rtop_lcsc, rbot, rbot_val, rbot_mpn, rbot_lcsc):
    add_text(f"{RAIL_TITLE.get(rail, rail + " 1A")} BUCK ({uref} LMR54410DBVR @ 1.1MHz)", bx - 22.86, by - 17.78, 1.3)
    add_sym("Local:LMR54410DBVR", uref, "LMR54410DBVR", bx, by, rot=0,
            fp="Package_TO_SOT_SMD:SOT-23-6", mpn="LMR54410DBVR", lcsc="C3200265")
    # VIN (pin 5 at bx-10.16, by-5.08) + EN (pin 4 at bx-10.16, by)
    add_wire(bx - 22.86, by - 5.08, bx - 10.16, by - 5.08)
    add_label("VOUT", bx - 22.86, by - 5.08)
    add_wire(bx - 12.7, by - 5.08, bx - 12.7, by); add_junc(bx - 12.7, by - 5.08)
    add_wire(bx - 12.7, by, bx - 10.16, by)
    # CIN (10uF 50V 1206 Basic C13585)
    add_sym("Device:C", cin, "10uF 50V", bx - 17.78, by + 2.54, rot=0,
            fp="Capacitor_SMD:C_1206_3216Metric", mpn="CL31A106KBHNNNE", lcsc="C13585")
    add_wire(bx - 17.78, by - 5.08, bx - 17.78, by - 1.27); add_junc(bx - 17.78, by - 5.08)
    add_wire(bx - 17.78, by + 6.35, bx - 17.78, by + 10.16); next_gnd(bx - 17.78, by + 10.16)
    # GND pin 2 (bx-10.16, by+5.08)
    add_wire(bx - 10.16, by + 5.08, bx - 12.7, by + 5.08)
    add_wire(bx - 12.7, by + 5.08, bx - 12.7, by + 10.16); next_gnd(bx - 12.7, by + 10.16)
    # CB (pin 1 at bx+10.16, by-5.08) -> cbt (100nF 50V 0603 Basic) -> SW (pin 6 at bx+10.16, by)
    add_wire(bx + 10.16, by - 5.08, bx + 15.24, by - 5.08)
    add_wire(bx + 15.24, by - 5.08, bx + 15.24, by - 11.43)
    add_sym("Device:C", cbt, "100nF 50V", bx + 19.05, by - 11.43, rot=90,
            fp="Capacitor_SMD:C_0603_1608Metric", mpn="CC0603KRX7R9BB104", lcsc="C14663")
    add_wire(bx + 22.86, by - 11.43, bx + 22.86, by)
    add_wire(bx + 10.16, by, bx + 25.4, by); add_junc(bx + 22.86, by)
    add_label(f"SW_{rail}", bx + 12.7, by)
    # L (SWPA5040S100MT 10uH 2.9A Isat)
    add_sym("Device:L", lref, "10uH 2.9A", bx + 30.48, by, rot=0,
            fp="Inductor_SMD:L_Sunlord_SWPA5040S", mpn="SWPA5040S100MT", lcsc="C84608")
    add_wire(bx + 35.56, by, bx + 63.5, by)
    add_label(rail, bx + 58.42, by)
    # COUT1, COUT2 (2x 10uF 50V 1206 Basic C13585)
    for cref, cx in [(cout1, bx + 40.64), (cout2, bx + 48.26)]:
        add_sym("Device:C", cref, "10uF 50V", cx, by + 7.62, rot=0,
                fp="Capacitor_SMD:C_1206_3216Metric", mpn="CL31A106KBHNNNE", lcsc="C13585")
        add_wire(cx, by, cx, by + 3.81); add_junc(cx, by)
        add_wire(cx, by + 11.43, cx, by + 15.24); next_gnd(cx, by + 15.24)
    # FB divider
    fx = bx + 55.88
    add_sym("Device:R", rtop, rtop_val, fx, by + 6.35, rot=0,
            fp="Resistor_SMD:R_0603_1608Metric", mpn=rtop_mpn, lcsc=rtop_lcsc)
    add_wire(fx, by, fx, by + 2.54); add_junc(fx, by)
    add_sym("Device:R", rbot, rbot_val, fx, by + 16.51, rot=0,
            fp="Resistor_SMD:R_0603_1608Metric", mpn=rbot_mpn, lcsc=rbot_lcsc)
    add_wire(fx, by + 10.16, fx, by + 12.70)
    add_junc(fx, by + 11.43)
    add_wire(fx, by + 20.32, fx, by + 22.86); next_gnd(fx, by + 22.86)
    add_wire(bx + 10.16, by + 5.08, bx + 20.32, by + 5.08)
    add_label(f"FB_{rail}", bx + 12.7, by + 5.08)
    add_wire(fx, by + 11.43, fx + 5.08, by + 11.43)
    add_label(f"FB_{rail}", fx + 2.54, by + 11.43)

add_small_buck(236.22,  50.80, "U2", "12V", "L1", "C20", "C21", "C22", "C23", "R20", "51k 1%", "0603WAF5102T5E", "C23196", "R21", "3.6k 1%",  "0603WAF3601T5E", "C22980")
add_small_buck(236.22, 101.60, "U3", "9V",  "L2", "C30", "C31", "C32", "C33", "R30", "51k 1%", "0603WAF5102T5E", "C23196", "R31", "4.99k 1%", "0603WAF4991T5E", "C23046")
# 3.3V: RFBT 69.8k / RFBB 22k -> 0.8 x (1 + 69.8/22) = 3.338 V nominal (TI Table 8-1 recommends 69.8k / 22.1k)
add_small_buck(236.22, 152.40, "U4", "3V3", "L3", "C40", "C41", "C42", "C43", "R40", "69.8k 1%", "0603WAF6982T5E", "C23098", "R41", "22k 1%",   "0603WAF2202T5E", "C31850")

# --- 5V / 5A BUCK REGULATOR (U5 = LMR51450SDRRR @ 1MHz, RT=GND) ---
bx, by = 236.22, 210.82
add_text("5V 5A BUCK (U5 LMR51450SDRRR @ 1.0MHz, RT=GND, Pi 5 TARGET)", bx - 22.86, by - 20.32, 1.4)
add_sym("Local:LMR51450SDRRR", "U5", "LMR51450SDRRR", bx, by, rot=0,
        fp="ltc4368:TI_WSON-12_DRR_3x3mm", mpn="LMR51450SDRRR", lcsc="C6890985")
# VIN pins 10, 11, 12 (by-7.62, by-5.08, by-2.54) + EN pin 9 (by)
add_wire(bx - 12.7, by - 7.62, bx - 12.7, by)
for py in (by - 7.62, by - 5.08, by - 2.54, by):
    add_wire(bx - 12.7, py, bx - 10.16, py)
add_junc(bx - 12.7, by - 7.62); add_junc(bx - 12.7, by - 5.08); add_junc(bx - 12.7, by - 2.54)
add_wire(bx - 30.48, by - 7.62, bx - 12.7, by - 7.62)
add_label("VOUT", bx - 30.48, by - 7.62)
# VIN caps: C50, C58 (2x 10uF 50V 1206 Basic) + C57 (100nF 50V 0603 Basic)
for cref, cval, cfp, cmpn, clcsc, cx in [
    ("C50", "10uF 50V",  "Capacitor_SMD:C_1206_3216Metric", "CL31A106KBHNNNE",  "C13585", bx - 25.40),
    ("C58", "10uF 50V",  "Capacitor_SMD:C_1206_3216Metric", "CL31A106KBHNNNE",  "C13585", bx - 20.32),
    ("C57", "100nF 50V", "Capacitor_SMD:C_0603_1608Metric", "CC0603KRX7R9BB104","C14663", bx - 15.24),
]:
    add_sym("Device:C", cref, cval, cx, by + 2.54, rot=0, fp=cfp, mpn=cmpn, lcsc=clcsc)
    add_wire(cx, by - 7.62, cx, by - 1.27); add_junc(cx, by - 7.62)
    add_wire(cx, by + 6.35, cx, by + 12.7); next_gnd(cx, by + 12.7)
# RT (pin 6 at by+2.54), AGND (pin 8 at by+5.08), PGND (pin 13 at by+7.62) -> GND (RT=GND sets 1.0MHz)
add_wire(bx - 12.7, by + 2.54, bx - 12.7, by + 12.7)
for py in (by + 2.54, by + 5.08, by + 7.62):
    add_wire(bx - 12.7, py, bx - 10.16, py)
add_junc(bx - 12.7, by + 5.08); add_junc(bx - 12.7, by + 7.62)
next_gnd(bx - 12.7, by + 12.7)

# Right side: BOOT (pin 4 at by-7.62) -> C51 (100nF) -> SW (pins 1,2,3 at by-2.54, by, by+2.54)
add_wire(bx + 10.16, by - 7.62, bx + 15.24, by - 7.62)
add_wire(bx + 15.24, by - 7.62, bx + 15.24, by - 12.7)
add_sym("Device:C", "C51", "100nF 50V", bx + 19.05, by - 12.7, rot=90,
        fp="Capacitor_SMD:C_0603_1608Metric", mpn="CC0603KRX7R9BB104", lcsc="C14663")
add_wire(bx + 22.86, by - 12.7, bx + 22.86, by)
add_wire(bx + 12.7, by - 2.54, bx + 12.7, by + 2.54)
for py in (by - 2.54, by, by + 2.54):
    add_wire(bx + 10.16, py, bx + 12.7, py)
add_junc(bx + 12.7, by)
add_wire(bx + 12.7, by, bx + 25.4, by); add_junc(bx + 22.86, by)
add_label("SW_5V", bx + 13.97, by)

# L4 = SLO0630H3R3MTT (3.3uH, Isat=12A, Irms=6A, 24mOhm)
add_sym("Device:L", "L4", "3.3uH 12A", bx + 30.48, by, rot=0,
        fp="Inductor_SMD:L_Abracon_ASPI-0630LR", mpn="SLO0630H3R3MTT", lcsc="C207839")
add_wire(bx + 35.56, by, bx + 86.36, by)
add_label("5V", bx + 81.28, by)

# COUT: 5x 10uF 50V 1206 Basic (C52..C56 -> ~40uF effective >= 33uF TI Table 9-2)
for i, cref in enumerate(["C52", "C53", "C54", "C55", "C56"]):
    cx = bx + 38.10 + i * 6.35
    add_sym("Device:C", cref, "10uF 50V", cx, by + 7.62, rot=0,
            fp="Capacitor_SMD:C_1206_3216Metric", mpn="CL31A106KBHNNNE", lcsc="C13585")
    add_wire(cx, by, cx, by + 3.81); add_junc(cx, by)
    add_wire(cx, by + 11.43, cx, by + 15.24); next_gnd(cx, by + 15.24)

# FB divider (33k / 6.2k -> 5.06V) + Feedforward CFF (100pF C59) + RFF (1k R52) per TI Table 9-2
fx = bx + 73.66
add_sym("Device:R", "R50", "33k 1%", fx, by + 6.35, rot=0,
        fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF3302T5E", lcsc="C4216")
add_wire(fx, by, fx, by + 2.54); add_junc(fx, by)
add_sym("Device:R", "R51", "6.2k 1%", fx, by + 16.51, rot=0,
        fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF6201T5E", lcsc="C4260")
add_wire(fx, by + 10.16, fx, by + 12.70); add_junc(fx, by + 11.43)
add_wire(fx, by + 20.32, fx, by + 22.86); next_gnd(fx, by + 22.86)
# CFF (100pF C59) + RFF (1k R52) in parallel with R50
ffx = fx + 7.62
add_wire(fx, by, ffx, by); add_junc(fx, by)
add_wire(ffx, by, ffx, by + 1.27)
add_sym("Device:R", "R52", "1k 1%", ffx, by + 5.08, rot=0,
        fp="Resistor_SMD:R_0603_1608Metric", mpn="0603WAF1001T5E", lcsc="C21190")
add_sym("Device:C", "C59", "100pF 50V", ffx, by + 12.70, rot=0,
        fp="Capacitor_SMD:C_0603_1608Metric", mpn="CL10C101JB8NNNC", lcsc="C14858")
add_wire(ffx, by + 16.51, ffx, by + 19.05)
add_wire(ffx, by + 19.05, fx + 3.81, by + 19.05)
add_wire(fx + 3.81, by + 19.05, fx + 3.81, by + 11.43)
add_wire(fx, by + 11.43, fx + 3.81, by + 11.43)
add_label("FB_5V", fx + 3.81, by + 11.43)
add_wire(bx + 10.16, by + 5.08, bx + 20.32, by + 5.08)
add_label("FB_5V", bx + 12.7, by + 5.08)
add_nc(bx + 10.16, by + 7.62)  # PG unused

# --- OUTPUT SOLDER PADS (PAIRED V + GND): VBAT, 5V, 3.3V, 12V, 9V ---
px, py0 = 355.6, 134.62
add_text("OUTPUT SOLDER PADS, 5 x 2 GRID (2.5mm pads: VBAT 4.5A, 5V 4A/5Apk, 3.3V 1A, 12V 1A, 9V 1A; + row above GND row)", px - 10.16, py0 - 7.62, 1.3)
out_pads = [
    ("TP1", "VBAT 4.5A",  "VOUT", "TPG1", "TestPoint:TestPoint_Pad_2.5x2.5mm"),
    ("TP2", "12V 1A",   "12V",  "TPG2", "TestPoint:TestPoint_Pad_2.5x2.5mm"),
    ("TP3", "9V 1A",    "9V",   "TPG3", "TestPoint:TestPoint_Pad_2.5x2.5mm"),
    ("TP5", "5V 4A",    "5V",   "TPG5", "TestPoint:TestPoint_Pad_2.5x2.5mm"),
    ("TP6", "3.3V 1A",  "3V3",  "TPG6", "TestPoint:TestPoint_Pad_2.5x2.5mm"),
]
for i, (pref, pval, pnet, gref, pfp) in enumerate(out_pads):
    yy = py0 + i * 7.62
    add_sym("Local:SolderPad", pref, pval, px, yy, rot=0, fp=pfp, in_bom=False)
    add_wire(px - 10.16, yy, px - 2.54, yy)
    add_label(pnet, px - 10.16, yy)
    gx = px + 35.56
    add_sym("Local:SolderPad", gref, "GND", gx, yy, rot=0, fp=pfp, in_bom=False)
    add_wire(gx - 5.08, yy, gx - 2.54, yy)
    next_gnd(gx - 5.08, yy)


split_pts = set(juncs) | set(label_pts) | {(41.91, 50.8)}
for x1, y1, x2, y2 in wires:
    split_pts.add((x1, y1))
    split_pts.add((x2, y2))

final_wires = []
for x1, y1, x2, y2 in wires:
    if abs(y1 - y2) < 1e-3:
        lo, hi = min(x1, x2), max(x1, x2)
        mids = sorted({px for px, py in split_pts if abs(py - y1) < 1e-3 and lo + 1e-3 < px < hi - 1e-3})
        pts = [lo] + mids + [hi]
        for a, b in zip(pts, pts[1:]):
            final_wires.append((a, y1, b, y1))
    elif abs(x1 - x2) < 1e-3:
        lo, hi = min(y1, y2), max(y1, y2)
        mids = sorted({py for px, py in split_pts if abs(px - x1) < 1e-3 and lo + 1e-3 < py < hi - 1e-3})
        pts = [lo] + mids + [hi]
        for a, b in zip(pts, pts[1:]):
            final_wires.append((x1, a, x1, b))
    else:
        final_wires.append((x1, y1, x2, y2))

for idx, (x1, y1, x2, y2) in enumerate(final_wires):
    elements.append(f'\t(wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid "{uid(f"fw.{idx}.{x1}.{y1}.{x2}.{y2}")}"))')
for idx, (x, y) in enumerate(sorted(set(juncs))):
    elements.append(f'\t(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid "{uid(f"fj.{idx}.{x}.{y}")}"))')

sch_text = f"""(kicad_sch
	(version 20250114)
	(generator "gen_sch_rev8")
	(generator_version "9.0")
	(uuid "{root_uuid}")
	(paper "A2")
	(title_block
		(title "Flatliner: LTC4368-1 1S-4S LiPo Cutoff Board (Rev 8.4)")
		(date "2026-12-21")
		(rev "8.3")
		(comment 1 "74x35.8mm 2-layer 1oz, One-Sided Top SMD, CERN-OHL-S v2")
		(comment 2 "5V 4A cont/5A pk (LMR51450) | 12/9V 1A (LMR54410) | 3.3V 1A buck (LMR54410) | 6.25A OC")
	)
{LIB_SYMBOLS}
{chr(10).join(elements)}
	(sheet_instances
		(path "/" (page "1"))
	)
)
"""

sch_path = os.path.join(OUT_DIR, "flatliner.kicad_sch")
with open(sch_path, "w") as f:
    f.write(sch_text)
print(f"Wrote {sch_path} ({len(sch_text)} bytes)")
