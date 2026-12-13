# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Prints every skipped test with the source line that skips it, then the surefire totals,
# so the test summary and the skip report are the last output of the CI test run.
import glob
import os
import xml.etree.ElementTree as ET


def skip_source(classname, name):
    path = os.path.join("src", "test", "java", *classname.split(".")) + ".java"
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    for i, line in enumerate(lines):
        if "void " + name + "(" in line:
            for prev in reversed(lines[max(0, i - 4):i]):
                if "@Disabled" in prev:
                    return prev.strip()
            for body in lines[i + 1:i + 15]:
                if "assume" in body:
                    return body.strip()
    return ""


totals = [0, 0, 0, 0]
skipped = []
for report in sorted(glob.glob("target/surefire-reports/TEST-*.xml")):
    root = ET.parse(report).getroot()
    for idx, key in enumerate(("tests", "failures", "errors", "skipped")):
        totals[idx] += int(root.get(key, 0))
    for case in root.iter("testcase"):
        skip = case.find("skipped")
        if skip is not None:
            cls, name = case.get("classname"), case.get("name").split("(")[0]
            message = (skip.get("message") or "").strip()
            skipped.append((cls, name, message, skip_source(cls, name)))

print("Skipped tests (%d):" % len(skipped))
for cls, name, message, source in skipped:
    print("  SKIPPED %s#%s -- %s | source: %s" % (cls, name, message or "no message", source or "n/a"))
print("Surefire totals: Tests run: %d, Failures: %d, Errors: %d, Skipped: %d" % tuple(totals))
