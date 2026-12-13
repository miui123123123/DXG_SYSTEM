THEMES = {
    "dark_red": {"primary": "red", "secondary": "cyan", "accent": "yellow"},
    "matrix": {"primary": "green", "secondary": "bright_green", "accent": "white"},
    "cyberpunk": {"primary": "magenta", "secondary": "cyan", "accent": "yellow"},
    "ice": {"primary": "blue", "secondary": "bright_blue", "accent": "white"},
}

def get_theme(name="dark_red"):
    return THEMES.get(name, THEMES["dark_red"])
