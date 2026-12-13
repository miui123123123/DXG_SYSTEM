rule AES_Sbox {
    meta: description = "AES S-box" severity = "info"
    strings: $sbox = { 63 7C 77 7B F2 6B 6F C5 30 01 67 2B FE D7 AB 76 }
    condition: $sbox
}
