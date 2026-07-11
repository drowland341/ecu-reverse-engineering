PROFILE = {
    "name": "2007 Kawasaki STX-15F",
    "rom_size": 131072,
    "word_size": 16,
    "endian": "big",

    "axes": {
        "axis_00B4E": {
            "address": 0x00B4E,
            "length": 17,
            "values": [
                256, 320, 384, 448, 512,
                640, 768, 896, 1024,
                1152, 1280, 1408,
                1536, 1664, 1792,
                1920, 2048,
            ],
            "role": "unknown",
            "description": "X-axis displayed by WinOLS for map 0x0400A",
            "confidence": "confirmed_address",
        },

        "axis_00BF4": {
            "address": 0x00BF4,
            "length": 15,
            "values": [
                392, 561, 628, 687, 729,
                771, 813, 856, 898, 919,
                940, 960, 982, 1003, 1024,
            ],
            "role": "unknown",
            "description": "Y-axis displayed by WinOLS for map 0x0400A",
            "confidence": "confirmed_address",
        },
    },

    "maps": {
        "map_00C4C": {
            "address": 0x00C4C,
            "rows": 10,
            "columns": 10,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_0400A": {
            "address": 0x0400A,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "x_axis": "axis_00B4E",
            "y_axis": "axis_00BF4",
            "status": "structure_confirmed",
            "source": "winols_and_rom_search",
            "description": "Unidentified 21x15 calibration table",
        },

        "map_0428A": {
            "address": 0x0428A,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_0450A": {
            "address": 0x0450A,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_0478A": {
            "address": 0x0478A,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_04A0A": {
            "address": 0x04A0A,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_04C60": {
            "address": 0x04C60,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_04EB6": {
            "address": 0x04EB6,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_0510C": {
            "address": 0x0510C,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_05362": {
            "address": 0x05362,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_055E2": {
            "address": 0x055E2,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_05862": {
            "address": 0x05862,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_05AE2": {
            "address": 0x05AE2,
            "rows": 15,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_05D62": {
            "address": 0x05D62,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_05FB8": {
            "address": 0x05FB8,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_0620E": {
            "address": 0x0620E,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },

        "map_06464": {
            "address": 0x06464,
            "rows": 14,
            "columns": 21,
            "data_type": "u16be",
            "status": "candidate",
            "source": "winols",
            "description": "Unidentified WinOLS map candidate",
        },
    },
}