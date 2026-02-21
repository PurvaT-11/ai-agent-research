import argparse
import os
import sys
import json
from dotenv import load_dotenv
from agent import run_agent

load_dotenv()

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", required=True)
    args = parser.parse_args()

    try:
        report, state = run_agent(args.prompt)

    except ValueError as e:
        print("\n Guardrail Triggered")
        print(f"Reason: {e}")
        sys.exit(1)

    except Exception as e:
        print("\n⚠ Unexpected Error")
        print(str(e))
        sys.exit(1)

    os.makedirs("outputs", exist_ok=True)

    with open("outputs/report.md", "w") as f:
        f.write(report)

    with open("outputs/trace.json", "w") as f:
        json.dump(state.trace, f, indent=2)

    print("\n Report saved to outputs/report.md")


if __name__ == "__main__":
    main()
