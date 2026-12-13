/*
 * In-process memory scanner via Frida
 */
rpc.exports = {
    scanpattern: function (base, size, pattern) {
        const results = [];
        const pat = pattern.split(" ").map(p => p === "??" ? -1 : parseInt(p, 16));
        const start = ptr(base);
        Memory.scanSync(start, size, pattern, {
            onMatch(address, size) {
                results.push(address.toString());
            },
            onComplete() {}
        });
        return results;
    },
    readhex: function (addr, size) {
        try {
            return hexdump(ptr(addr).readByteArray(size), { ansi: false });
        } catch (e) {
            return "error: " + e.message;
        }
    }
};
