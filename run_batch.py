import argparse
import subprocess
from pathlib import Path


IMAGE_NAME = "docai-batch"


def _docker_mount_path(path: Path) -> str:
    """Convert a Windows path to a Docker-friendly mount path."""
    return path.resolve().as_posix()


def main():
    """Build the image if needed and run the batch job in Docker using host folders."""
    parser = argparse.ArgumentParser(description="Run DocAI batch extraction through Docker.")
    parser.add_argument("input_dir", help="Windows folder containing .docx files.")
    parser.add_argument("output_dir", help="Windows folder where outputs should be written.")
    parser.add_argument("--build", action="store_true", help="Build the Docker image before running.")
    args = parser.parse_args()

    input_dir = Path(args.input_dir).expanduser()
    output_dir = Path(args.output_dir).expanduser()
    logs_dir = Path("logs").resolve()

    if not input_dir.exists() or not input_dir.is_dir():
        raise SystemExit(f"Input folder does not exist: {input_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)

    if args.build:
        subprocess.run(["docker", "build", "-t", IMAGE_NAME, "."], check=True)

    command = [
        "docker", "run", "--rm",
        "--env-file", ".env",
        "-v", f"{_docker_mount_path(input_dir)}:/data/input",
        "-v", f"{_docker_mount_path(output_dir)}:/data/output",
        "-v", f"{_docker_mount_path(logs_dir)}:/app/logs",
        IMAGE_NAME,
        "python", "-m", "src.services.batch_runner",
        "--input-dir", "/data/input",
        "--output-dir", "/data/output",
    ]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
