rule UPX_Packed {
    meta: description = "UPX" severity = "low"
    strings: $a = "UPX0" $b = "UPX1"
    condition: 2 of them
}
rule VMProtect_Packed {
    meta: description = "VMProtect" severity = "high"
    strings: $a = ".vmp0" $b = ".vmp1"
    condition: any of them
}
rule Themida_Packed {
    meta: description = "Themida" severity = "high"
    strings: $a = ".themida" $b = ".winlice"
    condition: any of them
}
