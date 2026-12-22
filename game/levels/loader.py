"""Load CSV tile maps from the assets directory."""

import csv


def load_level_data(level, rows, columns):
    data = [[-1] * columns for _ in range(rows)]
    with open(f"assets/level{level}_data.csv", newline="") as csvfile:
        for row_index, row in enumerate(csv.reader(csvfile, delimiter=",")):
            for column_index, tile in enumerate(row):
                data[row_index][column_index] = int(tile)
    return data
