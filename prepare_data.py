"""od_analysis.ipynb에서 쓰는 data/ 폴더의 파일을 원본에서 다시 만드는 스크립트.

원본 (서울 열린데이터광장 '수도권 생활이동 (출발-도착지 기준)', OA-22300):
  - seoul_purpose_admdong3_20250320.zip -> seoul_purpose_admdong3_final_20250320.csv
  - seoul_purpose_admdong3_20240320.zip -> seoul_purpose_admdong3_final_20240320.csv
행정동 경계: https://github.com/vuski/admdongkor (HangJeongDong_ver20230101.geojson)

원본 파일을 raw/ 폴더에 넣고 실행하면 data/ 폴더에 결과가 저장됩니다.
    python prepare_data.py
"""
import os

import geopandas as gpd
import pandas as pd

RAW = "raw"
OUT = "data"
COLS = ["o_admdong_cd", "d_admdong_cd", "st_time_cd", "fns_time_cd", "move_dist", "cnt"]
TYPES = {
    "o_admdong_cd": "int32", "d_admdong_cd": "int32",
    "st_time_cd": "int16", "fns_time_cd": "int16",
    "move_dist": "float32", "cnt": "float32",
}


def seoul_od(csv_path: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(csv_path, usecols=COLS, low_memory=False)
    except UnicodeDecodeError:  # 열린데이터광장 원본은 CP949 인코딩인 경우가 많음
        df = pd.read_csv(csv_path, usecols=COLS, low_memory=False, encoding="cp949")
    for c in ["o_admdong_cd", "d_admdong_cd", "st_time_cd", "fns_time_cd"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["o_admdong_cd", "d_admdong_cd"])
    seoul = (df["o_admdong_cd"] // 1_000_000 == 11) & (df["d_admdong_cd"] // 1_000_000 == 11)
    df = df[seoul].astype(TYPES)
    return df.sort_values(["o_admdong_cd", "d_admdong_cd", "st_time_cd"]).reset_index(drop=True)


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    for year in ["2025", "2024"]:
        df = seoul_od(os.path.join(RAW, f"seoul_purpose_admdong3_final_{year}0320.csv"))
        df.to_parquet(os.path.join(OUT, f"seoul_od_{year}.parquet"), compression="zstd", compression_level=22)
        print(f"{year}: {len(df):,} rows")

    geo = gpd.read_file(os.path.join(RAW, "HangJeongDong_ver20230101.geojson"))
    geo[geo["sido"] == "11"].to_file(os.path.join(OUT, "seoul_dong.geojson"), driver="GeoJSON")
    print("seoul_dong.geojson saved")


if __name__ == "__main__":
    main()
