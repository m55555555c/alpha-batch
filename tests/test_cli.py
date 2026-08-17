from alpha_batch.cli import build_parser, main


def test_cli_defaults_to_zbrush() -> None:
    args = build_parser().parse_args([])
    assert args.target == "zbrush"
    assert args.size is None
    assert args.frame is None


def test_cli_accepts_substance_options() -> None:
    args = build_parser().parse_args(
        ["--target", "substance", "--size", "4096", "--frame", "crop"]
    )
    assert args.target == "substance"
    assert args.size == 4096
    assert args.frame == "crop"


def test_cli_rejects_substance_only_options_for_zbrush(capsys) -> None:
    assert main(["--target", "zbrush", "--size", "1024"]) == 2
    assert "only valid with --target substance" in capsys.readouterr().out
