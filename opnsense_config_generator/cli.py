import argparse
import sys
from pathlib import Path

from . import config
from .describe import describe
from .errors import ConfigError
from .schema import yaml_tree
from .version import OPNSENSE_VERSION, TOOL_VERSION


def _render(args: argparse.Namespace) -> None:
    warnings = config.run(args.template, args.intermediate, args.output)
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    print(f"Generated: {args.output}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="opnsense-config-generator",
        description=f"Generates config.xml for OPNsense {OPNSENSE_VERSION}.",
    )
    parser.add_argument("--version", action="version", version=TOOL_VERSION)
    commands = parser.add_subparsers(dest="command", required=True)

    render = commands.add_parser(
        "render",
        help="render a template to config.xml",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    for option, default, text in (
        ("--template", "config.yaml.j2", "Jinja2 template"),
        ("--intermediate", "build/config.yaml", "where to save the rendered YAML"),
        ("--output", "build/config.xml", "where to write config.xml"),
    ):
        render.add_argument(option, default=Path(default), type=Path, help=text)
    render.set_defaults(run=_render)

    schema = commands.add_parser("schema", help="show all keys, their defaults and types")
    schema.add_argument(
        "section",
        nargs="?",
        choices=sorted(yaml_tree().children),
        metavar="section",
        help="top level key, default: all",
    )
    schema.set_defaults(run=lambda args: print(describe(args.section), end=""))

    args = parser.parse_args(argv)
    try:
        args.run(args)
    except ConfigError as error:
        print(f"{len(error.issues)} error(s), config.xml was not written:", file=sys.stderr)
        for issue in error.issues:
            print(f"  {issue}", file=sys.stderr)
        return 1
    return 0
