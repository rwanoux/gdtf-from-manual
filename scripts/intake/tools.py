"""External converters: run with a timeout, never through a shell, inputs as arguments.

Documentation files are untrusted: every converter gets explicit input formats
("svg:file.svg" for ImageMagick) so content cannot pick another decoder.
"""
import shutil
import subprocess

DEFAULT_TIMEOUT = 180


def have(binary):
    return shutil.which(binary) is not None


def run(command, timeout=DEFAULT_TIMEOUT, cwd=None):
    """(return code, stdout, stderr); a missing binary or a timeout is a failed run."""
    if not have(command[0]):
        return 127, "", f"{command[0]} not installed"
    try:
        result = subprocess.run([str(c) for c in command], capture_output=True, text=True,
                                timeout=timeout, cwd=cwd, errors="replace")
    except subprocess.TimeoutExpired:
        return 124, "", f"{command[0]} timed out after {timeout} s"
    return result.returncode, result.stdout, result.stderr


def output(command, timeout=DEFAULT_TIMEOUT):
    code, out, _err = run(command, timeout)
    return out if code == 0 else ""
