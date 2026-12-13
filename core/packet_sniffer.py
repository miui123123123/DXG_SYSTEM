"""Packet Sniffer - capture game traffic (optional, needs scapy + Npcap)"""
import time
import threading
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class PacketSniffer:
    def __init__(self):
        self.packets = []
        self.running = False
        self.thread = None
        try:
            from scapy.all import sniff, IP, TCP, UDP
            self.sniff = sniff
            self.IP = IP
            self.TCP = TCP
            self.UDP = UDP
            self.available = True
        except ImportError:
            self.available = False

    def start(self, iface=None, bpf_filter="ip", max_count=0):
        if not self.available:
            return {"error": "scapy not installed. Run: pip install scapy"}

        self.running = True

        def _sniff():
            try:
                self.sniff(
                    iface=iface, filter=bpf_filter,
                    prn=self._on_packet,
                    stop_filter=lambda p: not self.running,
                    count=max_count
                )
            except Exception as e:
                print(f"[SNIFF] {e}")

        self.thread = threading.Thread(target=_sniff, daemon=True)
        self.thread.start()
        return {"status": "started", "iface": iface, "filter": bpf_filter}

    def _on_packet(self, pkt):
        if self.IP in pkt:
            ip = pkt[self.IP]
            proto = "TCP" if self.TCP in pkt else ("UDP" if self.UDP in pkt else "?")
            entry = {
                "ts": time.time(),
                "src": ip.src,
                "dst": ip.dst,
                "proto": proto,
                "len": len(pkt),
            }
            self.packets.append(entry)
            if len(self.packets) > 50000:
                self.packets = self.packets[-25000:]

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=3)

    def save(self, name="packets.json"):
        import json
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.packets, indent=2, default=str), encoding="utf-8")
        return out
