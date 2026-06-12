#!/usr/bin/env python3
"""Local orchestration runner for the IVVQ WBS6 automation layer."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class StepResult:
    job: str
    status: str
    exit_code: int
    artifact: str


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _write_log(path: Path, command: list[str], env: dict[str, str], cwd: Path) -> int:
    with path.open("w", encoding="utf-8") as handle:
        handle.write(f"$ {' '.join(command)}\n")
        handle.write(f"cwd={cwd}\n")
        handle.write(f"env.PYTHONPATH={env.get('PYTHONPATH', '')}\n")
        handle.flush()
        proc = subprocess.run(
            command,
            cwd=str(cwd),
            env=env,
            stdout=handle,
            stderr=subprocess.STDOUT,
            check=False,
        )
        return proc.returncode


def _python_env(repo_root: Path) -> dict[str, str]:
    env = os.environ.copy()
    src = repo_root / "code" / "python" / "src"
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(src) if not existing else f"{src}:{existing}"
    return env


def _cpp_env(repo_root: Path) -> dict[str, str]:
    env = os.environ.copy()
    return env


def _matlab_command(repo_root: Path, matlab_bin: str) -> list[str]:
    matlab_root = repo_root / "code" / "matlab"
    command = (
        f"root = '{matlab_root.as_posix()}'; "
        "cd(root); "
        "setup_ivvq_sonar(root); "
        "cd(fullfile(root, 'tests')); "
        "wbs2_run_tests(); "
        "cd(root); "
        "package_ivvq_sonar_toolbox();"
    )
    return [matlab_bin, "-batch", command]


def _python_commands(repo_root: Path) -> list[tuple[str, list[str], dict[str, str], Path]]:
    python_root = repo_root / "code" / "python"
    return [
        (
            "python-tests",
            [sys.executable, "tests/wbs3_run_tests.py"],
            _python_env(repo_root),
            python_root,
        ),
    ]


def _cpp_commands(repo_root: Path, include_benchmark: bool) -> list[tuple[str, list[str], dict[str, str], Path]]:
    cpp_root = repo_root / "code" / "cpp"
    build_dir = cpp_root / "build"
    commands = [
        (
            "cpp-configure",
            ["cmake", "-S", str(cpp_root), "-B", str(build_dir)],
            _cpp_env(repo_root),
            repo_root,
        ),
        (
            "cpp-build-test",
            ["cmake", "--build", str(build_dir), "--target", "check"],
            _cpp_env(repo_root),
            repo_root,
        ),
    ]
    if include_benchmark:
        commands.append(
            (
                "cpp-benchmark",
                [str(build_dir / "ivvq_sonar_correlation_benchmark")],
                _cpp_env(repo_root),
                repo_root,
            )
        )
    return commands


def _matlab_step(repo_root: Path, matlab_bin: str) -> tuple[str, list[str], dict[str, str], Path]:
    matlab_root = repo_root / "code" / "matlab"
    env = os.environ.copy()
    temp_root = repo_root / "artifacts" / "matlab"
    env["HOME"] = str(temp_root / "home")
    env["MATLAB_PREFDIR"] = str(temp_root / "prefs")
    env["XDG_CONFIG_HOME"] = str(temp_root / "xdg")
    for key in ("HOME", "MATLAB_PREFDIR", "XDG_CONFIG_HOME"):
        Path(env[key]).mkdir(parents=True, exist_ok=True)
    return (
        "matlab-tests",
        _matlab_command(repo_root, matlab_bin),
        env,
        matlab_root,
    )


def _run_step(step_name: str, command: list[str], env: dict[str, str], cwd: Path, logs_dir: Path) -> StepResult:
    log_file = logs_dir / f"{step_name}.log"
    exit_code = _write_log(log_file, command, env, cwd)
    status = "PASS" if exit_code == 0 else "FAIL"
    return StepResult(job=step_name, status=status, exit_code=exit_code, artifact=str(log_file))


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the WBS6 automation flow locally.")
    parser.add_argument("--artifacts-dir", default="artifacts", help="Output directory for logs and summaries.")
    parser.add_argument(
        "--matlab-bin",
        default="/home/nuopel/Documents/Software/bin/glnxa64/MATLAB",
        help="Matlab binary used for WBS2 tests.",
    )
    parser.add_argument("--skip-matlab", action="store_true", help="Skip Matlab validation.")
    parser.add_argument("--skip-cpp", action="store_true", help="Skip C++ validation.")
    parser.add_argument("--require-matlab", action="store_true", help="Fail if Matlab is unavailable.")
    parser.add_argument("--with-benchmark", action="store_true", help="Run the C++ benchmark target.")
    parser.add_argument(
        "--collect-all",
        action="store_true",
        help="Keep running after a failure and record every step result.",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _repo_root()
    artifacts_dir = repo_root / args.artifacts_dir
    logs_dir = artifacts_dir / "logs"
    metrics_dir = artifacts_dir / "metrics"
    reports_dir = artifacts_dir / "reports"
    for directory in (logs_dir, metrics_dir, reports_dir):
        _ensure_dir(directory)

    steps: list[tuple[str, list[str], dict[str, str], Path]] = []
    steps.extend(_python_commands(repo_root))
    if not args.skip_cpp:
        steps.extend(_cpp_commands(repo_root, include_benchmark=args.with_benchmark))
    matlab_bin = Path(args.matlab_bin)
    matlab_available = matlab_bin.exists()
    if not args.skip_matlab and matlab_available:
        steps.append(_matlab_step(repo_root, args.matlab_bin))
    elif not args.skip_matlab and not matlab_available:
        results = [
            StepResult(
                job="matlab-tests",
                status="FAIL" if args.require_matlab else "WARNING",
                exit_code=1 if args.require_matlab else 0,
                artifact=str(repo_root / args.artifacts_dir / "logs" / "matlab-tests.log"),
            )
        ]
        if args.require_matlab:
            summary = {
                "status": "FAIL",
                "results": [asdict(result) for result in results],
            }
            status_path = metrics_dir / "status.json"
            with status_path.open("w", encoding="utf-8") as handle:
                json.dump(summary, handle, indent=2)
                handle.write("\n")
            report_path = reports_dir / "validation_report.md"
            with report_path.open("w", encoding="utf-8") as handle:
                handle.write("# Validation Report\n\n")
                handle.write("- overall status: FAIL\n")
                handle.write(f"- artifacts: {artifacts_dir.as_posix()}\n\n")
                handle.write("| Job | Status | Exit | Artifact |\n")
                handle.write("|---|---|---:|---|\n")
                for result in results:
                    handle.write(
                        f"| {result.job} | {result.status} | {result.exit_code} | {result.artifact} |\n"
                    )
            return 1
        steps.append(
            (
                "matlab-tests",
                ["echo", "Matlab binary not available; skipping Matlab validation."],
                os.environ.copy(),
                repo_root,
            )
        )

    results: list[StepResult] = []
    for job, command, env, cwd in steps:
        result = _run_step(job, command, env, cwd, logs_dir)
        results.append(result)
        if result.exit_code != 0 and not args.collect_all:
            break

    summary = {
        "status": "PASS" if all(result.exit_code == 0 for result in results) else "FAIL",
        "results": [asdict(result) for result in results],
    }
    status_path = metrics_dir / "status.json"
    with status_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")

    report_path = reports_dir / "validation_report.md"
    with report_path.open("w", encoding="utf-8") as handle:
        handle.write("# Validation Report\n\n")
        handle.write(f"- overall status: {summary['status']}\n")
        handle.write(f"- artifacts: {artifacts_dir.as_posix()}\n\n")
        handle.write("| Job | Status | Exit | Artifact |\n")
        handle.write("|---|---|---:|---|\n")
        for result in results:
            handle.write(
                f"| {result.job} | {result.status} | {result.exit_code} | {result.artifact} |\n"
            )

    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
