rpc.exports = {
    scanpattern: function (base, size, pattern) {
        const results = [];
        Memory.scanSync(ptr(base), size, pattern, {
            onMatch(address, size) { results.push(address.toString()); },
            onComplete() {}
        });
        return results;
    },
    readhex: function (addr, size) {
        try { return hexdump(ptr(addr).readByteArray(size), { ansi: false }); }
        catch (e) { return "error: " + e.message; }
    }
};
