"""Cache the USD price levels for the two Table 2 FTSE proxies."""

import argparse
from datetime import date, timedelta
from getpass import getuser
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import pandas as pd
from requests.certs import where as ca_bundle_path

from atomic_io import atomic_write_bytes
from settings import END_DATE, START_DATE, config

FTSE_TICKERS = {"developed_ex_us": "AWDVXU$", "emerging": "AWALEG$"}


def ftse_cache_path():
    """Name the cache with the committed request dates."""
    return config("DATA_DIR") / f"raw/wrds/table2_ftse_levels_{START_DATE}_{END_DATE}.parquet"


def pull_ftse_levels(refresh=False):
    """Read daily index levels from WRDS and write the local raw cache."""
    output = ftse_cache_path()
    if output.is_file() and not refresh:
        return

    import psycopg

    start = date.fromisoformat(START_DATE)
    # The Windows libpq build may not open the CA bundle under a Unicode project path.
    with TemporaryDirectory(prefix="wrds-ca-") as temporary:
        ca_bundle = Path(temporary) / "roots.pem"
        copyfile(ca_bundle_path(), ca_bundle)
        with psycopg.connect(
            host="wrds-pgdata.wharton.upenn.edu",
            port=9737,
            dbname="wrds",
            user=config("WRDS_USERNAME", default=getuser(), cast=str),
            sslmode="verify-full",
            sslrootcert=str(ca_bundle),
            connect_timeout=15,
            options="-c default_transaction_read_only=on -c statement_timeout=90000",
        ) as connection, connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT dsindexmnem, isocurrcode, valuedate, pi_
                FROM tr_ds_equities.wrds_ds_indexmerged
                WHERE dsindexmnem = ANY(%s) AND valuedate BETWEEN %s AND %s
                ORDER BY dsindexmnem, valuedate
                """,
                (list(FTSE_TICKERS.values()), start - timedelta(days=31), END_DATE),
            )
            levels = pd.DataFrame(cursor.fetchall(), columns=[col.name for col in cursor.description])

    if set(levels["dsindexmnem"]) != set(FTSE_TICKERS.values()):
        raise ValueError("WRDS did not return both Table 2 FTSE indexes")
    levels["valuedate"] = pd.to_datetime(levels["valuedate"])
    levels["pi_"] = pd.to_numeric(levels["pi_"], errors="raise")
    prior = levels.loc[levels["valuedate"].lt(pd.Timestamp(start)) & levels["pi_"].gt(0)]
    if set(prior["dsindexmnem"]) != set(FTSE_TICKERS.values()):
        raise ValueError("WRDS did not return a pre-sample FTSE quote for both indexes")

    atomic_write_bytes(output, levels.to_parquet(index=False))
    print(f"Cached {len(levels):,} FTSE price observations through {levels['valuedate'].max():%Y-%m-%d}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    pull_ftse_levels(parser.parse_args().refresh)
