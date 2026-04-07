import argparse

from src.services.pipeline import run_batch


def main():
    """Run folder-based manuscript extraction inside the container."""
    parser = argparse.ArgumentParser(description="Process DOCX manuscripts from an input folder.")
    parser.add_argument("--input-dir", required=True, help="Folder containing .docx manuscripts.")
    parser.add_argument("--output-dir", required=True, help="Folder where JSON and CSV outputs are written.")
    args = parser.parse_args()

    run_batch(args.input_dir, args.output_dir)


if __name__ == "__main__":
    main()
