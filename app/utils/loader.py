
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent  # raiz de /app


def carregar_css(dark: bool = False) -> str:
    
    light = (BASE_DIR / "static" / "style_light.css").read_text(encoding="utf-8")
    css = light

    if dark:
        dark_css = (BASE_DIR / "static" / "style_dark.css").read_text(encoding="utf-8")
        css += "\n" + dark_css

    return f"<style>{css}</style>"


def carregar_componentes() -> dict:
    pasta = BASE_DIR / "templates"
    return {
        arq.stem.lower(): arq.read_text(encoding="utf-8")
        for arq in pasta.glob("*.html")
    }