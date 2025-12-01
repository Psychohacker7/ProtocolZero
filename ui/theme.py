"""
Doom-64 Inspired Theme for Protocol: Zero  
Modern, production-grade UI with retro gaming aesthetic
"""
import gradio as gr


# Create doom-64 inspired theme
doom64_theme = gr.themes.Soft(
    primary_hue=gr.themes.colors.orange,
    secondary_hue=gr.themes.colors.green,
    neutral_hue=gr.themes.colors.slate,
    font=[
        gr.themes.GoogleFont("Orbitron"),
        gr.themes.GoogleFont("Rajdhani"),
        "ui-sans-serif",
        "sans-serif"
    ],
    font_mono=[
        gr.themes.GoogleFont("JetBrains Mono"),
        "ui-monospace",
        "monospace"
    ],
)
