# Project rules

- Keep the application Python-only. Preserve both the CLI and the small tkinter GUI.
- Generate ZBrush sculpting alphas, not transparency masks.
- Keep alpha generation behind a replaceable backend interface.
- Never modify or overwrite source images.
- Keep intermediate height maps as float32 and preserve image dimensions.
- Export real single-channel 16-bit grayscale TIFF files.
- Do not add AI models, GPU support, MCP, plugins, or Skills without an explicit request.
