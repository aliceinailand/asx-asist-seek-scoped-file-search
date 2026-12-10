from __future__ import annotations

import marshal
from pathlib import Path
from types import CodeType


RUNTIME = Path(__file__).resolve().parent / "runtime"


def normalized_code(code: CodeType, filename: str) -> CodeType:
    constants = tuple(
        normalized_code(value, filename) if isinstance(value, CodeType) else value
        for value in code.co_consts
    )
    return code.replace(co_filename=filename, co_consts=constants)


def main() -> None:
    for path in sorted(RUNTIME.glob("*.cpython-312.pyc")):
        data = path.read_bytes()
        module_name = path.name.split(".", 1)[0]
        code = marshal.loads(data[16:])
        path.write_bytes(data[:16] + marshal.dumps(normalized_code(code, f"{module_name}.py")))


if __name__ == "__main__":
    main()
