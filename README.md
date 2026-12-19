# CTest Proof

Read-only check for a CTest testcase that reports success without ever reaching its real assertion. Require a distinct stdout line from the intended assertion path, not a suite-wide count.

1. Add a unique marker such as `CONFIG_VALIDATED` **after** the important assertion succeeds. Keep the native CTest exit check.
2. Run `ctest --test-dir build --output-junit report.xml`.
3. Run `python ctest_proof.py report.xml --test config --witness CONFIG_VALIDATED`.

Exit 0 only if exactly one testcase matches by name, has no failure/error/skip element, and contains the marker on its own line inside `system-out`. Exit 1 for missing witness, test or duplicate matches; exit 2 for invalid input. For maximum portability use UTF-8 XML and a literal ASCII marker. Python standard library only.

The test itself should still fail when its fixture is missing. If you control the CMake project, also set the correct `WORKING_DIRECTORY` or pass an absolute fixture path. The checker does not prove assertions were run if a test emits its witness unconditionally; keep the witness just after the meaningful assertion.

## Reproduce with CTest

With CMake and Ninja installed, configure two separate directories:

    cmake -G Ninja -S examples -B .qa/broken
    ctest --test-dir .qa/broken --output-junit broken.xml
    python ctest_proof.py broken.xml --test config --witness CONFIG_VALIDATED

CTest reports one pass, but the checker rejects it. Repeat with a fresh directory and add `-DFIX_WORKDIR=ON` to configure. The same testcase emits the marker and the checker passes. Verified with CTest 4.5.1 on Windows; the fixture uses CMake scripts, not a compiler.
