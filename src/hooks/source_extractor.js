/*
 * Source Extractor - Hooks all exports of a module and logs calls
 */
const MODULE = "{{MODULE}}";
const ADDRESS = "{{ADDRESS}}";
const TRACE_DEPTH = 8;

function addrToName(addr) {
    try {
        if (!addr || addr.isNull()) return "null";
        const sym = DebugSymbol.fromAddress(addr);
        if (sym && sym.name) return sym.name;
        const m = Process.findModuleByAddress(addr);
        if (m) return m.name + "!" + addr.sub(m.base);
        return addr.toString();
    } catch (e) { return String(addr); }
}

function fmtArg(a) {
    try {
        if (a === null || a === undefined) return "null";
        if (typeof a === "object" && a.isNull && !a.isNull()) {
            const s = a.readUtf8String(64);
            if (s && /^[\x20-\x7E]+$/.test(s)) return '"' + s + '"';
        }
        return String(a);
    } catch (e) { return String(a); }
}

function hookFunction(target, name) {
    try {
        Interceptor.attach(target, {
            onEnter(args) {
                const bt = Thread.backtrace(this.context, Backtracer.ACCURATE)
                    .slice(0, TRACE_DEPTH)
                    .map(addrToName);
                send({
                    type: "call",
                    name: name,
                    address: target.toString(),
                    args: [fmtArg(args[0]), fmtArg(args[1]), fmtArg(args[2]), fmtArg(args[3])],
                    backtrace: bt,
                    thread: this.threadId,
                    ts: Date.now()
                });
            },
            onLeave(retval) {
                send({
                    type: "ret",
                    name: name,
                    retval: retval.toString(),
                    ts: Date.now()
                });
            }
        });
    } catch (e) {
        send({type: "error", name: name, msg: e.message});
    }
}

function hookAllExports() {
    const mod = Process.findModuleByName(MODULE);
    if (!mod) {
        send({type: "info", msg: "Module not found: " + MODULE});
        return;
    }
    send({type: "info", msg: "Hooking: " + mod.name + " @ " + mod.base});
    mod.enumerateExports().forEach(exp => {
        if (exp.type === "function") hookFunction(exp.address, exp.name);
    });
    mod.enumerateSymbols().forEach(sym => {
        if (sym.type === "function") hookFunction(sym.address, sym.name);
    });
}

if (ADDRESS && ADDRESS !== "") {
    hookFunction(ptr(ADDRESS), "target_" + ADDRESS);
}

hookAllExports();

setInterval(() => {
    send({type: "heartbeat", ts: Date.now()});
}, 30000);
