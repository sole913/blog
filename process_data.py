#!/usr/bin/env python3
"""CSV/Parquet 파일에서 주요 필드만 읽어 한 줄씩 출력하는 스크립트.

대용량 파일(수천만 행)을 효율적으로 처리하기 위해:
- 필요한 4개 컬럼만 선택적으로 읽음
- Parquet: PyArrow로 배치 단위 스트리밍 읽기
- CSV: pandas chunked 읽기
"""

import argparse
import sys
from pathlib import Path

COLUMNS = ["fet", "full master", "waiver", "msg"]


def process_parquet(filepath: str) -> None:
    import pyarrow.parquet as pq

    parquet_file = pq.ParquetFile(filepath)
    for batch in parquet_file.iter_batches(batch_size=10_000, columns=COLUMNS):
        df = batch.to_pandas()
        for row in df.itertuples(index=False):
            print("\t".join(str(v) for v in row))


def process_csv(filepath: str) -> None:
    import pandas as pd

    for chunk in pd.read_csv(filepath, usecols=COLUMNS, chunksize=10_000):
        for row in chunk.itertuples(index=False):
            print("\t".join(str(v) for v in row))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CSV/Parquet 파일에서 주요 필드를 한 줄씩 출력"
    )
    parser.add_argument("file", help="입력 CSV 또는 Parquet 파일 경로")
    args = parser.parse_args()

    filepath = Path(args.file)
    if not filepath.exists():
        print(f"Error: 파일을 찾을 수 없습니다: {filepath}", file=sys.stderr)
        sys.exit(1)

    suffix = filepath.suffix.lower()
    if suffix == ".parquet":
        process_parquet(str(filepath))
    elif suffix == ".csv":
        process_csv(str(filepath))
    else:
        print(f"Error: 지원하지 않는 형식입니다: {suffix}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
