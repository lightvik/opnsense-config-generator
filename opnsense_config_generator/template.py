"""Renders the Jinja2 template that produces the YAML input."""

import os
from pathlib import Path
from typing import Any

import jinja2
import yaml

from .errors import ConfigError, Issue


def render_template(path: Path) -> str:
    environment = jinja2.Environment(
        loader=jinja2.FileSystemLoader(str(path.parent)),
        undefined=jinja2.StrictUndefined,
        keep_trailing_newline=True,
    )

    def load_yaml(name: str) -> Any:  # noqa: ANN401
        return yaml.safe_load(Path(name).read_text(encoding="utf-8"))

    environment.globals.update(env=os.environ, load_yaml=load_yaml)
    environment.filters["tojson"] = _tojson
    try:
        return environment.get_template(path.name).render()
    except jinja2.TemplateNotFound as error:
        raise ConfigError([Issue((), f"template not found: {error.name}")]) from error
    except jinja2.TemplateError as error:
        line = getattr(error, "lineno", None) or _template_line(error, path.name)
        where = f"{path.name}:{line}" if line else path.name
        raise ConfigError([Issue((), f"{where}: {error}")]) from error
    except OSError as error:
        raise ConfigError([Issue((), f"{path.name}: {error}")]) from error


@jinja2.pass_eval_context
def _tojson(context: jinja2.nodes.EvalContext, value: object, indent: int | None = None) -> str:
    """The original raises a TypeError for undefined variables, which hides their name."""
    if isinstance(value, jinja2.Undefined):
        str(value)  # StrictUndefined raises UndefinedError
    return jinja2.filters.do_tojson(context, value, indent)


def _template_line(error: BaseException, name: str) -> int | None:
    """Undefined variables carry no line number, the traceback does."""
    line = None
    traceback = error.__traceback__
    while traceback is not None:
        if Path(traceback.tb_frame.f_code.co_filename).name == name:
            line = traceback.tb_lineno
        traceback = traceback.tb_next
    return line
