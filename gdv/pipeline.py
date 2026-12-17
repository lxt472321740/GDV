"""Entry point for Reliable Skill Evolution with GDV (Algorithm 1)."""

import argparse
import yaml


def main() -> None:
    parser = argparse.ArgumentParser(description="Run GDV skill evolution.")
    parser.add_argument("--config", type=str, default="configs/gdv_default.yaml")
    parser.add_argument("--benchmark", type=str, default="mobileworld")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    print(f"[GDV] Loaded config for benchmark={args.benchmark}: {cfg}")


if __name__ == "__main__":
    main()
