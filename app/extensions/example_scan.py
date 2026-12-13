"""DXG Extension - Custom scan"""

def register():
    return {"count_regions": cmd_count_regions}

def cmd_count_regions(dxg, *args):
    if not dxg.scanner:
        return {"error": "No process"}
    regions = dxg.scanner.list_regions()
    print(f"Regions: {len(regions)}")
    return {"regions": len(regions)}
