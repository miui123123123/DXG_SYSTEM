rule Anti_Debug {
    meta: description = "Anti-debug" severity = "medium"
    strings: $a = "IsDebuggerPresent" $b = "CheckRemoteDebuggerPresent"
    condition: any of them
}
rule Anti_VM {
    meta: description = "Anti-VM" severity = "medium"
    strings: $a = "vmware" nocase $b = "virtualbox" nocase $c = "qemu" nocase
    condition: 2 of them
}
rule Process_Injection {
    meta: description = "Injection APIs" severity = "high"
    strings: $a = "CreateRemoteThread" $b = "WriteProcessMemory" $c = "VirtualAllocEx"
    condition: 3 of them
}
