# Observed reference implementation report

A separate temporary Git checkout was initialized and the current default kit
installed. Existing single-SKU Store was copied unchanged, then the complete
batch specification and public acceptance tests were added. Before changing the
implementation, 12 tests ran, with 15 error instances (missing batch API,
including subtests). After implementing the delta, 12/12 tests passed. Public
tests were unchanged; the full profile was installed in a fresh checkout and
the checker, scheduler preview, metrics and 12 tests passed there as well.

Independent reviewer reran the 12 tests and verified all eight ACs:
AC-01/03 test_success_and_replay; AC-02 test_insufficient_rolls_back;
AC-04 test_concurrent_orders; AC-05 test_cancel_and_restart; AC-06
test_invalid_orders; AC-07 test_legacy_schema plus previous tests;
AC-08 test_injected_failure. No functional blocker found. Reviewer requested
completion of the fixture's definition, planning and task artifacts, updated
after review. No external model comparison or remote CI is claimed.

The fixture's tasks remain unchecked intentionally so future evaluations start
from the same task contract. The source implementation is the executable
reference outcome, not the benchmark agent's preloaded answer.
