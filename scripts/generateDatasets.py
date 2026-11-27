from sklearn.datasets import make_regression
from pathlib import Path
import pandas
import numpy
import os


def generate_dataset(number_rows, number_columns):
    x, y = make_regression(n_samples=number_rows, n_features=number_columns, random_state=0, noise=10)
    return list([(numpy.append(ex, ey)) for ex, ey in zip(x, y)])


def write_dataset_to_disk(dataset, dataset_name):
    df = pandas.DataFrame(dataset)
    current_dir = Path(os.getcwd())
    path = current_dir / dataset_name
    df.to_csv(path, index=False, header=False)


def run_dataset_generation(n_rows, n_columns, file_name):
    print('Starting generating dataset (', n_rows, ' rows x ', n_columns, ' columns )')
    dataset = generate_dataset(n_rows, n_columns)
    write_dataset_to_disk(dataset, file_name)
    print('Finished dataset (', n_rows, ' rows x ', n_columns, ' columns )', 'generation')


run_dataset_generation(20000*25, 5, './df/tiny_twenty_five_times_larger_dataset.csv')
