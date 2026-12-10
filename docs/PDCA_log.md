# PDCA Log: Search and Issue Reliability

## Plan
Problem: After a book is issued, the Available copy count must go back to the correct value when it is returned. In testing, book 10002 stayed at Available 0 until it was returned by Issue ID.

Goal: Available copies always match the issued records.

Target: 0 mismatches in 10 issue and return tests.

## Do
1. Used the Issue ID to return a book, rather than the Member ID.
2. Checked the Available count on the Dashboard after each issue and return.
3. Tested with book 10002 (Introduction to Algorithms) and member records.
4. Recorded the timing of search (2.9 ms) and Category Summary (10.0 ms) as baseline measurements.

## Check
Result: After return by Issue ID, the Available count went back up and matched the Dashboard after Refresh.

Observations:
- Issuing to an unknown Member ID showed "Member not found", as expected.
- Typing an ISBN into the Member ID field caused the same error, which is a user input mistake, not a code fault.
- Mismatches found so far: 1 (book 10002 left issued). Tests run: 2 issue and return cycles.

Gap: 10 tests have not been completed yet.

## Act
Standardised the return steps in the user manual: enter the Issue ID, click Return Book, then Refresh the Dashboard.

