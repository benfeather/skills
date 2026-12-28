#!/usr/bin/env python3
"""Print the ten slowest tests in JUnit reports, and the time of all of them together.

usage: slowest_tests.py <junit.xml>...
"""

import sys
import xml.etree.ElementTree as ET

tests = [
    (float(case.get("time") or 0), case.get("classname") or "", case.get("name") or "")
    for path in sys.argv[1:]
    for case in ET.parse(path).iter("testcase")
]
print(f"{sum(seconds for seconds, _, _ in tests):8.3f} s  {len(tests)} tests")
for seconds, place, name in sorted(tests, reverse=True)[:10]:
    print(f"{seconds:8.3f} s  {place}  {name}")
