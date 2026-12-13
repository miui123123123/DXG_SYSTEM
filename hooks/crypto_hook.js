/*
 * Crypto Hook - detect AES/DES/RSA usage
 */
const cryptoAPIs = {
    "bcrypt.dll": ["BCryptEncrypt", "BCryptDecrypt", "BCryptGenerateSymmetricKey"],
    "crypt32.dll": ["CryptEncrypt", "CryptDecrypt", "CryptGenKey"],
    "advapi32.dll": ["CryptEncrypt", "CryptDecrypt"]
};

Object.keys(cryptoAPIs).forEach(dll => {
    const mod = Process.findModuleByName(dll);
    if (!mod) return;
    cryptoAPIs[dll].forEach(fn => {
        const addr = mod.findExportByName(fn);
        if (!addr) return;
        Interceptor.attach(addr, {
            onEnter(args) {
                send({
                    type: "crypto",
                    dll: dll,
                    fn: fn,
                    arg0: args[0].toString(),
                    ts: Date.now()
                });
            }
        });
    });
});
