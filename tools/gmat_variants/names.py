"""Readable names for the GMAT scripts (renamed 9 December 2026). docs/NAMES.md lists old and new names.
GMAT report files keep their old prefixes (set inside each script), so scorers still take the old tag."""
import re


def ph(p): return "phase%02d" % int(p)


RULES = [
    (r"AGAP1_V2_S1E61_a(\d+)_o(\d+)", lambda m: f"altitude_{m[1]}km_{ph(m[2])}"),
    (r"AGAP1_V2_S1E61LT(\d{4})_o(\d+)", lambda m: f"ltan_{m[1]}_{ph(m[2])}"),
    (r"AGAP1_V2_S1E61POS_o(\d+)", lambda m: f"baseline_positions_{ph(m[1])}"),
    (r"AGAP1_V2_S1E61LOS_o(\d+)", lambda m: f"baseline_unlimited_link_{ph(m[1])}"),
    (r"AGAP1_V2_S1E61_o(\d+)", lambda m: f"baseline_{ph(m[1])}"),
    (r"AGAP1_V2_S2E61_o(\d+)", lambda m: f"layout_3eo_one_plane_{ph(m[1])}"),
    (r"AGAP1_V2_S3E61_o(\d+)", lambda m: f"layout_6eo_one_plane_{ph(m[1])}"),
    (r"AGAP1_V2_GSS_o(\d+)", lambda m: f"groundstations_{ph(m[1])}"),
    (r"AGAP1_V2_S1_E6P_a(\d+)_o(\d+)", lambda m: f"serveany55_altitude_{m[1]}km_{ph(m[2])}"),
    (r"AGAP1_V2_S1_E6P_o(\d+)", lambda m: f"serveany55_{ph(m[1])}"),
    (r"AGAP1_V2_S2_E3_o(\d+)", lambda m: f"serveany55_3eo_{ph(m[1])}"),
    (r"AGAP1_V2_S3_E6even_o(\d+)", lambda m: f"serveany55_6eo_even_{ph(m[1])}"),
    (r"AGAP1_V2_A_3EO_trail3", lambda m: "option_a_trailing"),
    (r"AGAP1_V2_B61_6EO_pair3", lambda m: "option_b_pairs_61deg"),
    (r"AGAP1_V2_C61_6EO_hub", lambda m: "option_c_hub_61deg"),
    (r"AGAP1_V2_B_6EO_pair3", lambda m: "option_b_pairs"),
    (r"AGAP1_V2_C_6EO_hub", lambda m: "option_c_hub"),
    (r"AGAP1_V2_D_3EO_hub", lambda m: "option_d_hub_3eo"),
    (r"AGAP1_V2_G_6EO_2planes_trail6", lambda m: "option_g_two_planes"),
    (r"AGAP1_V2_H_6EO_pair3_all750", lambda m: "option_h_all750"),
    (r"AGAP1_V2_SNAPB", lambda m: "positions_option_b"),
    (r"AGAP1_LI20_Companions500_10d", lambda m: "lowinc_companions"),
    (r"AGAP1_LI20_Hub_10d", lambda m: "lowinc_hub"),
    (r"AGAP1_LI20_Ring750_10d", lambda m: "lowinc_ring750"),
    (r"LIFE_F70", lambda m: "disposal_flux70_area1p8"),
    (r"LIFE_F150_A1", lambda m: "disposal_flux150_area1p0"),
    (r"LIFE_F150", lambda m: "disposal_flux150_area1p8"),
    (r"LIFE_F200", lambda m: "disposal_flux200_area1p8"),
]

def new_script(stem):
    """New file stem for an old script stem, or None if it keeps its name."""
    for pat, f in RULES:
        m = re.fullmatch(pat, stem)
        if m:
            return f(m)
    return None
