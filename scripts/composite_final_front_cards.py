#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]

CARD_W = 1484
CARD_H = 1060
OUTER_RADIUS = 64
ART_INSET_X = 42
ART_INSET_Y = 30
OPENING_RADIUS = 40
SILVER = (211, 220, 232)
ART_BOX = (
    ART_INSET_X,
    ART_INSET_Y,
    CARD_W - ART_INSET_X - 1,
    CARD_H - ART_INSET_Y - 1,
)

def palette(
    primary: tuple[int, int, int],
    secondary: tuple[int, int, int],
    dark: tuple[int, int, int],
    accents: list[tuple[int, int, int]] | None = None,
) -> dict[str, tuple[int, int, int] | list[tuple[int, int, int]]]:
    return {
        "primary": primary,
        "secondary": secondary,
        "dark": dark,
        "accents": accents or [primary, secondary, (230, 236, 246)],
    }


PALETTES = {
    "A01": palette((0, 86, 179), (205, 171, 86), (8, 36, 75), [(0, 86, 179), (29, 156, 218), (205, 171, 86), (230, 236, 246)]),
    "A02": palette((196, 18, 48), (17, 32, 72), (7, 18, 45), [(17, 32, 72), (196, 18, 48), (230, 235, 244)]),
    "A03": palette((191, 30, 46), (25, 88, 165), (31, 42, 56), [(186, 190, 196), (191, 30, 46), (25, 88, 165), (245, 247, 250)]),
    "A04": palette((36, 72, 156), (245, 190, 36), (18, 32, 74), [(36, 72, 156), (210, 34, 44), (245, 190, 36), (220, 226, 236)]),
    "A05": palette((3, 47, 89), (30, 151, 143), (8, 30, 55), [(3, 47, 89), (30, 151, 143), (158, 222, 204), (218, 226, 236)]),
    "A06": palette((98, 45, 145), (198, 48, 128), (38, 28, 75), [(98, 45, 145), (198, 48, 128), (0, 139, 176), (220, 226, 238)]),
    "A07": palette((198, 12, 48), (0, 132, 78), (18, 18, 18), [(198, 12, 48), (0, 132, 78), (20, 20, 20), (196, 154, 78), (230, 232, 236)]),
    "A08": palette((92, 24, 52), (202, 174, 156), (43, 18, 35), [(92, 24, 52), (142, 52, 84), (202, 174, 156), (224, 220, 216)]),
    "A09": palette((12, 38, 83), (194, 156, 72), (8, 20, 48), [(12, 38, 83), (194, 156, 72), (244, 232, 206), (216, 224, 236)]),
    "A10": palette((0, 80, 170), (235, 240, 248), (6, 35, 84), [(0, 80, 170), (27, 127, 216), (235, 240, 248)]),
    "A11": palette((15, 35, 82), (200, 16, 46), (8, 22, 50), [(15, 35, 82), (200, 16, 46), (236, 240, 246)]),
    "A12": palette((10, 31, 68), (246, 200, 38), (7, 22, 48), [(10, 31, 68), (246, 200, 38), (236, 240, 246)]),
    "B01": palette((18, 42, 88), (214, 28, 56), (9, 24, 54), [(18, 42, 88), (214, 28, 56), (238, 240, 246)]),
    "B02": palette((0, 156, 222), (240, 246, 250), (6, 72, 112), [(0, 156, 222), (96, 190, 232), (240, 246, 250)]),
    "B03": palette((218, 24, 48), (238, 240, 244), (72, 18, 24), [(218, 24, 48), (238, 240, 244), (190, 198, 210)]),
    "B04": palette((26, 26, 28), (218, 24, 50), (12, 12, 14), [(26, 26, 28), (218, 24, 50), (238, 240, 244)]),
    "B05": palette((0, 112, 114), (0, 155, 140), (8, 58, 60), [(0, 112, 114), (0, 155, 140), (232, 238, 238)]),
    "B06": palette((0, 118, 82), (236, 118, 38), (8, 56, 44), [(0, 118, 82), (236, 118, 38), (238, 244, 240)]),
    "B07": palette((212, 28, 42), (38, 78, 168), (28, 36, 78), [(212, 28, 42), (38, 78, 168), (238, 240, 246)]),
    "B08": palette((204, 24, 38), (238, 240, 244), (24, 24, 26), [(204, 24, 38), (238, 240, 244), (24, 24, 26)]),
    "B09": palette((102, 186, 226), (238, 244, 250), (18, 72, 118), [(102, 186, 226), (238, 244, 250), (168, 210, 236)]),
    "B10": palette((218, 24, 38), (238, 240, 244), (76, 18, 24), [(218, 24, 38), (238, 240, 244), (186, 196, 208)]),
    "B11": palette((22, 22, 24), (238, 240, 244), (8, 8, 10), [(22, 22, 24), (72, 76, 82), (238, 240, 244)]),
    "B12": palette((196, 154, 86), (234, 222, 196), (38, 30, 22), [(196, 154, 86), (234, 222, 196), (38, 30, 22), (212, 216, 220)]),
    "C01": palette((204, 24, 40), (214, 168, 62), (78, 18, 24), [(204, 24, 40), (214, 168, 62), (238, 232, 216)]),
    "C02": palette((0, 86, 168), (214, 28, 46), (6, 42, 88), [(0, 86, 168), (214, 28, 46), (238, 240, 246)]),
    "C03": palette((192, 28, 44), (218, 174, 70), (82, 18, 24), [(192, 28, 44), (218, 174, 70), (238, 232, 216)]),
    "C04": palette((214, 92, 126), (238, 240, 248), (38, 54, 96), [(214, 92, 126), (238, 240, 248), (72, 112, 178)]),
    "C05": palette((90, 46, 142), (208, 164, 62), (38, 24, 72), [(90, 46, 142), (208, 164, 62), (238, 232, 216)]),
    "C06": palette((0, 122, 126), (214, 174, 62), (8, 60, 64), [(0, 122, 126), (214, 174, 62), (232, 238, 236)]),
    "C07": palette((0, 84, 166), (214, 28, 46), (8, 40, 86), [(0, 84, 166), (214, 28, 46), (238, 240, 246)]),
    "C08": palette((0, 112, 174), (0, 154, 154), (8, 54, 88), [(0, 112, 174), (0, 154, 154), (238, 242, 244)]),
    "C09": palette((214, 168, 72), (238, 240, 244), (70, 46, 22), [(214, 168, 72), (238, 240, 244), (30, 96, 156)]),
    "C10": palette((212, 28, 42), (242, 190, 34), (84, 24, 24), [(212, 28, 42), (242, 190, 34), (238, 240, 244)]),
    "C11": palette((218, 24, 40), (238, 240, 244), (82, 18, 24), [(218, 24, 40), (238, 240, 244), (190, 198, 208)]),
    "C12": palette((12, 38, 82), (238, 242, 248), (8, 22, 52), [(12, 38, 82), (238, 242, 248), (84, 112, 160)]),
    "D01": palette((205, 20, 54), (88, 24, 64), (28, 16, 34), [(205, 20, 54), (88, 24, 64), (238, 240, 246)]),
    "D02": palette((10, 62, 126), (210, 32, 48), (8, 28, 64), [(10, 62, 126), (210, 32, 48), (238, 240, 246)]),
    "D03": palette((30, 70, 154), (226, 32, 44), (14, 32, 80), [(30, 70, 154), (226, 32, 44), (238, 240, 246)]),
    "D04": palette((22, 70, 146), (238, 240, 244), (10, 28, 70), [(22, 70, 146), (90, 130, 190), (238, 240, 244)]),
    "D05": palette((0, 124, 78), (44, 112, 172), (8, 54, 52), [(0, 124, 78), (44, 112, 172), (224, 232, 226)]),
    "D06": palette((196, 38, 38), (218, 156, 72), (76, 24, 24), [(196, 38, 38), (218, 156, 72), (238, 226, 204)]),
    "D07": palette((10, 52, 122), (238, 240, 244), (8, 24, 66), [(10, 52, 122), (206, 28, 48), (238, 240, 244)]),
    "D08": palette((218, 24, 42), (238, 240, 244), (82, 18, 26), [(218, 24, 42), (238, 240, 244), (190, 198, 208)]),
    "D09": palette((46, 34, 82), (198, 156, 82), (20, 18, 42), [(46, 34, 82), (198, 156, 82), (232, 224, 210)]),
    "D10": palette((0, 116, 96), (204, 36, 54), (8, 48, 44), [(0, 116, 96), (204, 36, 54), (214, 176, 86), (238, 240, 236)]),
    "D11": palette((0, 84, 168), (70, 170, 220), (6, 38, 88), [(0, 84, 168), (70, 170, 220), (238, 244, 248)]),
    "D12": palette((0, 54, 128), (222, 34, 52), (8, 26, 68), [(0, 54, 128), (222, 34, 52), (240, 190, 42), (238, 240, 246)]),
    "E01": palette((0, 82, 158), (42, 132, 206), (6, 34, 82), [(0, 82, 158), (42, 132, 206), (238, 244, 250)]),
    "E02": palette((7, 35, 96), (246, 206, 42), (6, 20, 58), [(7, 35, 96), (246, 206, 42), (238, 240, 246)]),
    "E03": palette((255, 105, 0), (238, 240, 244), (92, 34, 10), [(255, 105, 0), (238, 240, 244), (34, 34, 34)]),
    "E04": palette((139, 91, 50), (30, 26, 24), (22, 18, 16), [(139, 91, 50), (194, 146, 86), (34, 30, 28), (234, 226, 206)]),
    "E05": palette((214, 24, 42), (238, 240, 244), (78, 18, 24), [(214, 24, 42), (238, 240, 244), (120, 128, 140)]),
    "E06": palette((0, 69, 140), (238, 240, 244), (8, 30, 72), [(0, 69, 140), (38, 104, 178), (238, 240, 244)]),
    "E07": palette((218, 24, 46), (0, 124, 74), (76, 24, 28), [(218, 24, 46), (0, 124, 74), (238, 240, 244)]),
    "E08": palette((218, 24, 42), (238, 240, 244), (82, 18, 24), [(218, 24, 42), (238, 240, 244), (24, 24, 26)]),
    "E09": palette((0, 87, 184), (0, 154, 218), (8, 34, 86), [(0, 87, 184), (0, 154, 218), (238, 244, 250)]),
    "E10": palette((0, 84, 166), (0, 170, 210), (6, 36, 86), [(0, 84, 166), (0, 170, 210), (246, 198, 46), (38, 156, 82), (238, 240, 246)]),
    "E11": palette((0, 70, 142), (238, 240, 244), (8, 30, 72), [(0, 70, 142), (238, 240, 244), (196, 156, 80)]),
    "E12": palette((88, 58, 134), (214, 64, 54), (34, 24, 72), [(88, 58, 134), (214, 64, 54), (238, 174, 52), (238, 240, 246)]),
    "F01": palette((0, 136, 76), (238, 244, 240), (8, 58, 40), [(0, 136, 76), (74, 172, 118), (238, 244, 240)]),
    "F02": palette((214, 28, 46), (238, 240, 244), (78, 18, 24), [(214, 28, 46), (238, 240, 244), (172, 180, 190)]),
    "F03": palette((196, 28, 42), (214, 164, 64), (76, 18, 24), [(196, 28, 42), (214, 164, 64), (238, 240, 244)]),
    "F04": palette((204, 24, 40), (0, 86, 168), (72, 22, 32), [(204, 24, 40), (0, 86, 168), (216, 164, 62), (238, 240, 244)]),
    "F05": palette((204, 24, 42), (216, 166, 62), (78, 18, 26), [(204, 24, 42), (216, 166, 62), (238, 240, 244)]),
    "F06": palette((0, 142, 84), (248, 206, 42), (8, 62, 42), [(0, 142, 84), (248, 206, 42), (238, 244, 240)]),
    "F07": palette((204, 26, 42), (216, 168, 68), (78, 18, 26), [(204, 26, 42), (216, 168, 68), (238, 240, 244)]),
    "F08": palette((245, 126, 32), (28, 28, 30), (76, 38, 18), [(245, 126, 32), (28, 28, 30), (238, 240, 244)]),
    "F09": palette((246, 204, 46), (28, 28, 30), (84, 62, 18), [(246, 204, 46), (28, 28, 30), (238, 240, 246)]),
    "F10": palette((0, 124, 142), (42, 144, 96), (8, 52, 70), [(0, 124, 142), (42, 144, 96), (238, 244, 246)]),
    "F11": palette((92, 190, 220), (214, 28, 48), (8, 58, 90), [(92, 190, 220), (214, 28, 48), (238, 244, 248)]),
    "F12": palette((246, 210, 38), (28, 28, 30), (86, 68, 18), [(246, 210, 38), (28, 28, 30), (238, 240, 244)]),
    "G01": palette((0, 96, 170), (214, 178, 92), (6, 36, 82), [(0, 96, 170), (214, 178, 92), (238, 244, 248)]),
    "G02": palette((0, 128, 92), (238, 244, 240), (8, 60, 46), [(0, 128, 92), (0, 174, 120), (238, 244, 240)]),
    "G03": palette((218, 24, 48), (238, 240, 244), (78, 18, 28), [(218, 24, 48), (238, 240, 244), (42, 56, 72)]),
    "G04": palette((202, 42, 152), (0, 184, 216), (72, 24, 82), [(202, 42, 152), (0, 184, 216), (238, 240, 246)]),
    "G05": palette((0, 86, 164), (214, 28, 48), (8, 38, 84), [(0, 86, 164), (214, 28, 48), (238, 240, 246)]),
    "G06": palette((0, 92, 174), (238, 244, 248), (6, 38, 84), [(0, 92, 174), (50, 144, 210), (238, 244, 248)]),
    "G07": palette((20, 66, 142), (214, 28, 48), (8, 28, 72), [(20, 66, 142), (214, 28, 48), (238, 240, 246)]),
    "G08": palette((0, 118, 184), (214, 168, 72), (8, 50, 86), [(0, 118, 184), (214, 168, 72), (238, 244, 248)]),
    "G09": palette((0, 132, 176), (0, 164, 110), (8, 60, 84), [(0, 132, 176), (0, 164, 110), (238, 244, 248)]),
    "G10": palette((0, 88, 164), (78, 164, 216), (8, 36, 78), [(0, 88, 164), (78, 164, 216), (214, 28, 48), (238, 244, 248)]),
    "G11": palette((186, 142, 72), (238, 240, 244), (60, 44, 24), [(186, 142, 72), (238, 240, 244), (132, 106, 58)]),
    "G12": palette((0, 68, 144), (238, 240, 246), (8, 28, 72), [(0, 68, 144), (88, 136, 196), (238, 240, 246)]),
    "H01": palette((0, 86, 174), (0, 184, 216), (8, 38, 86), [(0, 86, 174), (0, 184, 216), (238, 244, 248)]),
    "H02": palette((86, 54, 38), (0, 158, 170), (26, 22, 20), [(86, 54, 38), (0, 158, 170), (238, 238, 232)]),
    "H03": palette((214, 28, 48), (0, 126, 176), (76, 20, 34), [(214, 28, 48), (0, 126, 176), (238, 240, 246)]),
    "H04": palette((0, 104, 178), (0, 168, 178), (8, 46, 88), [(0, 104, 178), (0, 168, 178), (238, 244, 248)]),
    "H05": palette((0, 116, 112), (214, 34, 54), (8, 52, 54), [(0, 116, 112), (214, 34, 54), (238, 240, 246)]),
    "H06": palette((0, 150, 206), (246, 204, 54), (8, 58, 92), [(0, 150, 206), (246, 204, 54), (238, 244, 248)]),
    "H07": palette((204, 32, 48), (0, 96, 168), (72, 22, 32), [(204, 32, 48), (0, 96, 168), (238, 240, 246)]),
    "H08": palette((0, 118, 178), (42, 190, 210), (8, 50, 84), [(0, 118, 178), (42, 190, 210), (238, 244, 248)]),
    "H09": palette((0, 88, 160), (242, 128, 38), (8, 36, 78), [(0, 88, 160), (0, 132, 98), (242, 128, 38), (238, 244, 248)]),
    "H10": palette((214, 28, 48), (238, 240, 244), (76, 22, 32), [(214, 28, 48), (238, 240, 244), (38, 58, 92)]),
    "H11": palette((38, 118, 78), (82, 164, 118), (18, 58, 42), [(38, 118, 78), (82, 164, 118), (238, 244, 240)]),
    "H12": palette((0, 112, 184), (238, 240, 246), (8, 44, 86), [(0, 112, 184), (78, 166, 216), (238, 240, 246)]),
    "I01": palette((0, 102, 64), (238, 244, 240), (8, 48, 34), [(0, 102, 64), (218, 174, 72), (238, 244, 240)]),
    "I02": palette((0, 118, 78), (214, 28, 48), (8, 54, 42), [(0, 118, 78), (214, 28, 48), (238, 244, 240)]),
    "I03": palette((0, 92, 176), (214, 28, 48), (8, 38, 84), [(0, 92, 176), (214, 28, 48), (238, 244, 248)]),
    "I04": palette((214, 28, 48), (246, 198, 42), (76, 22, 28), [(214, 28, 48), (246, 198, 42), (238, 240, 244)]),
    "I05": palette((238, 138, 34), (246, 204, 54), (86, 42, 18), [(238, 138, 34), (246, 204, 54), (238, 240, 244)]),
    "I06": palette((88, 42, 140), (214, 168, 72), (38, 24, 70), [(88, 42, 140), (214, 168, 72), (238, 240, 244)]),
    "I07": palette((0, 82, 168), (214, 168, 72), (8, 34, 82), [(0, 82, 168), (214, 168, 72), (238, 244, 248)]),
    "I08": palette((0, 102, 178), (214, 28, 48), (8, 42, 86), [(0, 102, 178), (214, 28, 48), (238, 240, 246)]),
    "I09": palette((214, 28, 48), (0, 90, 170), (76, 22, 32), [(214, 28, 48), (0, 90, 170), (238, 240, 246)]),
    "I10": palette((0, 96, 176), (0, 142, 86), (8, 42, 82), [(0, 96, 176), (0, 142, 86), (214, 168, 72), (238, 244, 248)]),
    "I11": palette((0, 128, 78), (238, 240, 244), (8, 54, 42), [(0, 128, 78), (214, 168, 72), (238, 240, 244)]),
    "I12": palette((214, 28, 48), (0, 84, 168), (76, 22, 32), [(214, 28, 48), (0, 84, 168), (238, 240, 246)]),
    "J01": palette((0, 88, 168), (238, 244, 248), (8, 36, 82), [(0, 88, 168), (238, 244, 248), (104, 148, 198)]),
    "J02": palette((0, 118, 74), (214, 168, 72), (8, 50, 38), [(0, 118, 74), (214, 168, 72), (238, 244, 240)]),
    "J03": palette((0, 112, 184), (238, 244, 248), (8, 48, 92), [(0, 112, 184), (88, 170, 220), (238, 244, 248)]),
    "J04": palette((0, 118, 78), (214, 28, 48), (8, 50, 40), [(0, 118, 78), (214, 28, 48), (238, 240, 244)]),
    "J05": palette((96, 42, 150), (242, 126, 36), (42, 22, 74), [(96, 42, 150), (242, 126, 36), (238, 240, 246)]),
    "J06": palette((214, 28, 48), (238, 240, 244), (76, 22, 30), [(214, 28, 48), (238, 240, 244), (174, 182, 194)]),
    "J07": palette((242, 126, 34), (0, 86, 168), (82, 42, 18), [(242, 126, 34), (0, 86, 168), (238, 240, 246)]),
    "J08": palette((214, 28, 48), (0, 86, 168), (76, 22, 32), [(214, 28, 48), (0, 86, 168), (238, 240, 246)]),
    "J09": palette((0, 112, 74), (0, 86, 168), (8, 48, 40), [(0, 112, 74), (0, 86, 168), (238, 244, 240)]),
    "J10": palette((246, 204, 42), (214, 28, 48), (84, 62, 18), [(246, 204, 42), (214, 28, 48), (238, 240, 244)]),
    "J11": palette((242, 126, 36), (0, 92, 176), (82, 42, 18), [(242, 126, 36), (0, 92, 176), (238, 240, 246)]),
    "J12": palette((0, 158, 194), (72, 178, 98), (8, 60, 78), [(0, 158, 194), (72, 178, 98), (238, 244, 246)]),
    "K01": palette((214, 28, 48), (0, 66, 130), (76, 22, 32), [(214, 28, 48), (0, 66, 130), (238, 240, 246)]),
    "K02": palette((0, 96, 170), (214, 28, 48), (8, 38, 82), [(0, 96, 170), (214, 28, 48), (238, 240, 246)]),
    "K03": palette((0, 86, 168), (238, 244, 248), (8, 36, 82), [(0, 86, 168), (238, 244, 248), (88, 142, 204)]),
    "K04": palette((214, 28, 48), (0, 132, 78), (76, 22, 30), [(214, 28, 48), (0, 132, 78), (238, 240, 244)]),
    "K05": palette((0, 76, 150), (214, 28, 48), (8, 32, 76), [(0, 76, 150), (214, 28, 48), (238, 240, 246)]),
    "K06": palette((214, 28, 48), (24, 24, 26), (76, 22, 30), [(214, 28, 48), (24, 24, 26), (238, 240, 244)]),
    "K07": palette((242, 126, 36), (0, 96, 176), (82, 42, 18), [(242, 126, 36), (0, 96, 176), (238, 240, 246)]),
    "K08": palette((12, 38, 82), (246, 204, 42), (8, 22, 52), [(12, 38, 82), (246, 204, 42), (238, 240, 246)]),
    "K09": palette((142, 198, 62), (238, 244, 240), (48, 84, 28), [(142, 198, 62), (238, 244, 240), (92, 132, 64)]),
    "K10": palette((0, 102, 184), (0, 148, 86), (8, 42, 88), [(0, 102, 184), (0, 148, 86), (238, 244, 248)]),
    "K11": palette((96, 42, 150), (246, 204, 42), (42, 22, 74), [(96, 42, 150), (246, 204, 42), (238, 240, 246)]),
    "K12": palette((242, 126, 34), (0, 102, 184), (82, 42, 18), [(242, 126, 34), (0, 102, 184), (238, 240, 246)]),
    "L01": palette((88, 178, 226), (238, 244, 250), (18, 72, 112), [(88, 178, 226), (238, 244, 250), (150, 210, 238)]),
    "L02": palette((0, 78, 150), (214, 28, 48), (8, 34, 76), [(0, 78, 150), (214, 28, 48), (246, 204, 42), (238, 240, 246)]),
    "L03": palette((52, 38, 132), (242, 126, 36), (24, 22, 68), [(52, 38, 132), (242, 126, 36), (238, 240, 246)]),
    "L04": palette((0, 128, 78), (214, 28, 48), (8, 54, 40), [(0, 128, 78), (214, 28, 48), (238, 244, 240)]),
    "L05": palette((246, 204, 42), (0, 86, 168), (84, 62, 18), [(246, 204, 42), (0, 86, 168), (214, 28, 48), (238, 240, 246)]),
    "L06": palette((56, 178, 112), (0, 142, 194), (18, 74, 58), [(56, 178, 112), (0, 142, 194), (238, 244, 246)]),
    "L07": palette((0, 172, 194), (242, 126, 36), (8, 70, 82), [(0, 172, 194), (242, 126, 36), (238, 244, 246)]),
    "L08": palette((0, 86, 168), (0, 148, 86), (8, 36, 82), [(0, 86, 168), (0, 148, 86), (246, 204, 42), (238, 240, 246)]),
    "L09": palette((202, 42, 152), (96, 42, 150), (72, 24, 82), [(202, 42, 152), (96, 42, 150), (238, 240, 246)]),
    "L10": palette((12, 38, 82), (214, 168, 72), (8, 22, 52), [(12, 38, 82), (214, 168, 72), (238, 240, 246)]),
    "L11": palette((0, 156, 210), (42, 190, 170), (8, 60, 86), [(0, 156, 210), (42, 190, 170), (238, 244, 248)]),
    "L12": palette((96, 42, 150), (218, 72, 150), (42, 22, 74), [(96, 42, 150), (218, 72, 150), (238, 240, 246)]),
    "M01": palette((0, 132, 78), (246, 204, 42), (8, 54, 40), [(0, 132, 78), (246, 204, 42), (214, 28, 48), (238, 244, 240)]),
    "M02": palette((214, 28, 48), (24, 24, 26), (76, 22, 30), [(214, 28, 48), (24, 24, 26), (238, 240, 244)]),
    "M03": palette((0, 86, 168), (214, 28, 48), (8, 36, 82), [(0, 86, 168), (214, 28, 48), (0, 132, 78), (246, 204, 42), (238, 240, 246)]),
    "M04": palette((214, 28, 48), (0, 118, 78), (76, 22, 30), [(214, 28, 48), (0, 118, 78), (238, 240, 244)]),
    "M05": palette((214, 28, 48), (0, 132, 78), (76, 22, 30), [(214, 28, 48), (0, 132, 78), (238, 240, 244)]),
    "M06": palette((214, 28, 48), (238, 240, 244), (76, 22, 30), [(214, 28, 48), (238, 240, 244), (174, 182, 194)]),
    "M07": palette((0, 112, 184), (0, 158, 86), (8, 48, 88), [(0, 112, 184), (0, 158, 86), (246, 204, 42), (238, 244, 248)]),
    "M08": palette((0, 128, 122), (238, 244, 240), (8, 54, 54), [(0, 128, 122), (238, 244, 240), (74, 172, 150)]),
    "M09": palette((214, 28, 48), (0, 86, 168), (76, 22, 30), [(214, 28, 48), (0, 86, 168), (238, 240, 246)]),
    "M10": palette((0, 132, 78), (246, 204, 42), (8, 54, 40), [(0, 132, 78), (246, 204, 42), (214, 28, 48), (238, 244, 240)]),
    "M11": palette((0, 112, 184), (246, 204, 42), (8, 48, 88), [(0, 112, 184), (246, 204, 42), (238, 244, 248)]),
    "M12": palette((214, 28, 48), (24, 24, 26), (76, 22, 30), [(214, 28, 48), (24, 24, 26), (238, 240, 244)]),
    "N01": palette((214, 28, 48), (246, 204, 42), (76, 22, 30), [(214, 28, 48), (246, 204, 42), (24, 24, 26), (238, 240, 244)]),
    "N02": palette((0, 132, 78), (214, 28, 48), (8, 54, 40), [(0, 132, 78), (214, 28, 48), (246, 204, 42), (238, 244, 240)]),
    "N03": palette((242, 126, 36), (0, 132, 78), (82, 42, 18), [(242, 126, 36), (0, 132, 78), (238, 240, 244)]),
    "N04": palette((0, 86, 168), (214, 28, 48), (8, 36, 82), [(0, 86, 168), (214, 28, 48), (246, 204, 42), (238, 240, 246)]),
    "N05": palette((0, 132, 78), (246, 204, 42), (8, 54, 40), [(0, 132, 78), (246, 204, 42), (214, 28, 48), (238, 244, 240)]),
    "N06": palette((214, 28, 48), (0, 132, 78), (76, 22, 30), [(214, 28, 48), (0, 132, 78), (24, 24, 26), (238, 240, 244)]),
    "N07": palette((0, 112, 184), (238, 244, 248), (8, 48, 88), [(0, 112, 184), (238, 244, 248), (90, 170, 220)]),
    "N08": palette((214, 28, 48), (0, 132, 78), (76, 22, 30), [(214, 28, 48), (0, 132, 78), (238, 240, 244)]),
    "N09": palette((0, 86, 168), (246, 204, 42), (8, 36, 82), [(0, 86, 168), (246, 204, 42), (214, 28, 48), (238, 240, 246)]),
    "N10": palette((0, 132, 78), (214, 168, 72), (8, 54, 40), [(0, 132, 78), (214, 168, 72), (238, 244, 240)]),
    "N11": palette((0, 86, 168), (214, 168, 72), (8, 36, 82), [(0, 86, 168), (214, 168, 72), (238, 240, 246)]),
    "N12": palette((0, 132, 78), (214, 28, 48), (8, 54, 40), [(0, 132, 78), (214, 28, 48), (238, 240, 244)]),
    "S01": palette((0, 92, 185), (238, 240, 246), (6, 34, 86), [(0, 92, 185), (238, 240, 246), (28, 126, 218)]),
    "S02": palette((232, 96, 150), (96, 178, 160), (58, 34, 74), [(232, 96, 150), (96, 178, 160), (248, 226, 238)]),
    "S03": palette((28, 88, 170), (126, 202, 238), (10, 34, 82), [(28, 88, 170), (126, 202, 238), (238, 244, 250)]),
    "S04": palette((18, 18, 24), (42, 92, 160), (8, 8, 14), [(18, 18, 24), (42, 92, 160), (228, 232, 238)]),
    "S05": palette((218, 24, 42), (238, 240, 244), (78, 18, 24), [(218, 24, 42), (238, 240, 244), (24, 58, 96)]),
    "S06": palette((22, 22, 24), (190, 148, 72), (8, 8, 10), [(22, 22, 24), (190, 148, 72), (238, 232, 216)]),
    "S07": palette((0, 87, 184), (0, 154, 218), (8, 34, 86), [(0, 87, 184), (0, 154, 218), (238, 244, 250)]),
    "S08": palette((246, 204, 46), (0, 120, 196), (84, 62, 18), [(246, 204, 46), (0, 120, 196), (238, 240, 246)]),
    "S09": palette((246, 204, 46), (0, 84, 166), (84, 62, 18), [(246, 204, 46), (0, 84, 166), (238, 240, 246)]),
    "S10": palette((204, 24, 38), (238, 190, 58), (68, 24, 38), [(204, 24, 38), (238, 190, 58), (28, 84, 168), (238, 240, 246)]),
    "S11": palette((12, 38, 82), (238, 242, 248), (8, 22, 52), [(12, 38, 82), (238, 242, 248), (24, 24, 26)]),
    "S12": palette((174, 72, 34), (232, 196, 84), (54, 28, 18), [(174, 72, 34), (232, 196, 84), (24, 24, 24), (238, 232, 216)]),
    "T01": palette((84, 48, 156), (238, 164, 54), (34, 22, 70), [(84, 48, 156), (238, 164, 54), (42, 178, 190), (238, 240, 246)]),
    "T02": palette((0, 104, 204), (238, 240, 246), (8, 42, 96), [(0, 104, 204), (238, 240, 246), (88, 178, 238)]),
    "T03": palette((116, 200, 238), (38, 48, 86), (12, 32, 58), [(116, 200, 238), (38, 48, 86), (238, 240, 246)]),
    "T04": palette((92, 24, 52), (20, 42, 86), (38, 18, 36), [(92, 24, 52), (20, 42, 86), (214, 28, 46), (238, 240, 246)]),
    "T05": palette((198, 12, 48), (0, 132, 78), (18, 18, 18), [(198, 12, 48), (0, 132, 78), (42, 108, 210), (238, 190, 54), (230, 232, 236)]),
    "T06": palette((206, 156, 52), (238, 220, 150), (70, 48, 18), [(206, 156, 52), (238, 220, 150), (0, 80, 170)]),
    "T07": palette((30, 30, 34), (96, 178, 210), (10, 10, 14), [(30, 30, 34), (96, 178, 210), (232, 96, 150), (238, 240, 246)]),
    "T08": palette((246, 204, 46), (214, 36, 46), (84, 62, 18), [(246, 204, 46), (214, 36, 46), (238, 240, 246)]),
    "T09": palette((246, 204, 46), (0, 90, 180), (84, 62, 18), [(246, 204, 46), (0, 90, 180), (238, 240, 246)]),
    "T10": palette((0, 108, 176), (238, 244, 250), (8, 44, 86), [(0, 108, 176), (238, 244, 250), (126, 202, 238)]),
    "T11": palette((12, 42, 88), (238, 190, 54), (8, 24, 54), [(12, 42, 88), (238, 190, 54), (214, 28, 46), (238, 240, 246)]),
    "T12": palette((212, 28, 42), (38, 78, 168), (28, 36, 78), [(212, 28, 42), (38, 78, 168), (238, 190, 54), (238, 240, 246)]),
    "X01": palette((77, 20, 140), (255, 102, 0), (21, 18, 38), [(77, 20, 140), (255, 102, 0), (244, 241, 248)]),
    "X02": palette((53, 28, 21), (255, 181, 0), (20, 16, 13), [(53, 28, 21), (255, 181, 0), (246, 228, 180)]),
    "X03": palette((255, 204, 0), (212, 5, 17), (74, 29, 8), [(255, 204, 0), (212, 5, 17), (255, 243, 168)]),
    "X04": palette((215, 25, 32), (0, 90, 169), (24, 38, 66), [(215, 25, 32), (0, 90, 169), (244, 246, 250)]),
    "X05": palette((92, 24, 52), (183, 146, 130), (37, 16, 28), [(92, 24, 52), (183, 146, 130), (238, 229, 222)]),
    "X06": palette((198, 12, 48), (0, 122, 61), (23, 23, 23), [(198, 12, 48), (0, 122, 61), (244, 244, 241)]),
    "X07": palette((0, 101, 100), (0, 169, 157), (18, 59, 62), [(0, 101, 100), (0, 169, 157), (240, 245, 244)]),
    "X08": palette((107, 182, 223), (213, 31, 42), (18, 57, 84), [(107, 182, 223), (213, 31, 42), (243, 248, 252)]),
    "X09": palette((38, 58, 139), (216, 39, 47), (17, 25, 54), [(38, 58, 139), (216, 39, 47), (242, 226, 236)]),
    "X10": palette((5, 22, 77), (249, 186, 0), (7, 16, 35), [(5, 22, 77), (249, 186, 0), (242, 245, 250)]),
    "X11": palette((215, 25, 32), (242, 243, 245), (76, 17, 23), [(215, 25, 32), (242, 243, 245), (168, 176, 186)]),
    "X12": palette((18, 60, 105), (226, 29, 43), (11, 23, 40), [(18, 60, 105), (226, 29, 43), (242, 245, 250)]),
}

DEFAULT_PALETTE = {
    "primary": (70, 110, 160),
    "secondary": (210, 210, 214),
    "dark": (24, 31, 42),
    "accents": [(70, 110, 160), (210, 210, 214)],
}


def rounded_rect_mask(size: tuple[int, int], box: tuple[int, int, int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle(box, radius=radius, fill=255)
    return mask


def stroke_mask(
    size: tuple[int, int],
    inset: int,
    radius: int,
    width: int,
) -> Image.Image:
    outer = rounded_rect_mask(
        size,
        (inset, inset, size[0] - inset - 1, size[1] - inset - 1),
        radius,
    )
    inner = rounded_rect_mask(
        size,
        (
            inset + width,
            inset + width,
            size[0] - inset - width - 1,
            size[1] - inset - width - 1,
        ),
        max(radius - width, 0),
    )
    return ImageChops.subtract(outer, inner)


def make_brushed_chrome(size: tuple[int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size)
    px = img.load()
    for y in range(h):
        vertical = 0.55 + 0.45 * abs((y / max(h - 1, 1)) - 0.5) * 2
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            edge_boost = max(0, 1 - edge / 95)
            sweep = 0.5 + 0.5 * ((x * 17 + y * 3) % 97) / 96
            value = int(142 + 78 * vertical + 28 * edge_boost + 12 * sweep)
            cool = int(value * 0.96)
            px[x, y] = (min(value + 10, 255), min(value + 8, 255), min(cool + 14, 255), 255)
    return img.filter(ImageFilter.GaussianBlur(0.35))


def make_subtle_foil(size: tuple[int, int], tint: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size)
    px = img.load()
    for y in range(h):
        for x in range(w):
            diagonal = ((x * 9 + y * 13) % 181) / 180
            edge = min(x, y, w - 1 - x, h - 1 - y)
            edge_boost = max(0, 1 - edge / 42)
            color_mix = 0.12 + 0.06 * diagonal
            value = int(196 + 25 * diagonal + 18 * edge_boost)
            r = int(value * (1 - color_mix) + tint[0] * color_mix)
            g = int((value + 2) * (1 - color_mix) + tint[1] * color_mix)
            b = int((value + 6) * (1 - color_mix) + tint[2] * color_mix)
            px[x, y] = (min(r + 5, 255), min(g + 4, 255), min(b + 2, 255), 255)
    return img.filter(ImageFilter.GaussianBlur(0.45))


def blend(a: tuple[int, int, int], b: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    return tuple(int(a[i] * (1 - amount) + b[i] * amount) for i in range(3))


def gradient_color(colors: list[tuple[int, int, int]], position: float) -> tuple[int, int, int]:
    if not colors:
        return (180, 190, 204)
    if len(colors) == 1:
        return colors[0]
    position = position % 1.0
    scaled = position * len(colors)
    index = int(scaled) % len(colors)
    next_index = (index + 1) % len(colors)
    amount = scaled - int(scaled)
    return blend(colors[index], colors[next_index], amount)


def make_airline_rim(
    size: tuple[int, int],
    primary: tuple[int, int, int],
    dark: tuple[int, int, int],
    accents: list[tuple[int, int, int]],
) -> Image.Image:
    w, h = size
    base = blend(dark, primary, 0.32)
    img = Image.new("RGBA", size)
    px = img.load()
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            edge_light = max(0, 1 - edge / 48)
            diagonal = ((x * 7 + y * 11) % 167) / 166
            orbit = ((x / max(w - 1, 1)) * 0.58 + (y / max(h - 1, 1)) * 0.42 + diagonal * 0.08) % 1
            accent = gradient_color(accents, orbit)
            glow = blend(accent, (255, 255, 255), 0.12)
            color_mix = 0.18 + edge_light * 0.30 + diagonal * 0.06
            r, g, b = blend(base, glow, color_mix)
            px[x, y] = (r, g, b, 255)
    return img.filter(ImageFilter.GaussianBlur(0.35))


def chamfer_points(
    inset: int,
    chamfer: int,
    right: int = CARD_W,
    bottom: int = CARD_H,
) -> list[tuple[int, int]]:
    return [
        (inset + chamfer, inset),
        (right - inset - chamfer, inset),
        (right - inset, inset + chamfer),
        (right - inset, bottom - inset - chamfer),
        (right - inset - chamfer, bottom - inset),
        (inset + chamfer, bottom - inset),
        (inset, bottom - inset - chamfer),
        (inset, inset + chamfer),
        (inset + chamfer, inset),
    ]


def draw_polyline(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[int, int]],
    fill: tuple[int, int, int, int],
    width: int,
) -> None:
    for start, end in zip(points, points[1:]):
        draw.line((start, end), fill=fill, width=width)


def paste_masked(base: Image.Image, layer: Image.Image, mask: Image.Image) -> None:
    base.alpha_composite(Image.composite(layer, Image.new("RGBA", base.size, (0, 0, 0, 0)), mask))


def draw_accent_stroke(
    draw: ImageDraw.ImageDraw,
    inset: int,
    radius: int,
    color: tuple[int, int, int],
    width: int,
) -> None:
    draw.rounded_rectangle(
        (inset, inset, CARD_W - inset - 1, CARD_H - inset - 1),
        radius=radius,
        outline=color + (235,),
        width=width,
    )


def build_border_overlay(card_id: str) -> Image.Image:
    palette = PALETTES.get(card_id, DEFAULT_PALETTE)
    overlay = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))

    card_mask = rounded_rect_mask((CARD_W, CARD_H), (0, 0, CARD_W - 1, CARD_H - 1), OUTER_RADIUS)
    opening_mask = rounded_rect_mask(
        (CARD_W, CARD_H),
        ART_BOX,
        OPENING_RADIUS,
    )
    rim_mask = ImageChops.subtract(card_mask, opening_mask)

    rim = make_airline_rim((CARD_W, CARD_H), palette["primary"], palette["dark"], palette.get("accents", [palette["primary"]]))
    paste_masked(overlay, rim, rim_mask)

    draw = ImageDraw.Draw(overlay)

    draw.rounded_rectangle((1, 1, CARD_W - 2, CARD_H - 2), radius=63, outline=(8, 12, 19, 235), width=3)
    draw.rounded_rectangle((5, 5, CARD_W - 6, CARD_H - 6), radius=60, outline=SILVER + (210,), width=2)
    draw.rounded_rectangle((11, 11, CARD_W - 12, CARD_H - 12), radius=55, outline=blend(palette["primary"], SILVER, 0.45) + (125,), width=1)
    draw.rounded_rectangle(
        (ART_INSET_X - 5, ART_INSET_Y - 5, CARD_W - ART_INSET_X + 4, CARD_H - ART_INSET_Y + 4),
        radius=OPENING_RADIUS + 4,
        outline=blend(palette["dark"], (0, 0, 0), 0.25) + (220,),
        width=3,
    )
    return overlay

# Card row schema:
# (card_id, slug, name, local_name, country_name, country_local_name)
# - local_name: official local brand wording, meaning how people in the
#   airline's home market normally refer to the airline.
# - country_local_name: domestic official written form of the country or home
#   territory name, using the country's own official language/script.
CARDS = [
    ("A01", "united-airlines", "United Airlines", "United Airlines", "United States", "United States"),
    ("A02", "delta-air-lines", "Delta Air Lines", "Delta Air Lines", "United States", "United States"),
    ("A03", "american-airlines", "American Airlines", "American Airlines", "United States", "United States"),
    ("A04", "southwest-airlines", "Southwest Airlines", "Southwest Airlines", "United States", "United States"),
    ("A05", "alaska-airlines", "Alaska Airlines", "Alaska Airlines", "United States", "United States"),
    ("A06", "hawaiian-airlines", "Hawaiian Airlines", "Hawaiian Airlines", "United States", "United States"),
    ("A07", "emirates", "Emirates", "طيران الإمارات", "United Arab Emirates", "الإمارات العربية المتحدة"),
    ("A08", "qatar-airways", "Qatar Airways", "الخطوط الجوية القطرية", "Qatar", "قطر"),
    ("A09", "singapore-airlines", "Singapore Airlines", "Singapore Airlines", "Singapore", "Singapore"),
    ("A10", "all-nippon-airways", "All Nippon Airways", "全日本空輸", "Japan", "日本"),
    ("A11", "british-airways", "British Airways", "British Airways", "United Kingdom", "United Kingdom"),
    ("A12", "lufthansa", "Lufthansa", "Lufthansa", "Germany", "Deutschland"),
    ("B01", "air-france", "Air France", "Air France", "France", "France"),
    ("B02", "klm", "KLM Royal Dutch Airlines", "KLM", "Netherlands", "Nederland"),
    ("B03", "turkish-airlines", "Turkish Airlines", "Türk Hava Yolları", "Turkey", "Türkiye"),
    ("B04", "air-canada", "Air Canada", "Air Canada", "Canada", "Canada"),
    ("B05", "cathay-pacific", "Cathay Pacific", "國泰航空", "Hong Kong", "香港"),
    ("B06", "eva-air", "EVA Air", "長榮航空", "Taiwan", "台灣"),
    ("B07", "china-eastern-airlines", "China Eastern Airlines", "中国东方航空", "China", "中国"),
    ("B08", "japan-airlines", "Japan Airlines", "日本航空", "Japan", "日本"),
    ("B09", "korean-air", "Korean Air", "대한항공", "South Korea", "대한민국"),
    ("B10", "qantas", "Qantas", "Qantas", "Australia", "Australia"),
    ("B11", "air-new-zealand", "Air New Zealand", "Araraurangi Air New Zealand", "New Zealand", "Aotearoa"),
    ("B12", "etihad-airways", "Etihad Airways", "الاتحاد للطيران", "United Arab Emirates", "الإمارات العربية المتحدة"),
    ("C01", "air-china", "Air China", "中国国际航空", "China", "中国"),
    ("C02", "china-southern-airlines", "China Southern Airlines", "中国南方航空", "China", "中国"),
    ("C03", "hainan-airlines", "Hainan Airlines", "海南航空", "China", "中国"),
    ("C04", "china-airlines", "China Airlines", "中華航空", "Taiwan", "台灣"),
    ("C05", "thai-airways", "Thai Airways", "การบินไทย", "Thailand", "ประเทศไทย"),
    ("C06", "vietnam-airlines", "Vietnam Airlines", "Hãng hàng không Quốc gia Việt Nam", "Vietnam", "Việt Nam"),
    ("C07", "malaysia-airlines", "Malaysia Airlines", "Malaysia Airlines", "Malaysia", "Malaysia"),
    ("C08", "garuda-indonesia", "Garuda Indonesia", "Garuda Indonesia", "Indonesia", "Indonesia"),
    ("C09", "royal-brunei-airlines", "Royal Brunei Airlines", "Penerbangan Diraja Brunei", "Brunei", "Negara Brunei Darussalam"),
    ("C10", "iberia", "Iberia", "Iberia", "Spain", "España"),
    ("C11", "swiss", "SWISS", "SWISS", "Switzerland", "Schweiz / Suisse / Svizzera / Svizra"),
    ("C12", "finnair", "Finnair", "Finnair", "Finland", "Suomi"),
    ("D01", "virgin-atlantic", "Virgin Atlantic", "Virgin Atlantic", "United Kingdom", "United Kingdom"),
    ("D02", "aeromexico", "Aeroméxico", "Aeroméxico", "Mexico", "México"),
    ("D03", "latam-airlines", "LATAM Airlines", "LATAM Airlines", "Chile", "Chile"),
    ("D04", "sas-scandinavian-airlines", "SAS Scandinavian Airlines", "SAS Scandinavian Airlines", "Denmark", "Danmark"),
    ("D05", "saudia", "Saudia", "الخطوط السعودية", "Saudi Arabia", "المملكة العربية السعودية"),
    ("D06", "air-india", "Air India", "एअर इंडिया", "India", "भारत"),
    ("D07", "lot-polish-airlines", "LOT Polish Airlines", "Polskie Linie Lotnicze LOT", "Poland", "Polska"),
    ("D08", "austrian-airlines", "Austrian Airlines", "Austrian Airlines", "Austria", "Österreich"),
    ("D09", "royal-jordanian", "Royal Jordanian", "الملكية الأردنية", "Jordan", "الأردن"),
    ("D10", "oman-air", "Oman Air", "الطيران العماني", "Oman", "عُمان"),
    ("D11", "xiamenair", "XiamenAir", "厦门航空", "China", "中国"),
    ("D12", "philippine-airlines", "Philippine Airlines", "Philippine Airlines", "Philippines", "Pilipinas"),
    ("E01", "indigo", "IndiGo", "इंडिगो", "India", "भारत"),
    ("E02", "ryanair", "Ryanair", "Ryanair", "Ireland", "Éire"),
    ("E03", "easyjet", "easyJet", "easyJet", "United Kingdom", "United Kingdom"),
    ("E04", "starlux-airlines", "STARLUX Airlines", "星宇航空", "Taiwan", "台灣"),
    ("E05", "avianca", "Avianca", "Avianca", "Colombia", "Colombia"),
    ("E06", "copa-airlines", "Copa Airlines", "Copa Airlines", "Panama", "Panamá"),
    ("E07", "tap-air-portugal", "TAP Air Portugal", "TAP Air Portugal", "Portugal", "Portugal"),
    ("E08", "airasia", "AirAsia", "AirAsia", "Malaysia", "Malaysia"),
    ("E09", "jetblue", "JetBlue", "JetBlue", "United States", "United States"),
    ("E10", "azul-brazilian-airlines", "Azul Brazilian Airlines", "Azul Linhas Aéreas", "Brazil", "Brasil"),
    ("E11", "egyptair", "Egyptair", "مصر للطيران", "Egypt", "مصر"),
    ("E12", "asiana-airlines", "Asiana Airlines", "아시아나항공", "South Korea", "대한민국"),
    ("F01", "frontier-airlines", "Frontier Airlines", "Frontier Airlines", "United States", "United States"),
    ("F02", "virgin-australia", "Virgin Australia", "Virgin Australia", "Australia", "Australia"),
    ("F03", "shenzhen-airlines", "Shenzhen Airlines", "深圳航空", "China", "中国"),
    ("F04", "sichuan-airlines", "Sichuan Airlines", "四川航空", "China", "中国"),
    ("F05", "juneyao-airlines", "Juneyao Airlines", "吉祥航空", "China", "中国"),
    ("F06", "spring-airlines", "Spring Airlines", "春秋航空", "China", "中国"),
    ("F07", "hong-kong-airlines", "Hong Kong Airlines", "香港航空", "Hong Kong", "香港"),
    ("F08", "jetstar", "Jetstar", "Jetstar", "Australia", "Australia"),
    ("F09", "scoot", "Scoot", "Scoot", "Singapore", "Singapore"),
    ("F10", "westjet", "WestJet", "WestJet", "Canada", "Canada"),
    ("F11", "tui-airways", "TUI Airways", "TUI Airways", "United Kingdom", "United Kingdom"),
    ("F12", "spirit-airlines", "Spirit Airlines", "Spirit Airlines", "United States", "United States"),
    ("G01", "ita-airways", "ITA Airways", "ITA Airways", "Italy", "Italia"),
    ("G02", "aer-lingus", "Aer Lingus", "Aer Lingus", "Ireland", "Éire"),
    ("G03", "norwegian", "Norwegian", "Norwegian", "Norway", "Norge"),
    ("G04", "wizz-air", "Wizz Air", "Wizz Air", "Hungary", "Magyarország"),
    ("G05", "croatia-airlines", "Croatia Airlines", "Croatia Airlines", "Croatia", "Hrvatska"),
    ("G06", "aegean-airlines", "Aegean Airlines", "Αεροπορία Αιγαίου", "Greece", "Ελλάδα"),
    ("G07", "aeroflot", "Aeroflot", "Аэрофлот", "Russia", "Россия"),
    ("G08", "air-astana", "Air Astana", "Эйр Астана", "Kazakhstan", "Қазақстан"),
    ("G09", "uzbekistan-airways", "Uzbekistan Airways", "Oʻzbekiston Havo Yoʻllari", "Uzbekistan", "Oʻzbekiston"),
    ("G10", "azerbaijan-airlines", "Azerbaijan Airlines", "Azərbaycan Hava Yolları", "Azerbaijan", "Azərbaycan"),
    ("G11", "gulf-air", "Gulf Air", "طيران الخليج", "Bahrain", "البحرين"),
    ("G12", "el-al", "EL AL", "אל על", "Israel", "ישראל"),
    ("H01", "air-tahiti-nui", "Air Tahiti Nui", "Air Tahiti Nui", "French Polynesia", "Polynésie française"),
    ("H02", "fiji-airways", "Fiji Airways", "Fiji Airways", "Fiji", "Viti"),
    ("H03", "air-mauritius", "Air Mauritius", "Air Mauritius", "Mauritius", "Maurice"),
    ("H04", "air-seychelles", "Air Seychelles", "Air Seychelles", "Seychelles", "Sesel"),
    ("H05", "caribbean-airlines", "Caribbean Airlines", "Caribbean Airlines", "Trinidad and Tobago", "Trinidad and Tobago"),
    ("H06", "bahamasair", "Bahamasair", "Bahamasair", "Bahamas", "The Bahamas"),
    ("H07", "cayman-airways", "Cayman Airways", "Cayman Airways", "Cayman Islands", "Cayman Islands"),
    ("H08", "maldivian", "Maldivian", "Maldivian", "Maldives", "ދިވެހިރާއްޖެ"),
    ("H09", "srilankan-airlines", "SriLankan Airlines", "SriLankan Airlines", "Sri Lanka", "ශ්‍රී ලංකාව"),
    ("H10", "air-malta", "Air Malta", "Air Malta", "Malta", "Malta"),
    ("H11", "cyprus-airways", "Cyprus Airways", "Cyprus Airways", "Cyprus", "Κύπρος / Kıbrıs"),
    ("H12", "corsair", "Corsair", "Corsair", "France", "France"),
    ("I01", "pakistan-international-airlines", "Pakistan International Airlines", "پاکستان انٹرنیشنل ایئر لائنز", "Pakistan", "پاکستان"),
    ("I02", "biman-bangladesh-airlines", "Biman Bangladesh Airlines", "বিমান বাংলাদেশ এয়ারলাইন্স", "Bangladesh", "বাংলাদেশ"),
    ("I03", "miat-mongolian-airlines", "MIAT Mongolian Airlines", "МИАТ Монголын Иргэний Агаарын Тээвэр", "Mongolia", "Монгол"),
    ("I04", "buddha-air", "Buddha Air", "Buddha Air", "Nepal", "नेपाल"),
    ("I05", "drukair", "Drukair", "འབྲུག་མཁའ་འགྲུལ", "Bhutan", "འབྲུག"),
    ("I06", "air-cambodia", "Air Cambodia", "Air Cambodia", "Cambodia", "កម្ពុជា"),
    ("I07", "lao-airlines", "Lao Airlines", "ການບິນລາວ", "Laos", "ລາວ"),
    ("I08", "myanmar-airways-international", "Myanmar Airways International", "Myanmar Airways International", "Myanmar", "မြန်မာ"),
    ("I09", "avia-traffic-company", "Avia Traffic Company", "Avia Traffic Company", "Kyrgyzstan", "Кыргызстан"),
    ("I10", "somon-air", "Somon Air", "Сомон Эйр", "Tajikistan", "Тоҷикистон"),
    ("I11", "turkmenistan-airlines", "Turkmenistan Airlines", "Türkmenhowaýollary", "Turkmenistan", "Türkmenistan"),
    ("I12", "air-koryo", "Air Koryo", "고려항공", "North Korea", "조선"),
    ("J01", "mahan-air", "Mahan Air", "هواپیمایی ماهان", "Iran", "ایران"),
    ("J02", "iraqi-airways", "Iraqi Airways", "الخطوط الجوية العراقية", "Iraq", "العراق"),
    ("J03", "kuwait-airways", "Kuwait Airways", "الخطوط الجوية الكويتية", "Kuwait", "الكويت"),
    ("J04", "middle-east-airlines", "Middle East Airlines", "طيران الشرق الأوسط", "Lebanon", "لبنان"),
    ("J05", "flyone-armenia", "FlyOne Armenia", "FlyOne Armenia", "Armenia", "Հայաստան"),
    ("J06", "georgian-airways", "Georgian Airways", "ჯორჯიან ეარვეისი", "Georgia", "საქართველო"),
    ("J07", "kam-air", "Kam Air", "کام ایر", "Afghanistan", "افغانستان"),
    ("J08", "yemenia", "Yemenia", "اليمنية", "Yemen", "اليمن"),
    ("J09", "syrian-air", "Syrian Air", "السورية للطيران", "Syria", "سوريا"),
    ("J10", "pegasus-airlines", "Pegasus Airlines", "Pegasus Hava Yolları", "Turkey", "Türkiye"),
    ("J11", "arkia", "Arkia", "ארקיע", "Israel", "ישראל"),
    ("J12", "flynas", "flynas", "طيران ناس", "Saudi Arabia", "المملكة العربية السعودية"),
    ("K01", "brussels-airlines", "Brussels Airlines", "Brussels Airlines", "Belgium", "België / Belgique / Belgien"),
    ("K02", "luxair", "Luxair", "Luxair", "Luxembourg", "Lëtzebuerg"),
    ("K03", "tarom", "TAROM", "TAROM", "Romania", "România"),
    ("K04", "bulgaria-air", "Bulgaria Air", "България Ер", "Bulgaria", "България"),
    ("K05", "air-serbia", "Air Serbia", "Ер Србија", "Serbia", "Србија"),
    ("K06", "air-albania", "Air Albania", "Air Albania", "Albania", "Shqipëria"),
    ("K07", "smartwings", "Smartwings", "Smartwings", "Czechia", "Česko"),
    ("K08", "icelandair", "Icelandair", "Icelandair", "Iceland", "Ísland"),
    ("K09", "airbaltic", "airBaltic", "airBaltic", "Latvia", "Latvija"),
    ("K10", "belavia", "Belavia", "Белавиа", "Belarus", "Беларусь"),
    ("K11", "hisky", "HiSky", "HiSky", "Moldova", "Moldova"),
    ("K12", "skyup-airlines", "SkyUp Airlines", "SkyUp Airlines", "Ukraine", "Україна"),
    ("L01", "aerolineas-argentinas", "Aerolíneas Argentinas", "Aerolíneas Argentinas", "Argentina", "Argentina"),
    ("L02", "boliviana-de-aviacion", "Boliviana de Aviación", "Boliviana de Aviación", "Bolivia", "Bolivia"),
    ("L03", "jetsmart-peru", "JetSMART Peru", "JetSMART Peru", "Peru", "Perú"),
    ("L04", "surinam-airways", "Surinam Airways", "Surinam Airways", "Suriname", "Suriname"),
    ("L05", "conviasa", "Conviasa", "Conviasa", "Venezuela", "Venezuela"),
    ("L06", "arajet", "Arajet", "Arajet", "Dominican Republic", "República Dominicana"),
    ("L07", "intercaribbean-airways", "interCaribbean Airways", "interCaribbean Airways", "Turks and Caicos Islands", "Turks and Caicos Islands"),
    ("L08", "liat-air", "Liat Air", "Liat Air", "Antigua and Barbuda", "Antigua and Barbuda"),
    ("L09", "sky-airline-chile", "SKY Airline Chile", "SKY Airline Chile", "Chile", "Chile"),
    ("L10", "porter-airlines", "Porter Airlines", "Porter Airlines", "Canada", "Canada"),
    ("L11", "breeze-airways", "Breeze Airways", "Breeze Airways", "United States", "United States"),
    ("L12", "volaris", "Volaris", "Volaris", "Mexico", "México"),
    ("M01", "ethiopian-airlines", "Ethiopian Airlines", "የኢትዮጵያ አየር መንገድ", "Ethiopia", "ኢትዮጵያ"),
    ("M02", "kenya-airways", "Kenya Airways", "Kenya Airways", "Kenya", "Kenya"),
    ("M03", "south-african-airways", "South African Airways", "South African Airways", "South Africa", "South Africa"),
    ("M04", "royal-air-maroc", "Royal Air Maroc", "الخطوط الملكية المغربية", "Morocco", "المغرب"),
    ("M05", "air-algerie", "Air Algérie", "الخطوط الجوية الجزائرية", "Algeria", "الجزائر"),
    ("M06", "tunisair", "Tunisair", "الخطوط التونسية", "Tunisia", "تونس"),
    ("M07", "air-tanzania", "Air Tanzania", "Air Tanzania", "Tanzania", "Tanzania"),
    ("M08", "air-peace", "Air Peace", "Air Peace", "Nigeria", "Nigeria"),
    ("M09", "africa-world-airlines", "Africa World Airlines", "Africa World Airlines", "Ghana", "Ghana"),
    ("M10", "air-senegal", "Air Senegal", "Air Sénégal", "Senegal", "Sénégal"),
    ("M11", "rwandair", "RwandAir", "RwandAir", "Rwanda", "Rwanda"),
    ("M12", "taag-angola-airlines", "TAAG Angola Airlines", "TAAG Angola Airlines", "Angola", "Angola"),
    ("N01", "uganda-airlines", "Uganda Airlines", "Uganda Airlines", "Uganda", "Uganda"),
    ("N02", "camair-co", "Camair-Co", "Camair-Co", "Cameroon", "Cameroun"),
    ("N03", "air-cote-divoire", "Air Côte d'Ivoire", "Air Côte d'Ivoire", "Côte d'Ivoire", "Côte d'Ivoire"),
    ("N04", "flynamibia", "FlyNamibia", "FlyNamibia", "Namibia", "Namibia"),
    ("N05", "air-zimbabwe", "Air Zimbabwe", "Air Zimbabwe", "Zimbabwe", "Zimbabwe"),
    ("N06", "lam-mozambique-airlines", "LAM Mozambique Airlines", "LAM - Linhas Aéreas de Moçambique", "Mozambique", "Moçambique"),
    ("N07", "air-botswana", "Air Botswana", "Air Botswana", "Botswana", "Botswana"),
    ("N08", "madagascar-airlines", "Madagascar Airlines", "Madagascar Airlines", "Madagascar", "Madagasikara"),
    ("N09", "cabo-verde-airlines", "Cabo Verde Airlines", "Cabo Verde Airlines", "Cabo Verde", "Cabo Verde"),
    ("N10", "mauritania-airlines", "Mauritania Airlines", "الموريتانية للطيران", "Mauritania", "موريتانيا"),
    ("N11", "asky-airlines", "ASKY Airlines", "ASKY Airlines", "Togo", "Togo"),
    ("N12", "ceiba-intercontinental", "Ceiba Intercontinental", "Ceiba Intercontinental", "Equatorial Guinea", "Guinea Ecuatorial"),
    ("S01", "ana-star-wars", "All Nippon Airways", "全日本空輸", "Japan", "日本"),
    ("S02", "eva-air-hello-kitty", "EVA Air", "長榮航空", "Taiwan", "台灣"),
    ("S03", "westjet-winter", "WestJet", "WestJet", "Canada", "Canada"),
    ("S04", "alaska-star-wars", "Alaska Airlines", "Alaska Airlines", "United States", "United States"),
    ("S05", "brussels-tintin", "Brussels Airlines", "Brussels Airlines", "Belgium", "België / Belgique / Belgien"),
    ("S06", "air-new-zealand-hobbit", "Air New Zealand", "Araraurangi Air New Zealand", "New Zealand", "Aotearoa"),
    ("S07", "jetblue-nintendo", "JetBlue", "JetBlue", "United States", "United States"),
    ("S08", "china-airlines-pikachu", "China Airlines", "中華航空", "Taiwan", "台灣"),
    ("S09", "scoot-entertainment", "Scoot", "Scoot", "Singapore", "Singapore"),
    ("S10", "jal-disney", "Japan Airlines", "日本航空", "Japan", "日本"),
    ("S11", "finnair-marimekko", "Finnair", "Finnair", "Finland", "Suomi"),
    ("S12", "qantas-indigenous-art", "Qantas", "Qantas", "Australia", "Australia"),
    ("T01", "brussels-tomorrowland", "Brussels Airlines", "Brussels Airlines", "Belgium", "België / Belgique / Belgien"),
    ("T02", "brussels-smurfs", "Brussels Airlines", "Brussels Airlines", "Belgium", "België / Belgique / Belgien"),
    ("T03", "etihad-manchester-city", "Etihad Airways", "الاتحاد للطيران", "United Arab Emirates", "الإمارات العربية المتحدة"),
    ("T04", "qatar-psg", "Qatar Airways", "الخطوط الجوية القطرية", "Qatar", "قطر"),
    ("T05", "emirates-expo", "Emirates", "طيران الإمارات", "United Arab Emirates", "الإمارات العربية المتحدة"),
    ("T06", "ana-c3po", "All Nippon Airways", "全日本空輸", "Japan", "日本"),
    ("T07", "eva-badtz-maru", "EVA Air", "長榮航空", "Taiwan", "台灣"),
    ("T08", "tway-entertainment", "T'way Air", "티웨이항공", "South Korea", "대한민국"),
    ("T09", "skymark-mascot", "Skymark Airlines", "スカイマーク", "Japan", "日本"),
    ("T10", "airdo-rokon", "AIRDO", "エア・ドゥ", "Japan", "日本"),
    ("T11", "alaska-disneyland", "Alaska Airlines", "Alaska Airlines", "United States", "United States"),
    ("T12", "china-eastern-disney", "China Eastern Airlines", "中国东方航空", "China", "中国"),
]

UI_DIR = ROOT / "assets" / "ui"
BACKGROUND_DIR = ROOT / "assets" / "card-front-backgrounds"
BACKGROUND_PROMPT_DIR = ROOT / "assets" / "card-front-background-prompts"
OUTPUT_DIR = ROOT / "assets" / "card-front-final"
ALLIANCE_SVG_DIR = UI_DIR / "alliance-svg"
COUNTRY_SVG_DIR = UI_DIR / "country-svg"
AIRLINE_SVG_DIR = UI_DIR / "airline-svg"
CACHE_DIR = UI_DIR / ".cache"
MAGICK = Path("/opt/miniconda3/bin/magick")

ART_X = ART_INSET_X
ART_Y = ART_INSET_Y
ART_W = ART_BOX[2] - ART_BOX[0] + 1
ART_H = ART_BOX[3] - ART_BOX[1] + 1
FONT_ART = "/System/Library/Fonts/Optima.ttc"
FONT_REGULAR = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_LOCAL = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
FONT_LOCAL_FALLBACKS = [
    FONT_LOCAL,
    "/System/Library/Fonts/Supplemental/Bangla MN.ttc",
    "/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc",
    "/System/Library/Fonts/Supplemental/Khmer Sangam MN.ttf",
    "/System/Library/Fonts/Supplemental/Lao Sangam MN.ttf",
    "/System/Library/Fonts/Supplemental/Myanmar MN.ttc",
    "/System/Library/Fonts/Supplemental/Sinhala MN.ttc",
    "/System/Library/Fonts/Supplemental/NotoSansThaana-Regular.ttf",
    "/System/Library/Fonts/Supplemental/KefaIII.ttf",
    "/System/Library/Fonts/Supplemental/Kokonor.ttf",
    "/System/Library/Fonts/SFGeorgian.ttf",
    "/System/Library/Fonts/SFArmenian.ttf",
    "/System/Library/Fonts/SFArabic.ttf",
    "/System/Library/Fonts/SFHebrew.ttf",
    "/System/Library/Fonts/NotoSansArmenian.ttc",
    "/System/Library/Fonts/NotoSansMyanmar.ttc",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Supplemental/AppleGothic.ttf",
]
FOOTER_GRAY = (198, 204, 212, 222)
TEXT_WHITE = (243, 247, 251, 238)
TEXT_SECONDARY = (232, 238, 245, 226)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


_CMAP_CACHE: dict[str, set[int]] = {}


def font_cmap(path: str) -> set[int]:
    if path not in _CMAP_CACHE:
        cmap: set[int] = set()
        try:
            ttf = TTFont(path, fontNumber=0)
            for table in ttf["cmap"].tables:
                cmap.update(table.cmap.keys())
        except Exception:
            cmap = set()
        _CMAP_CACHE[path] = cmap
    return _CMAP_CACHE[path]


def font_supports(path: str, char: str) -> bool:
    if char.isspace():
        return True
    return ord(char) in font_cmap(path)


def local_font_for_char(char: str) -> str:
    for path in FONT_LOCAL_FALLBACKS:
        if Path(path).exists() and font_supports(path, char):
            return path
    return FONT_LOCAL


def local_text_runs(text: str) -> list[tuple[str, str]]:
    runs: list[tuple[str, str]] = []
    current_path = ""
    current_text = ""
    for char in text:
        path = current_path if char.isspace() and current_path else local_font_for_char(char)
        if path == current_path:
            current_text += char
        else:
            if current_text:
                runs.append((current_path, current_text))
            current_path = path
            current_text = char
    if current_text:
        runs.append((current_path, current_text))
    return runs


def local_text_size(draw: ImageDraw.ImageDraw, text: str, size: int) -> tuple[int, int, int]:
    width = 0
    top = 0
    bottom = 0
    first = True
    for path, run in local_text_runs(text):
        bbox = draw.textbbox((0, 0), run, font=font(path, size))
        width += bbox[2] - bbox[0]
        if first:
            top, bottom = bbox[1], bbox[3]
            first = False
        else:
            top = min(top, bbox[1])
            bottom = max(bottom, bbox[3])
    return width, bottom - top, top


def local_text_metrics(text: str, size: int) -> tuple[int, int]:
    ascent = 0
    descent = 0
    for path, _run in local_text_runs(text):
        run_ascent, run_descent = font(path, size).getmetrics()
        ascent = max(ascent, run_ascent)
        descent = max(descent, run_descent)
    return ascent, descent


def fit_local_font_size(text: str, size: int, max_width: int) -> int:
    draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    while size > 16:
        width, _, _ = local_text_size(draw, text, size)
        if width <= max_width:
            return size
        size -= 2
    return size


def draw_local_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    size: int,
    fill: tuple[int, int, int, int],
) -> None:
    x, y = xy
    for path, run in local_text_runs(text):
        run_font = font(path, size)
        draw.text((x, y), run, font=run_font, fill=fill)
        bbox = draw.textbbox((0, 0), run, font=run_font)
        x += bbox[2] - bbox[0]


def fit_font(path: str, text: str, size: int, max_width: int) -> ImageFont.FreeTypeFont:
    while size > 16:
        candidate = font(path, size)
        bbox = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=candidate)
        if bbox[2] - bbox[0] <= max_width:
            return candidate
        size -= 2
    return font(path, size)


def text_size(draw: ImageDraw.ImageDraw, text: str, font_obj: ImageFont.FreeTypeFont) -> tuple[int, int, int]:
    bbox = draw.textbbox((0, 0), text, font=font_obj)
    return bbox[2] - bbox[0], bbox[3] - bbox[1], bbox[1]


def baseline_y(font_obj: ImageFont.FreeTypeFont, baseline: int) -> int:
    ascent, _ = font_obj.getmetrics()
    return baseline - ascent


def fit_country_fonts(
    draw: ImageDraw.ImageDraw,
    country_name: str,
    country_local_name: str,
    max_width: int,
    size: int = 22,
) -> tuple[ImageFont.FreeTypeFont, int]:
    separator = " / "
    while size > 16:
        country_font = font(FONT_ART, size)
        country_w, _, _ = text_size(draw, country_name, country_font)
        local_w, _, _ = local_text_size(draw, f"{separator}{country_local_name}", size)
        if country_w + local_w <= max_width:
            return country_font, size
        size -= 2
    return font(FONT_ART, size), size


def draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font_obj: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
) -> None:
    draw.text(xy, text, font=font_obj, fill=fill)


def rounded_panel(size: tuple[int, int], radius: int, fill: tuple[int, int, int, int]) -> Image.Image:
    panel = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(panel)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=fill)
    return panel


def resize_contain(image: Image.Image, box: tuple[int, int]) -> Image.Image:
    result = image.convert("RGBA")
    result.thumbnail(box, Image.Resampling.LANCZOS)
    return result


def add_shadow(base: Image.Image, layer: Image.Image, xy: tuple[int, int], blur: int, alpha: int) -> None:
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, alpha))
    shadow.putalpha(layer.getchannel("A"))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(shadow, (xy[0] + 3, xy[1] + 5))
    base.alpha_composite(layer, xy)


def svg_to_png(svg_path: Path, size: int) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out = CACHE_DIR / f"{svg_path.stem}-{size}.png"
    if out.exists() and out.stat().st_mtime >= svg_path.stat().st_mtime:
        return out
    if not MAGICK.exists():
        raise FileNotFoundError(f"ImageMagick not found: {MAGICK}")
    subprocess.run(
        [str(MAGICK), "-background", "none", str(svg_path), "-resize", f"{size}x{size}", str(out)],
        check=True,
        capture_output=True,
        text=True,
    )
    return out


def draw_icon_asset(
    base: Image.Image,
    asset: Image.Image,
    xy: tuple[int, int],
    frame_size: tuple[int, int],
    content_size: tuple[int, int],
    shadow_blur: int,
    shadow_alpha: int,
) -> None:
    frame = Image.new("RGBA", frame_size, (0, 0, 0, 0))
    content = resize_contain(asset, content_size)
    frame.alpha_composite(
        content,
        ((frame_size[0] - content.width) // 2, (frame_size[1] - content.height) // 2),
    )
    add_shadow(base, frame, xy, blur=shadow_blur, alpha=shadow_alpha)


def load_card_asset_map(readme: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    if not readme.exists():
        return mapping
    for line in readme.read_text().splitlines():
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) < 2 or parts[0] in {"Card", "---"}:
            continue
        mapping[parts[0]] = parts[-1].strip("`")
    return mapping


ALLIANCE_ASSET_MAP = load_card_asset_map(ALLIANCE_SVG_DIR / "README.md")
COUNTRY_ASSET_MAP = load_card_asset_map(COUNTRY_SVG_DIR / "README.md")
AIRLINE_ASSET_MAP = load_card_asset_map(AIRLINE_SVG_DIR / "README.md")


def draw_footer(image: Image.Image, draw: ImageDraw.ImageDraw, card_id: str) -> None:
    set_letter = card_id[0]
    number = int(card_id[1:])
    x = ART_X + 28
    y = ART_Y + ART_H - 50
    footer_font = font(FONT_REGULAR, 13)
    draw_text(draw, (x, y), "Illus. Yu Guo with Codex", footer_font, FOOTER_GRAY)

    badge_y = y + 20
    badge = rounded_panel((30, 18), 3, (7, 12, 18, 132))
    badge_draw = ImageDraw.Draw(badge)
    badge_draw.rounded_rectangle((1, 1, 28, 16), radius=3, outline=FOOTER_GRAY, width=1)
    letter_font = font(FONT_BOLD, 13)
    bbox = badge_draw.textbbox((0, 0), set_letter, font=letter_font)
    badge_draw.text(
        ((30 - (bbox[2] - bbox[0])) // 2, (18 - (bbox[3] - bbox[1])) // 2 - 2),
        set_letter,
        font=letter_font,
        fill=FOOTER_GRAY,
    )
    image.alpha_composite(badge, (x, badge_y))
    draw_text(draw, (x + 38, badge_y + 1), f"{number:02d}/12  @2026.05", footer_font, FOOTER_GRAY)


def background_to_bordered(path: Path, card_id: str) -> Image.Image:
    art = Image.open(path).convert("RGBA")
    if art.size != (CARD_W, CARD_H):
        art = art.resize((CARD_W, CARD_H), Image.Resampling.LANCZOS)

    result = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    result.alpha_composite(build_border_overlay(card_id))

    art_x0, art_y0, art_x1, art_y1 = ART_BOX
    art_w = art_x1 - art_x0 + 1
    art_h = art_y1 - art_y0 + 1
    fitted_art = art.resize((art_w, art_h), Image.Resampling.LANCZOS)
    art_mask = rounded_rect_mask((art_w, art_h), (0, 0, art_w - 1, art_h - 1), OPENING_RADIUS)
    result.alpha_composite(
        Image.composite(fitted_art, Image.new("RGBA", fitted_art.size, (0, 0, 0, 0)), art_mask),
        (art_x0, art_y0),
    )
    return result


def build_front_base(card: tuple[str, str, str, str, str, str]) -> Image.Image:
    card_id, slug, *_ = card
    background_path = BACKGROUND_DIR / f"{card_id}-{slug}-background.png"
    if not background_path.exists():
        prompt_path = BACKGROUND_PROMPT_DIR / f"{card_id}-{slug}-background.prompt.md"
        raise FileNotFoundError(
            f"Missing background art: {background_path}. Generate it first with prompt: {prompt_path}"
        )
    return background_to_bordered(background_path, card_id)


def composite_card(card: tuple[str, str, str, str, str, str], base_image: Image.Image) -> Path:
    card_id, slug, name, local_name, country_name, country_local_name = card
    image = base_image.convert("RGBA")
    draw = ImageDraw.Draw(image)

    airline_svg = AIRLINE_SVG_DIR / AIRLINE_ASSET_MAP[card_id]
    tail_png = svg_to_png(airline_svg, 192)
    tail_x = ART_X + 42
    tail_y = ART_Y + 38
    draw_icon_asset(
        image,
        Image.open(tail_png),
        (tail_x - 5, tail_y - 5),
        (112, 112),
        (96, 96),
        shadow_blur=7,
        shadow_alpha=120,
    )

    text_x = ART_X + 158
    text_max_width = ART_X + ART_W - 132 - text_x
    name_font = fit_font(FONT_ART, name, 48, text_max_width)
    local_font_size = fit_local_font_size(f"/ {local_name}", 28, text_max_width)
    country_font, country_local_font_size = fit_country_fonts(
        draw,
        country_name,
        country_local_name,
        text_max_width - 52,
    )
    draw_text(draw, (text_x, ART_Y + 42), name, name_font, TEXT_WHITE)
    draw_local_text(draw, (text_x + 2, ART_Y + 96), f"/ {local_name}", local_font_size, TEXT_SECONDARY)

    country_svg = COUNTRY_SVG_DIR / COUNTRY_ASSET_MAP[card_id]
    flag_png = svg_to_png(country_svg, 80)
    flag_y = ART_Y + 145
    separator = " / "
    country_w, _, _ = text_size(draw, country_name, country_font)
    separator_w, _, _ = local_text_size(draw, separator, country_local_font_size)
    local_country_ascent, local_country_descent = local_text_metrics(
        f"{separator}{country_local_name}",
        country_local_font_size,
    )
    country_metrics = [
        country_font.getmetrics(),
        (local_country_ascent, local_country_descent),
    ]
    country_row_ascent = max(metrics[0] for metrics in country_metrics)
    country_row_descent = max(metrics[1] for metrics in country_metrics)
    country_gap = 12
    country_row_center_y = flag_y + 12
    country_baseline = int(country_row_center_y + (country_row_ascent - country_row_descent) / 2)
    flag_x = text_x
    country_x = flag_x + 40 + country_gap
    draw_icon_asset(
        image,
        Image.open(flag_png),
        (flag_x, flag_y - 3),
        (40, 30),
        (34, 24),
        shadow_blur=4,
        shadow_alpha=90,
    )
    draw_text(draw, (country_x, baseline_y(country_font, country_baseline)), country_name, country_font, TEXT_SECONDARY)
    separator_x = country_x + country_w
    local_country_y = country_baseline - local_country_ascent
    draw_local_text(draw, (separator_x, local_country_y), separator, country_local_font_size, TEXT_SECONDARY)
    draw_local_text(
        draw,
        (separator_x + separator_w, local_country_y),
        country_local_name,
        country_local_font_size,
        TEXT_SECONDARY,
    )

    alliance_svg = ALLIANCE_SVG_DIR / ALLIANCE_ASSET_MAP[card_id]
    alliance_png = svg_to_png(alliance_svg, 256)
    draw_icon_asset(
        image,
        Image.open(alliance_png),
        (ART_X + ART_W - 120, ART_Y + 10),
        (108, 108),
        (94, 94),
        shadow_blur=6,
        shadow_alpha=90,
    )

    draw_footer(image, draw, card_id)

    out = OUTPUT_DIR / f"{card_id}-{slug}-front-final.png"
    image.save(out)
    return out


def main() -> None:
    selected_ids = {arg.upper() for arg in sys.argv[1:]}
    cards = [card for card in CARDS if not selected_ids or card[0] in selected_ids]
    if selected_ids and not cards:
        raise ValueError(f"No matching card ids: {', '.join(sorted(selected_ids))}")

    BACKGROUND_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    missing: list[str] = []
    for card in cards:
        try:
            base = build_front_base(card)
        except FileNotFoundError as exc:
            missing.append(str(exc))
            continue
        final = composite_card(card, base)
        print(final)
        outputs.append(final)
    if missing:
        for message in missing:
            print(message, file=sys.stderr)
        raise SystemExit(f"Skipped {len(missing)} card(s) because background art is missing.")


if __name__ == "__main__":
    main()
