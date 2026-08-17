"""Run one deterministic ZBrush Alpha test inside ZBrush's Python runtime."""

from __future__ import annotations

import json
import os
import sys
import traceback
from datetime import datetime, timezone

from zbrush import commands as zbc


# Deterministic stroke data published in the Maxon ZBrush Python SDK examples.
DEFAULT_STROKE = (
    "(ZObjStrokeV03n27%p2377BA8p191C7ACPnA63An234Fn-BF76s100672Cs100672Cs100672Cz-7E6B="
    "H231V219H230V216H22FV214h22E55v210AAH22Ev20C40h22D40v203C0H22Dv1F980H22DV1EEH22DV1E2"
    "h22D40v1D5C0h22DC0v1C980h22E40v1BD40h22EC0v1B040H22Fv1A280H22Fv19380h22EC0v18480h22DC0"
    "v17640h22C40v16980h22A80v15F40h228C0v15740h227C0v15240h22740v14F40h226C0v14D80h22680"
    "v14C80h22640v14B80H226v14A80H226v149C0)"
)

REQUIRED_ITEMS = (
    "Alpha:Import",
    "Render:BPR RenderPass:BPR",
    "Document:Export",
    "Draw:Z Intensity",
    "Stroke:DragRect",
    "Transform:Edit",
)


def parse_args() -> dict[str, object]:
    if "-script" not in sys.argv:
        raise ValueError("This script must be launched with ZBrush -script")
    values = sys.argv[sys.argv.index("-script") + 2 :]
    if len(values) not in (5, 6):
        raise ValueError(
            "Expected: ALPHA OUTPUT RESULT_JSON Z_INTENSITY [STROKE] TEST_PROJECT.ZPR"
        )
    alpha, output, result_json, intensity, *remainder = values
    if len(remainder) == 1:
        stroke = None
        test_zpr = remainder[0]
    else:
        stroke, test_zpr = remainder
    return {
        "alpha": alpha,
        "output": output,
        "result_json": result_json,
        "z_intensity": float(intensity),
        "stroke": stroke,
        "test_zpr": test_zpr,
    }


def absolute(path: str) -> str:
    return os.path.abspath(os.path.expanduser(path))


def write_result(path: str, payload: dict[str, object]) -> None:
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    temporary = f"{path}.tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    os.replace(temporary, path)


def require_file(path: str, label: str) -> None:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"{label} does not exist: {path}")


def require_interface_items() -> None:
    missing = [item for item in REQUIRED_ITEMS if not zbc.exists(item)]
    if missing:
        raise RuntimeError(f"Required ZBrush interface items not found: {', '.join(missing)}")


def load_stroke(path: str | None) -> zbc.Stroke:
    if path:
        require_file(path, "Stroke file")
        return zbc.load_stroke(path)
    return zbc.Stroke(DEFAULT_STROKE)


def run(args: dict[str, object]) -> dict[str, object]:
    alpha_path = absolute(str(args["alpha"]))
    test_zpr_path = absolute(str(args["test_zpr"]))
    render_path = absolute(str(args["output"]))
    result_path = absolute(str(args["result_json"]))
    stroke_path = absolute(str(args["stroke"])) if args["stroke"] else None
    z_intensity = float(args["z_intensity"])

    base: dict[str, object] = {
        "success": False,
        "input_alpha_path": alpha_path,
        "test_zpr_path": test_zpr_path,
        "render_path": render_path,
        "result_json_path": result_path,
        "z_intensity": z_intensity,
        "stroke_path": stroke_path,
        "zbrush_version": None,
        "error": None,
        "finished_at_utc": None,
    }

    try:
        require_file(alpha_path, "Alpha")
        require_file(test_zpr_path, "Test project")
        if not alpha_path.lower().endswith((".tif", ".tiff")):
            raise ValueError("Alpha must be a TIFF file")
        if z_intensity <= 0:
            raise ValueError("Z Intensity must be greater than zero")
        if os.path.exists(render_path):
            raise FileExistsError(f"Render output already exists: {render_path}")

        render_directory = os.path.dirname(render_path)
        if render_directory:
            os.makedirs(render_directory, exist_ok=True)

        base["zbrush_version"] = zbc.zbrush_info(0)
        zbc.config(2026.0)
        require_interface_items()

        # ZBrush loads the final .ZPR command-line argument before executing this script.
        if not zbc.get("Transform:Edit"):
            zbc.press("Transform:Edit")
        zbc.set("Draw:Z Intensity", z_intensity)
        if zbc.exists("Draw:ZAdd"):
            zbc.set("Draw:ZAdd", 1)

        zbc.set_next_filename(alpha_path)
        zbc.press("Alpha:Import")

        # Stroke data stores the drag gesture, while the active ZBrush stroke
        # mode controls how that gesture is interpreted. Select DragRect
        # explicitly so the result does not depend on the saved UI state.
        zbc.press("Stroke:DragRect")
        stroke = load_stroke(stroke_path)
        if not zbc.canvas_stroke(stroke):
            raise RuntimeError("ZBrush rejected the deterministic canvas stroke")

        zbc.press("Render:BPR RenderPass:BPR")
        zbc.set_next_filename(render_path)
        zbc.press("Document:Export")

        if not os.path.isfile(render_path):
            raise RuntimeError(f"ZBrush did not create the render: {render_path}")

        base["success"] = True
        return base
    except Exception as error:
        base["error"] = f"{type(error).__name__}: {error}"
        base["traceback"] = traceback.format_exc()
        return base
    finally:
        base["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        write_result(result_path, base)


def main() -> int:
    try:
        args = parse_args()
    except BaseException as error:
        # argparse can raise SystemExit before a result path is available.
        print(f"Argument error: {error}", file=sys.stderr)
        return 2

    result = run(args)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
