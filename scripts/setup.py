"""Installs the tool inside this folder: .venv\\ with the Python packages, and llm\\ with llama.cpp
and the model. Standard library only; no admin rights, nothing system-wide. Safe to run again.

    python scripts/setup.py [--dry-run] [--offline FOLDER] [--cpu | --gpu] [--no-llm]
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
LLM = ROOT / "llm"
WINDOWS = os.name == "nt"
PYTHON = VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")


class Download(NamedTuple):
    name: str
    url: str
    size: int
    sha256: str


LLAMA_TAG = "b12774"
_RELEASE = f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/"


def _llama(name, size, sha256):
    return Download(name, _RELEASE + name, size, sha256)


CPU_ZIPS = [_llama(f"llama-{LLAMA_TAG}-bin-win-cpu-x64.zip", 25288075,
                   "44b70b20f3374eec3d16a002beceefef33cc3565678caeb3eea5f6cacba61836")]
GPU_ZIPS = [_llama(f"llama-{LLAMA_TAG}-bin-win-cuda-12.4-x64.zip", 357985904,
                   "7c2f8e99f7ffe244e5cba92e6c2b65f1d04fbabe8d4eb304d3fa200778ccf8f3"),
            _llama("cudart-llama-bin-win-cuda-12.4-x64.zip", 391443627,
                   "8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6")]
MODEL_REPO = "unsloth/Qwen3.5-4B-GGUF"      # Apache 2.0
MODEL_NAME = "Qwen3.5-4B-Q4_K_M.gguf"
MODEL = Download(MODEL_NAME,
                 f"https://huggingface.co/{MODEL_REPO}/resolve/e87f176479d0855a907a41277aca2f8ee7a09523/{MODEL_NAME}",
                 2740937888, "00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4")


class SetupError(Exception):
    pass


def main(argv=None) -> int:
    args = _arguments(argv)
    try:
        if args.offline and not args.offline.is_dir():
            raise SetupError(f"no such folder: {args.offline}")
        _python_part(args)
        if not args.no_llm:
            _llm_part(args)
    except (SetupError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        print(f"setup: {error}", file=sys.stderr)
        return 1
    print("dry run: nothing was changed" if args.dry_run else
          "done. Next: tsel.cmd llm start" if WINDOWS and not args.no_llm else "done.")
    return 0


def _arguments(argv):
    parser = argparse.ArgumentParser(description="Install tsel inside its own folder.")
    parser.add_argument("--dry-run", action="store_true", help="only say what would be done")
    parser.add_argument("--offline", type=Path, metavar="FOLDER",
                        help="take the llama.cpp zips, the model and (in FOLDER/wheels) the "
                             "Python packages from this folder")
    device = parser.add_mutually_exclusive_group()
    device.add_argument("--cpu", action="store_true", help="CPU build only")
    device.add_argument("--gpu", action="store_true", help="CUDA build even without nvidia-smi")
    parser.add_argument("--no-llm", action="store_true", help="Python packages only")
    return parser.parse_args(argv)


# Python

def _python_part(args) -> None:
    pip = [str(PYTHON), "-m", "pip", "install", "--no-cache-dir", "--disable-pip-version-check"]
    wheels = args.offline / "wheels" if args.offline else None
    if wheels and wheels.is_dir():
        pip += ["--no-index", "--find-links", str(wheels.resolve())]
    pip += ["-e", str(ROOT)]
    usable = _runs([str(PYTHON), "-c", ""])
    if args.dry_run:
        print(f"Python: {'keep' if usable else 'create'} {VENV}; run: {subprocess.list2cmdline(pip)}")
        return
    if not usable:
        if sys.version_info < (3, 12):
            raise SetupError(f"Python 3.12 or newer is needed, this is {sys.version.split()[0]}")
        print(f"Python: creating {VENV}", flush=True)
        subprocess.run([sys.executable, "-m", "venv", "--clear", str(VENV)], check=True)
    if not _runs([str(PYTHON), "-m", "pip", "--version"]):     # a .venv made by uv has no pip
        subprocess.run([str(PYTHON), "-m", "ensurepip"], check=True)
    print("Python: installing the packages of pyproject.toml", flush=True)
    subprocess.run(pip, check=True)
    subprocess.run([str(PYTHON), "-c", "import numpy, sklearn, xgboost, yaml, tsel"], check=True)


def _runs(command) -> bool:
    try:
        return subprocess.run(command, capture_output=True).returncode == 0
    except OSError:
        return False


# llama.cpp and the model

def _llm_part(args) -> None:
    if not WINDOWS:
        print("llm: only Windows builds are downloaded; put llama-server on PATH and the model "
              f"at {LLM / 'model.gguf'}")
        return
    gpu = not args.cpu and (args.gpu or shutil.which("nvidia-smi") is not None)
    print(f"llm: {'CPU and CUDA builds' if gpu else 'CPU build only'}")
    _install_llama(args, LLM / "llama.cpp", CPU_ZIPS, ["llama-server.exe"])
    if gpu:
        _install_llama(args, LLM / "llama.cpp-cuda", GPU_ZIPS, ["llama-server.exe", "cudart64_12.dll"])
    _install_model(args)


def _install_llama(args, folder: Path, zips: list[Download], needed: list[str]) -> None:
    if all(any(folder.rglob(name)) for name in needed):
        print(f"  {folder}: already there")
        return
    for item in zips:
        if args.dry_run:
            _describe(args, item)
            continue
        archive = _fetch(args, item)
        with zipfile.ZipFile(archive) as opened:
            opened.extractall(folder)
        if not args.offline:
            archive.unlink()
    if not args.dry_run:
        (LLM / "llama_cpp_version.txt").write_text(LLAMA_TAG + "\n", encoding="utf-8")


def _install_model(args) -> None:
    target = LLM / "model.gguf"
    if target.exists():
        print(f"  {target}: already there, not checked again")
        return
    if args.dry_run:
        _describe(args, MODEL)
        return
    source = _fetch(args, MODEL)
    if args.offline:
        part = target.with_suffix(".part")
        shutil.copyfile(source, part)
        part.replace(target)
    else:
        source.replace(target)
    (LLM / "model_source.txt").write_text(f"{MODEL_REPO}/{MODEL.name}\n", encoding="utf-8")


def _describe(args, item: Download) -> None:
    where = args.offline / item.name if args.offline else item.url
    found = "" if not args.offline else " (found)" if where.is_file() else " (MISSING)"
    print(f"  needs {where}{found}\n    {item.size} bytes, sha256 {item.sha256}")


def _fetch(args, item: Download) -> Path:
    """The file, from the offline folder or downloaded into llm/, with the pinned checksum."""
    if args.offline:
        path = args.offline / item.name
        if not path.is_file():
            raise SetupError(f"{path} is missing; get it from {item.url}")
        print(f"  checking {path}", flush=True)
        with path.open("rb") as stream:
            _check(item, hashlib.file_digest(stream, "sha256").hexdigest(), path)
        LLM.mkdir(exist_ok=True)
        return path
    LLM.mkdir(exist_ok=True)
    part = LLM / (item.name + ".part")
    print(f"  downloading {item.url} ({item.size / 1e6:.0f} MB)", flush=True)
    digest = hashlib.sha256()
    try:
        with urllib.request.urlopen(item.url, timeout=60) as response, part.open("wb") as out:
            while block := response.read(1 << 20):
                digest.update(block)
                out.write(block)
        _check(item, digest.hexdigest(), item.url)
    except (OSError, SetupError) as error:
        part.unlink(missing_ok=True)
        raise SetupError(f"{item.url}: {error}\nWithout downloads: see --offline") from error
    return part.replace(LLM / item.name)


def _check(item: Download, found: str, where) -> None:
    if found != item.sha256:
        raise SetupError(f"wrong sha256 of {where}: {found}, expected {item.sha256}")


if __name__ == "__main__":
    sys.exit(main())
