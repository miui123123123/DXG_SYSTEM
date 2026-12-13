/*
 * Anti-Debug Bypass
 */
const k32 = Process.findModuleByName("kernel32.dll");
if (k32) {
    ["IsDebuggerPresent", "CheckRemoteDebuggerPresent"].forEach(fn => {
        const addr = k32.findExportByName(fn);
        if (addr) {
            Interceptor.replace(addr, new NativeCallback(function() {
                send({type: "bypass", fn: fn});
                return 0;
            }, "int", []));
        }
    });

    const ntqip = k32.findExportByName("NtQueryInformationProcess");
    if (ntqip) {
        Interceptor.attach(ntqip, {
            onLeave(retval) {
                send({type: "ntqip", retval: retval.toString()});
            }
        });
    }
}
