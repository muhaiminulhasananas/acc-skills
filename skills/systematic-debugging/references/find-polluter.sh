#!/usr/bin/env bash
# Bisection script: find which test creates an unwanted file or state.
# Usage: ./find-polluter.sh <file_or_dir_to_check> <test_pattern> [test_command]
# Example (web):    ./find-polluter.sh '.git' 'src/**/*.test.ts'
# Example (Android): ./find-polluter.sh 'app/build/polluted' 'src/test/**/*.kt' './gradlew test --tests'
#   (with ./gradlew, the pattern is matched against test files, and each
#    file is run with --tests <ClassName> derived from its file name)

set -e

if [ $# -lt 2 ]; then
  echo "Usage: $0 <file_to_check> <test_pattern> [test_command]"
  echo "Example: $0 '.git' 'src/**/*.test.ts'"
  exit 1
fi

POLLUTION_CHECK="$1"
TEST_PATTERN="$2"
TEST_CMD="${3:-npm test}"

echo "Searching for the test that creates: $POLLUTION_CHECK"
echo "Test pattern: $TEST_PATTERN"
echo "Test command: $TEST_CMD"
echo ""

# find -path cannot match '**/' against zero directory levels, so a pattern
# like src/**/*.test.ts would skip src/top.test.ts; also try the pattern
# with '**/' collapsed to cover files directly under the base directory.
TEST_PATTERN="${TEST_PATTERN#./}"
TEST_FILES=$(find . \( -path "./$TEST_PATTERN" -o -path "./${TEST_PATTERN//\*\*\//}" \) | sort -u)
if [ -z "$TEST_FILES" ]; then
  TOTAL=0
else
  TOTAL=$(printf '%s\n' "$TEST_FILES" | wc -l | tr -d ' ')
fi

echo "Found $TOTAL test files"
echo ""

COUNT=0
for TEST_FILE in $TEST_FILES; do
  COUNT=$((COUNT + 1))

  # Skip if pollution already exists
  if [ -e "$POLLUTION_CHECK" ]; then
    echo "Pollution already exists before test $COUNT/$TOTAL"
    echo "Skipping: $TEST_FILE"
    continue
  fi

  echo "[$COUNT/$TOTAL] Testing: $TEST_FILE"

  # Run the test (gradle takes a class name, not a file path)
  if [[ "$TEST_CMD" == *"gradlew"* ]]; then
    CLASS_NAME=$(basename "$TEST_FILE" | sed 's/\.[^.]*$//')
    $TEST_CMD "$CLASS_NAME" > /dev/null 2>&1 || true
  else
    $TEST_CMD "$TEST_FILE" > /dev/null 2>&1 || true
  fi

  # Check if pollution appeared
  if [ -e "$POLLUTION_CHECK" ]; then
    echo ""
    echo "FOUND POLLUTER!"
    echo "   Test: $TEST_FILE"
    echo "   Created: $POLLUTION_CHECK"
    echo ""
    echo "Pollution details:"
    ls -la "$POLLUTION_CHECK"
    echo ""
    echo "To investigate:"
    echo "  $TEST_CMD $TEST_FILE    # Run this test alone"
    echo "  cat $TEST_FILE          # Review the test code"
    exit 1
  fi
done

echo ""
echo "No polluter found - all tests clean!"
exit 0
