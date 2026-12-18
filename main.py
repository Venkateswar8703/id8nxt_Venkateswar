import argparse

from examples.sample_cases import CASES
from groundedness import check_groundedness
from groundedness.web import application

app = application


def main() -> None:
    parser = argparse.ArgumentParser(description="Check claims against a policy.")
    parser.add_argument("--reference")
    parser.add_argument("--answer")
    args = parser.parse_args()
    if (args.reference is None) != (args.answer is None):
        parser.error("Provide both --reference and --answer.")
    cases = CASES if args.reference is None else [(args.reference, args.answer)]
    for index, (reference, answer) in enumerate(cases, 1):
        try:
            report = check_groundedness(reference, answer)
        except ValueError as error:
            parser.error(str(error))
        print(f"\nCase {index}\nAnswer: {answer}\nOverall: {report['verdict']}")
        for item in report["claims"]:
            print(f"  Claim: {item['claim']}")
            print(f"  Verdict: {item['verdict']} (keyword coverage {item['score']:.0%})")
            print(f"  Evidence: {item['evidence'] or 'None'}")
            print(f"  Explanation: {item['explanation']}")


if __name__ == "__main__":
    main()
