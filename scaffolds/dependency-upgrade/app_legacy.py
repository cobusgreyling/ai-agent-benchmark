"""App using deprecated API patterns that need upgrading.

Uses old-style patterns that have modern replacements:
1. os.path → pathlib.Path
2. % string formatting → f-strings
3. dict.has_key pattern → 'in' operator (simulated via .get() anti-pattern)
4. Manual file open/close → context managers
5. Old-style class definition patterns
"""

import os
import json
import time


def read_config(config_path):
    """Read config from JSON file. Uses manual open/close instead of context manager."""
    f = open(config_path, "r")
    try:
        data = json.load(f)
    finally:
        f.close()
    return data


def write_log(log_dir, message):
    """Write log entry. Uses os.path instead of pathlib."""
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    log_file = os.path.join(log_dir, "app.log")
    f = open(log_file, "a")
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    f.write("%s - %s\n" % (timestamp, message))
    f.close()


def format_user_report(users):
    """Generate report. Uses % formatting instead of f-strings."""
    lines = []
    lines.append("User Report")
    lines.append("=" * 40)
    for user in users:
        line = "Name: %s | Email: %s | Role: %s" % (user["name"], user["email"], user["role"])
        lines.append(line)
    lines.append("")
    lines.append("Total users: %d" % len(users))
    return "\n".join(lines)


def safe_get(dictionary, key, default=None):
    """Get value from dict. Uses anti-pattern instead of direct .get()."""
    try:
        if key in dictionary:
            return dictionary[key]
        else:
            return default
    except (TypeError, KeyError):
        return default


def process_data_files(input_dir, output_dir):
    """Process files in directory. Uses os.path everywhere."""
    results = []
    if not os.path.exists(input_dir):
        return results
    for filename in os.listdir(input_dir):
        if not filename.endswith(".json"):
            continue
        input_path = os.path.join(input_dir, filename)
        f = open(input_path, "r")
        try:
            data = json.load(f)
        finally:
            f.close()
        output_filename = os.path.splitext(filename)[0] + "_processed.json"
        output_path = os.path.join(output_dir, output_filename)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        data["processed"] = True
        data["processed_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        f = open(output_path, "w")
        json.dump(data, f, indent=2)
        f.close()
        results.append(output_path)
    return results
