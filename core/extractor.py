
import re
import csv
import json
from pathlib import Path

class Extractor:

    patterns = {
        "ipv4": r'(?:\d{1,3}\.){3}\d{1,3}',
        "ipv6": r'([0-9a-fA-F:]+:+[0-9a-fA-F:]+)',
        "port": r':(\d+)',
        "country": r'\b[A-Z]{3}\b',
        "status": r'(healthy|offline|online)',
        "latency": r'(\d+\.\d+)'
    }

    @staticmethod
    def parse(line, options):

        data = {}

        for key, pattern in Extractor.patterns.items():

            if options.get(key):

                match = re.search(pattern, line)

                if match:
                    data[key] = match.group(1) if match.groups() else match.group()

        return data

    @staticmethod
    def extract(text, options):

        seen = set()
        results = []

        for line in text.splitlines():

            row = Extractor.parse(line, options)

            if row:

                unique = tuple(row.items())

                if unique not in seen:
                    seen.add(unique)
                    results.append(row)

        return results

    @staticmethod
    def export(results, path, export_type):

        export_type = export_type.lower()

        if export_type == "txt":

            with open(path, "w", encoding="utf-8") as f:

                for row in results:
                    f.write(" | ".join(str(v) for v in row.values()) + "\n")

        elif export_type == "csv":

            if not results:
                return

            with open(path, "w", newline="", encoding="utf-8") as f:

                writer = csv.DictWriter(
                    f,
                    fieldnames=results[0].keys()
                )

                writer.writeheader()
                writer.writerows(results)

        elif export_type == "json":

            with open(path, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=4)
