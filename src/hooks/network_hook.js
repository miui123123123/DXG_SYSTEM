/*
 * Network Hook - winsock send/recv
 */
const ws2 = Process.findModuleByName("ws2_32.dll");
if (ws2) {
    ["send", "recv", "connect", "WSAConnect"].forEach(fn => {
        const addr = ws2.findExportByName(fn);
        if (!addr) return;
        Interceptor.attach(addr, {
            onEnter(args) {
                this.sock = args[0].toInt32();
                this.buf = args[1];
                this.len = args[2].toInt32();
            },
            onLeave(retval) {
                let data = "";
                if (this.buf && this.len > 0 && this.len < 4096) {
                    try {
                        data = hexdump(this.buf.readByteArray(Math.min(this.len, 64)),
                                       {ansi: false, header: false});
                    } catch (e) {}
                }
                send({
                    type: "network",
                    fn: fn,
                    sock: this.sock,
                    len: this.len,
                    ret: retval.toInt32(),
                    data: data,
                    ts: Date.now()
                });
            }
        });
    });
}
