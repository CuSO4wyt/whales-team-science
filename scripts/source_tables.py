"""Normalize the figure values published with Wu, Wang & Evans (2019)."""
import argparse
import csv
from pathlib import Path

from openpyxl import load_workbook


def sheet_records(book, name):
    cells = iter(book[name].values)
    header = next(cells)
    return (dict(zip(header, row)) for row in cells)


def write(path, header, rows):
    with path.open("w", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(header)
        writer.writerows(rows)


def extract(data):
    publisher = data / "publisher"
    figure_rows = []
    for number in (2, 4):
        book = load_workbook(publisher / f"figure{number}.xlsx", read_only=True, data_only=True)
        panels = "abcdef" if number == 2 else "abc"
        for panel in panels:
            sheet = panel + "_main" if panel in "abc" else panel
            domain = {"a":"articles","b":"patents","c":"software","d":"articles","e":"patents","f":"software"}[panel]
            if number == 4:
                columns = {"Reference age":"reference_age", "Reference popularity":"reference_popularity"}
            elif panel in "abc":
                columns = {"Citations":"impact", "Disruption percentile":"disruption"}
            else:
                columns = {"Citation ratio":"impact", "Disruption ratio":"disruption"}
            for row in sheet_records(book, sheet):
                for col, metric in columns.items():
                    figure_rows.append((f"{number}{panel}",domain,row["Team size"],metric,row[col]))
        book.close()
    write(data/"publisher-values.csv", ("panel","domain","team_size","metric","published"), figure_rows)

    band_rows = []
    book = load_workbook(publisher/"figure3.xlsx", read_only=True, data_only=True)
    for row in sheet_records(book,"a"):
        for key, value in row.items():
            if key and key.endswith("%"):
                band_rows.append((row["Team size"],key,value))
    book.close()
    write(data/"published-figure3a.csv", ("team_size","stratum","published"), band_rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    extract(parser.parse_args().data)
