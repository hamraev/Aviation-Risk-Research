"""Generate fictional policy terms directly in DuckDB; no source records required."""
import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from scripts.download.http_download import file_sha256


# All distributions and dependencies below are invented for the lab. Hashing
# row keys, not random(), keeps the same draws across threads and batch sizes
# within a DuckDB version. Each three terms share a synthetic event and month.
PORTFOLIO = """
WITH base AS (
    SELECT i, i // 3 AS event_key, (i // 3) % 11 AS month_idx,
           (hash(i, {seed}, 1) % 19)::INT AS age,
           18 + (hash(i, {seed}, 2) % 65)::INT AS driver,
           (hash(i, {seed}, 3) % 1000)::INT AS district,
           (hash(i, {seed}, 4) % 100)::INT AS u,
           (hash(i, {seed}, 5) % 1000000) / 1000000.0 AS draw,
           (hash(i, {seed}, 6) % 1000000) / 1000000.0 AS severity,
           (1 + hash(i, {seed}, 7) % 12)::INT / 12.0 AS exposure,
           (hash(i, {seed}, 8) % 100)::INT AS elapsed
    FROM range({rows}) AS terms(i)
), terms AS (
    SELECT *,
           CASE WHEN district < 4 THEN 'Island'
                WHEN district < 315 THEN 'Coastal'
                WHEN district < 590 THEN 'Inland'
                WHEN district < 985 THEN 'Metro' END AS territory,
           CASE WHEN u >= IF(month_idx < 6, 3, 10)
                THEN 2000 + (hash(i, {seed}, 9) % 20001)::INT
                          + IF(month_idx >= 6, 2100, 0) END AS annual_mileage,
           (hash(i, {seed}, 10) % 100 < 64)::INT AS is_renewal
    FROM base
), draws AS (
    SELECT *, exposure * (0.07 + IF(driver < 25, 0.09, 0)
                        + IF(territory = 'Metro', 0.035, 0)
                        + IF(coalesce(annual_mileage, 12000) > 16000, 0.05, 0)
                        + IF(hash(event_key, {seed}, 11) % 25 = 0, 0.16, 0)) AS chance
    FROM terms
), counts AS (
    SELECT *, CASE WHEN draw < chance * 0.06 THEN 2
                   WHEN draw < chance THEN 1 ELSE 0 END AS claim_count
    FROM draws
)
SELECT i + 1 AS policy_id, event_key + 1 AS event_id,
       age AS vehicle_age, driver AS driver_age, territory, annual_mileage,
       exposure, claim_count, round(claim_count * (75 + 9000 * severity ** 3), 2) AS claim_amount,
       (DATE '2025-01-01' + to_months((month_idx + IF(month_idx >= 5, 1, 0))::INT)
        + to_days((hash(event_key, {seed}, 12) % 28)::INT))::DATE AS observation_date,
       claim_count / exposure AS claim_rate, (claim_count > 0)::INT AS any_claim,
       is_renewal, least(elapsed + 1, 75) AS duration_days, (elapsed >= 75)::INT AS censored,
       CASE WHEN claim_count > 0 THEN (hash(i, {seed}, 13) % 101)::INT / 100.0 END AS paid_fraction,
       (hash(i, {seed}, 14) % 401)::INT - 200 AS net_adjustment
FROM counts
"""


def generate(path, rows=24000, seed=42):
    """Create a Parquet file or reuse the same verified generation. Never overwrite."""
    if type(rows) is not int or rows < 1 or type(seed) is not int:
        raise ValueError('Supply a positive integer row count and integer seed')
    path = Path(path)
    if path.suffix.lower() != '.parquet':
        raise ValueError('The synthetic output must end in .parquet')
    path.parent.mkdir(parents=True, exist_ok=True)
    receipt = path.with_suffix('.synthetic.json')
    settings = dict(version=1, rows=rows, seed=seed, duckdb=duckdb.__version__)
    if path.is_symlink() or receipt.is_symlink():
        raise ValueError('Refusing a symlink destination')
    if path.exists() or receipt.exists():
        if (path.is_file() and receipt.is_file()
                and json.loads(receipt.read_text()) == dict(settings, sha256=file_sha256(path))):
            return path
        raise FileExistsError(f'Existing output is not this verified generation: {path}. Use a new path.')

    with TemporaryDirectory(dir=path.parent) as folder, duckdb.connect() as con:
        stage = Path(folder) / 'terms.parquet'
        con.execute('SET threads=2')
        con.execute("SET memory_limit='512MB'")
        con.sql(PORTFOLIO.format(rows=rows, seed=seed)).write_parquet(
            str(stage), compression='zstd', row_group_size=65536)
        if con.read_parquet(str(stage)).count('*').fetchone()[0] != rows:
            raise ValueError('Generated row count mismatch')
        manifest = Path(folder) / 'receipt.json'
        manifest.write_text(json.dumps(dict(settings, sha256=file_sha256(stage)), indent=2))
        os.link(stage, path)
        os.link(manifest, receipt)
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('reports/eda/portfolio.parquet'))
    parser.add_argument('--rows', type=int, default=24000)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    print(generate(args.output, args.rows, args.seed))
