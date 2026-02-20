import argparse
import os
from dotenv import load_dotenv
from agent import run_agent
import json

load_dotenv()

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", required=True)
    args = parser.parse_args()

    report, state = run_agent(args.prompt)

    os.makedirs("outputs", exist_ok=True)

    with open("outputs/report.md", "w") as f:
        f.write(report)

    with open("outputs/trace.json", "w") as f:
        json.dump(state.trace, f, indent=2)

    print("\nReport saved to outputs/report.md")

if __name__ == "__main__":
    main()
