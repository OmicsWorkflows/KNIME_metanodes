"""Standalone regeneration from the existing report records (no KNIME execution)."""
import argparse
from normalization_report_v2 import build_comparison_report
if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run_directory')
    p.add_argument('--no-browser-matrices', action='store_true', help='Do not generate offline matrix loader companions')
    args=p.parse_args()
    print(build_comparison_report(args.run_directory, prepare_browser_matrices=not args.no_browser_matrices))
