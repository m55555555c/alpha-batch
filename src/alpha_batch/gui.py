from __future__ import annotations

import os
import queue
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from alpha_batch.backends.base import create_backend
from alpha_batch.gui_logic import (
    build_export_options,
    build_options,
    preset_choices_for_method,
    validate_selected_files,
)
from alpha_batch.models import (
    DEFAULT_SUBSTANCE_FRAME,
    DEFAULT_SUBSTANCE_SIZE,
    SUBSTANCE_SIZES,
    AlphaOptions,
    BatchResult,
    ExportOptions,
)
from alpha_batch.pipeline import process_files
from alpha_batch.presets import PRESETS
from alpha_batch.substance_exporter import create_exporter


class AlphaBatchApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Alpha Batch — Alpha Generator")
        self.root.geometry("880x720")
        self.root.minsize(760, 560)

        self.selected_files: list[Path] = []
        self.preview_photo: ImageTk.PhotoImage | None = None
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()

        self.output_var = tk.StringVar(value=str(Path.cwd() / "output"))
        self.failed_var = tk.StringVar(value=str(Path.cwd() / "failed"))
        self.method_var = tk.StringVar(value="detail")
        self.preset_var = tk.StringVar(value="fur")
        self.strength_var = tk.StringVar(value="0.8")
        self.invert_var = tk.BooleanVar(value=False)
        self.edge_fade_var = tk.StringVar(value="0.15")
        self.target_var = tk.StringVar(value="zbrush")
        self.size_var = tk.StringVar(value=str(DEFAULT_SUBSTANCE_SIZE))
        self.frame_var = tk.StringVar(value=DEFAULT_SUBSTANCE_FRAME)
        self.status_var = tk.StringVar(value="請選擇 JPG 或 PNG 圖片。")

        self._build_ui()
        self.root.after(100, self._poll_events)

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=3)
        outer.columnconfigure(1, weight=2)
        outer.rowconfigure(1, weight=1)

        title = ttk.Label(outer, text="16-bit Alpha Generator", font=("Segoe UI", 18, "bold"))
        title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        files_frame = ttk.LabelFrame(outer, text="來源圖片", padding=10)
        files_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        files_frame.columnconfigure(0, weight=1)
        files_frame.rowconfigure(1, weight=1)

        buttons = ttk.Frame(files_frame)
        buttons.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Button(buttons, text="選擇圖片", command=self._choose_files).pack(side="left")
        ttk.Button(buttons, text="選擇資料夾", command=self._choose_folder).pack(side="left", padx=6)
        ttk.Button(buttons, text="清除", command=self._clear_files).pack(side="left")

        self.file_list = tk.Listbox(files_frame, height=9, exportselection=False)
        self.file_list.grid(row=1, column=0, sticky="nsew")
        self.file_list.bind("<<ListboxSelect>>", self._on_list_select)

        self.preview_label = ttk.Label(files_frame, text="圖片預覽", anchor="center")
        self.preview_label.grid(row=2, column=0, sticky="nsew", pady=(10, 0))

        settings = ttk.LabelFrame(outer, text="生成設定", padding=12)
        settings.grid(row=1, column=1, sticky="nsew")
        settings.columnconfigure(1, weight=1)

        self.method_combo = ttk.Combobox(
            settings, textvariable=self.method_var,
            values=("detail", "wood", "grayscale"), state="readonly"
        )
        self.method_combo.bind("<<ComboboxSelected>>", self._method_changed)
        self._setting_row(settings, 0, "方法", self.method_combo)
        self.preset_combo = ttk.Combobox(
            settings, textvariable=self.preset_var, values=tuple(PRESETS), state="readonly"
        )
        self._setting_row(settings, 1, "Preset", self.preset_combo)
        self._setting_row(settings, 2, "Strength", ttk.Entry(settings, textvariable=self.strength_var))
        self._setting_row(settings, 3, "Edge fade", ttk.Entry(settings, textvariable=self.edge_fade_var))

        ttk.Label(settings, text="Invert").grid(row=4, column=0, sticky="w", pady=6)
        ttk.Checkbutton(settings, variable=self.invert_var).grid(row=4, column=1, sticky="w", pady=6)

        self.target_combo = ttk.Combobox(
            settings,
            textvariable=self.target_var,
            values=("zbrush", "substance"),
            state="readonly",
        )
        self.target_combo.bind("<<ComboboxSelected>>", self._target_changed)
        self._setting_row(settings, 5, "Target", self.target_combo)
        self.size_combo = ttk.Combobox(
            settings,
            textvariable=self.size_var,
            values=tuple(str(size) for size in SUBSTANCE_SIZES),
            state="disabled",
        )
        self._setting_row(settings, 6, "Substance size", self.size_combo)
        self.frame_combo = ttk.Combobox(
            settings,
            textvariable=self.frame_var,
            values=("fit", "crop"),
            state="disabled",
        )
        self._setting_row(settings, 7, "Substance frame", self.frame_combo)

        ttk.Separator(settings).grid(row=8, column=0, columnspan=2, sticky="ew", pady=8)
        self._path_row(settings, 9, "輸出資料夾", self.output_var)
        self._path_row(settings, 10, "失敗資料夾", self.failed_var)

        note = ttk.Label(
            settings,
            text=(
                "預設值使用目前確認的 fur 設定。\n"
                "ZBrush 輸出原尺寸 TIFF；Substance 輸出正方形 PNG。"
            ),
            wraplength=260,
            foreground="#555555",
        )
        note.grid(row=11, column=0, columnspan=2, sticky="w", pady=(12, 8))

        self.generate_button = ttk.Button(settings, text="生成 Alpha", command=self._start_generation)
        self.generate_button.grid(row=12, column=0, columnspan=2, sticky="ew", pady=5)
        ttk.Button(settings, text="開啟輸出資料夾", command=self._open_output).grid(
            row=13, column=0, columnspan=2, sticky="ew", pady=5
        )

        footer = ttk.Frame(outer)
        footer.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        footer.columnconfigure(0, weight=1)
        self.progress = ttk.Progressbar(footer, mode="indeterminate")
        self.progress.grid(row=0, column=0, sticky="ew")
        ttk.Label(footer, textvariable=self.status_var).grid(row=1, column=0, sticky="w", pady=(6, 0))

    @staticmethod
    def _setting_row(parent: ttk.LabelFrame, row: int, label: str, widget: tk.Widget) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=6, padx=(0, 8))
        widget.grid(row=row, column=1, sticky="ew", pady=6)

    def _path_row(self, parent: ttk.LabelFrame, row: int, label: str, variable: tk.StringVar) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=6, padx=(0, 8))
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=1, sticky="ew", pady=6)
        frame.columnconfigure(0, weight=1)
        ttk.Entry(frame, textvariable=variable).grid(row=0, column=0, sticky="ew")
        ttk.Button(frame, text="…", width=3, command=lambda: self._choose_path(variable)).grid(row=0, column=1, padx=(4, 0))

    def _choose_files(self) -> None:
        paths = filedialog.askopenfilenames(filetypes=[("圖片", "*.jpg *.jpeg *.png")])
        self._set_files([Path(path) for path in paths])

    def _method_changed(self, _event: object) -> None:
        choices = preset_choices_for_method(self.method_var.get())
        self.preset_combo.configure(values=choices)
        if self.method_var.get() == "wood":
            self.preset_var.set("wood_grain")
        elif self.preset_var.get() not in choices:
            self.preset_var.set("fur")

    def _target_changed(self, _event: object) -> None:
        state = "readonly" if self.target_var.get() == "substance" else "disabled"
        self.size_combo.configure(state=state)
        self.frame_combo.configure(state=state)

    def _choose_folder(self) -> None:
        folder = filedialog.askdirectory()
        if folder:
            paths = sorted(
                path for path in Path(folder).iterdir()
                if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png"}
            )
            self._set_files(paths)

    def _choose_path(self, variable: tk.StringVar) -> None:
        folder = filedialog.askdirectory(initialdir=variable.get() or None)
        if folder:
            variable.set(folder)

    def _set_files(self, paths: list[Path]) -> None:
        if not paths:
            return
        existing = {path.resolve() for path in self.selected_files}
        self.selected_files.extend(path for path in paths if path.resolve() not in existing)
        self.file_list.delete(0, tk.END)
        for path in self.selected_files:
            self.file_list.insert(tk.END, path.name)
        self.status_var.set(f"已選擇 {len(self.selected_files)} 張圖片。")
        self.file_list.selection_clear(0, tk.END)
        self.file_list.selection_set(0)
        self._show_preview(self.selected_files[0])

    def _clear_files(self) -> None:
        self.selected_files.clear()
        self.file_list.delete(0, tk.END)
        self.preview_photo = None
        self.preview_label.configure(image="", text="圖片預覽")
        self.status_var.set("請選擇 JPG 或 PNG 圖片。")

    def _on_list_select(self, _event: object) -> None:
        selection = self.file_list.curselection()
        if selection:
            self._show_preview(self.selected_files[selection[0]])

    def _show_preview(self, path: Path) -> None:
        try:
            with Image.open(path) as image:
                preview = image.convert("RGB")
                preview.thumbnail((480, 300))
                self.preview_photo = ImageTk.PhotoImage(preview)
            self.preview_label.configure(image=self.preview_photo, text="")
        except OSError as error:
            self.preview_photo = None
            self.preview_label.configure(image="", text=f"無法預覽：{error}")

    def _start_generation(self) -> None:
        try:
            sources = validate_selected_files(self.selected_files)
            options = build_options(
                self.preset_var.get(), self.strength_var.get(),
                self.invert_var.get(), self.edge_fade_var.get(),
            )
            export_options = build_export_options(
                self.target_var.get(), self.size_var.get(), self.frame_var.get()
            )
            output_dir = Path(self.output_var.get()).expanduser()
            failed_dir = Path(self.failed_var.get()).expanduser()
            method = self.method_var.get()
            if method not in {"detail", "wood", "grayscale"}:
                raise ValueError("未知的生成方法。")
        except ValueError as error:
            messagebox.showerror("設定錯誤", str(error))
            return

        self.generate_button.configure(state="disabled")
        self.progress.start(10)
        self.status_var.set(f"正在處理 {len(sources)} 張圖片…")
        threading.Thread(
            target=self._worker,
            args=(sources, output_dir, failed_dir, method, options, export_options),
            daemon=True,
        ).start()

    def _worker(
        self,
        sources: tuple[Path, ...],
        output: Path,
        failed: Path,
        method: str,
        options: AlphaOptions,
        export_options: ExportOptions,
    ) -> None:
        try:
            result = process_files(
                sources,
                output,
                failed,
                create_backend(method),
                options,
                create_exporter(export_options),
            )
            self.events.put(("done", result))
        except Exception as error:
            self.events.put(("error", f"{type(error).__name__}: {error}"))

    def _poll_events(self) -> None:
        try:
            kind, payload = self.events.get_nowait()
        except queue.Empty:
            self.root.after(100, self._poll_events)
            return
        self.progress.stop()
        self.generate_button.configure(state="normal")
        if kind == "done":
            result = payload
            assert isinstance(result, BatchResult)
            self.status_var.set(f"完成：{result.processed} 張成功，{result.failed} 張失敗。")
            details = "\n".join(f"{failure.source.name}: {failure.reason}" for failure in result.failures)
            if result.failed:
                messagebox.showwarning("處理完成", f"成功 {result.processed}，失敗 {result.failed}\n\n{details}")
            else:
                messagebox.showinfo("處理完成", f"成功生成 {result.processed} 個 Alpha。")
        else:
            self.status_var.set("生成失敗。")
            messagebox.showerror("生成失敗", str(payload))
        self.root.after(100, self._poll_events)

    def _open_output(self) -> None:
        path = Path(self.output_var.get()).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", str(path)])


def main() -> None:
    root = tk.Tk()
    try:
        ttk.Style(root).theme_use("vista")
    except tk.TclError:
        pass
    AlphaBatchApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
