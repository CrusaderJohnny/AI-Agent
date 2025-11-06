import os.path
import subprocess
import sys

from google.genai import types


def run_python_file(working_directory: str, file_path: str, args=[]):
    try:
        working_path = os.path.abspath(working_directory)
        target_path = os.path.abspath(os.path.join(working_directory, file_path))
        if not target_path.startswith(working_path):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_path):
            return f'Error: File "{file_path}" not found.'
        if not target_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        result = subprocess.run(
            [sys.executable, target_path] + args,
            cwd=working_path,
            capture_output=True,
            text=True,
            timeout=30,
        )
        stdout = result.stdout or ""
        stderr = result.stderr or ""
        if not stdout and not stderr and result.returncode == 0:
            result = "No output produced"
        finished = f"STDOUT: {stdout}\nSTDERR:{stderr}".rstrip()
        if result.returncode != 0:
            finished += f"\nProcess exited with code {result.returncode}"
        return finished
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified python file from the given file_path",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file name to be located, relative to the current working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING, description="One CLI arg"),
                description="the args passed to the python file or function"
            )
        },
        required=["file_path"],
    ),
)