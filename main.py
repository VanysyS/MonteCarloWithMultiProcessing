import datetime
import os
import random
import csv
from concurrent.futures import ThreadPoolExecutor
from numba import njit


# Декоратор компілює код і знімає блокування GIL
@njit(nogil=True)
def CountPI(job):
    nins_local = 0
    for _ in range(job):
        x = random.random()
        y = random.random()
        if x ** 2 + y ** 2 <= 1.0:
            nins_local += 1
    return nins_local


if __name__ == '__main__':
    N_values = [1_000_000, 10_000_000, 100_000_000, 1_000_000_000, 10_000_000_000, 100_000_000_000]
    M_values = [1, 2, 4, 8, 16, 32, 64, 128]
    results_matrix = {n: {} for n in N_values}
    os.makedirs('results', exist_ok=True)

    for N in N_values:
        for M in M_values:
            amountOfJob = N // M
            remainder = N % M
            job = [amountOfJob + (1 if i < remainder else 0) for i in range(M)]

            start_t = datetime.datetime.now()

            with ThreadPoolExecutor(max_workers=M) as executor:
                results = list(executor.map(CountPI, job))

            nins_total = sum(results)
            MyPi = (4.0 * nins_total) / N
            Time = (datetime.datetime.now() - start_t).total_seconds()

            results_matrix[N][M] = Time
            print(f"N={N:<15} M={M:<3} | Pi={MyPi:<10.7f} | Time={Time:.4f}s")

    with open('results/pi_monte_carlo_parallel_results.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["N/M"] + M_values)

        for N in N_values:
            row = [N] + [results_matrix[N][m] for m in M_values]
            writer.writerow(row)