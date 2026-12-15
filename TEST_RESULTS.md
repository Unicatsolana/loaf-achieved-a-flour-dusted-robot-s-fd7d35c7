# Test results

Gate from RULES.txt: `/output/entry.png` a whole PNG or JPEG, at most
1 MiB (1,048,576 bytes) and 1024 by 1024 pixels.

Runs (grader flags, `python3 -P -s main.py <dir>`):

- Output: `entry.png`, PNG, RGB, 1024x1024.
- Size: 467,595 bytes — under the 1,048,576-byte cap.
- Determinism: two runs produced identical sha256
  `9eb935806e5c1861686312188dbb0bef488cb770e99fddf23cc84b552f817724`.
- Runtime: about 7-12 s per run locally, well under the 60 s run budget.
- Visual check: rendered and inspected three times during the build;
  composition fixes per round are recorded in CANDIDATES.md. Final image
  reads at a glance: flour-dusted robot centre, one glowing squinting eye,
  both arms hoisting the tilted board, loaf sagging off the low end.
