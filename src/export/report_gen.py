"""Generate a final human-readable report"""
from datetime import datetime


def generate_report(meta):
    lines = [
        "=" * 60,
        "  GameReaper DXG - Analysis Report",
        "=" * 60,
        f"Generated: {datetime.now().isoformat()}",
        f"Game: {meta.get('game', 'unknown')}",
        f"PID: {meta.get('pid', 'unknown')}",
        f"Process Path: {meta.get('exe', 'unknown')}",
        "",
        f"Regions scanned: {meta.get('regions', 0)}",
        f"Symbols found: {len(meta.get('symbols', []))}",
        f"AI patterns: {len(meta.get('ai_patterns', []))}",
        f"Hook events: {len(meta.get('hooks', []))}",
        f"Clicks logged: {len(meta.get('clicks', []))}",
        "",
        "=" * 60,
        "  Top AI Findings:",
        "=" * 60,
    ]
    for p in meta.get("ai_patterns", [])[:20]:
        lines.append(f"  {p.get('base')}  size={p.get('size')}  ent={p.get('entropy')}  {p.get('type')}")
    return "\n".join(lines)
