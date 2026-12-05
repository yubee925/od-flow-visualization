# 서울 행정동 간 이동(OD) 흐름 시각화

서울시 행정동 단위 생활이동 데이터(2025년 3월 20일)를 가공해 **출발지(Origin) → 도착지(Destination) 이동량**을 집계하고, [Flowmap.city](https://www.flowmap.city/)로 서울 내부 이동 흐름을 시각화하고, 시간대·공간별 이동 패턴을 분석한 실습입니다.

2025년 1학기 **스마트시티의 이론과 실제** 수업 실습

🔗 **시각화 결과 보기:** https://app.flowmap.city/public/5e571c67-0909-4176-9076-eb156aece67b

## 데이터 정제와 Flowmap 시각화 (`main.ipynb`)

### 1. OD 데이터 불러오기 및 정제
- 행정동 단위 목적별 이동 데이터(`seoul_purpose_admdong3_final_20250320.csv`, 약 1,165만 행) 사용
- 출발·도착 행정동 코드를 숫자로 변환하고 잘못된 값 제거
- 처리 속도를 위해 Parquet 형식으로 저장

### 2. 시간 코드 변환
- `0~23`(정시), `700`·`720`(7시 0분·20분), `1720`(17시 20분) 등 섞여 있는 시간 코드를 **분 단위**로 통일

### 3. 이동량 집계
- 출발 행정동 × 도착 행정동 × 출발 시각 단위로 그룹화
  - 이동 인구수(`cnt`) 합계
  - 평균 이동거리(`move_dist`), 평균 소요시간(`move_time`)
- 행정동별 **통행발생량(O_FLOW)**과 **통행도착량(D_FLOW)** 계산

### 4. 공간 정보 결합
- 행정동 경계 GeoJSON에서 각 동의 중심점(centroid) 좌표 추출
- 출발지·도착지에 행정동 이름과 좌표를 결합
- 행정동 코드가 `11`로 시작하는 **서울 내부 이동만 필터링** (약 146만 건)
- 출발 시각을 2025-03-20 기준 날짜·시간(`ST_TIME`)으로 변환

### 5. Flowmap 시각화
- 결과 파일 두 개를 Flowmap.city에 올려 이동 흐름 지도 작성

| 데이터 | 컬럼 매핑 |
|---|---|
| `seoul_location` | id = `adm_cd2`, name = `adm_nm`, lat = `lat`, lon = `lon` |
| `seoul_od` | origin = `o_admdong_cd`, dest = `d_admdong_cd`, count = `cnt`, time = `ST_TIME` |

![flows](image/flows.png) ![locations](image/locations.png)

## 이동 패턴 분석 (`od_analysis.ipynb`)

정제한 데이터 중 **서울 → 서울 통행(약 371만 행)**만 골라 여섯 가지 질문에 답했습니다.

| 질문 | 결과 |
|---|---|
| 1. 평균 이동거리가 가장 긴 OD 쌍 | 강서구 공항동 → 강동구 상일제2동, 평균 **33,226m** |
| 2. 오후 6~7시 도착 통행이 가장 많은 동 | 강남구 역삼1동, **27,934건** (출발 시각 기준 26,089건) |
| 3. 2024년 대비 통행량이 가장 많이 늘어난 OD 쌍 | 영등포구 여의동 내부 통행, 72,965 → 109,834건 (**+36,868건, 약 51%↑**) / 서울 내부 통행 총량 **+10.3%** |
| 4. 하루 도착 통행량이 가장 많은 동 | 영등포구 여의동(약 35.3만 건) ≈ 강남구 역삼1동(약 35.2만 건) |
| 5. 자치구별 시간대 통행 발생 패턴 | 출퇴근 피크가 뚜렷하고, 강남구는 오후 6시에 약 21만 건으로 최대 |
| 6. 5km 미만 단거리 통행 비중 | 서울 내부 통행의 **약 70%** |

### 오후 6~7시 도착 통행 상위 행정동
![evening](image/evening_arrival_top10.png)

### 2024년 대비 2025년 OD 통행량 변화
증가 상위권은 여의동·신촌동·역삼1동 같은 업무지구·대학가의 동 내부 통행입니다. 강동구 둔촌1동 내부 통행은 대규모 재건축 단지 입주 영향으로 보이며, 약 850건에서 약 9,000건으로 10배 넘게 늘었습니다.

![change](image/od_change_2024_2025.png)

### 행정동별 도착 통행량
업무지구(여의도·역삼·서초)와 도심(종로), 대학가(신촌)에 도착 통행이 집중됩니다.

![arrival](image/arrival_by_dong.png)

### 자치구별 시간대 통행 발생량
중구·종로구는 아침보다 **저녁 발생량이 훨씬 큰 업무 중심지형**, 노원·은평·관악 등은 **아침 발생량이 상대적으로 큰 주거지형** 패턴을 보입니다.
지도 위 시간대별 애니메이션은 `result/hourly_trips_animation.html`을 내려받아 브라우저로 열면 볼 수 있습니다.

![hourly](image/hourly_trips_by_gu.png)

### 5km 미만 단거리 통행 흐름
역삼1동↔역삼2동, 신촌·연희·서강↔서교동, 명동↔종로·소공동처럼 붙어 있는 업무·상업 중심지 사이의 흐름이 가장 많습니다.

🔗 **단거리 통행 Flowmap:** https://app.flowmap.city/public/7d9cc050-605e-4d98-9247-06faf8033c4b

## 사용 기술

Python · pandas · GeoPandas · Matplotlib · Plotly · Parquet · Flowmap.city

## 폴더 구조

```
main.ipynb                       데이터 정제 및 Flowmap용 파일 생성
od_analysis.ipynb                이동 패턴 분석
prepare_data.py                  원본에서 data/ 폴더 파일을 다시 만드는 스크립트
data/
├── seoul_od_2025.parquet        2025-03-20 서울→서울 통행 (약 371만 행)
├── seoul_od_2024.parquet        2024-03-20 서울→서울 통행 (약 325만 행)
└── seoul_dong.geojson           서울 행정동 경계 (426개 동)
image/                           Flowmap 컬럼 매핑 화면, 분석 그래프
result/
├── seoul_location.parquet       서울 행정동 이름·중심점 좌표
├── hourly_trips_animation.html  자치구별 시간대 통행 발생량 애니메이션
├── short_trip_flows.csv         5km 미만 OD 통행량 (Flowmap용)
└── short_trip_locations.csv     행정동 중심점 좌표 (Flowmap용)
```

## 데이터

`data/` 폴더에는 원본에서 **서울 → 서울 통행**과 분석에 쓰는 컬럼(출발·도착 행정동, 출발·도착 시간 코드, 이동거리, 이동시간, 이동 인구수)만 남긴 파일이 들어 있어, 저장소만 받아도 `od_analysis.ipynb`를 바로 실행할 수 있습니다.

원본 데이터는 용량이 커서 저장소에 포함하지 않았습니다. 원본은 아래에서 받을 수 있고, `raw/` 폴더에 넣은 뒤 `python prepare_data.py`를 실행하면 `data/` 폴더 파일을 다시 만들 수 있습니다.

| 원본 | 크기 | 출처 |
|---|---|---|
| `seoul_purpose_admdong3_final_20250320.csv` | 약 1,165만 행 | [서울 열린데이터광장 수도권 생활이동 (출발-도착지 기준)](https://data.seoul.go.kr/dataList/OA-22300/F/1/datasetView.do), `seoul_purpose_admdong3_20250320.zip` |
| `seoul_purpose_admdong3_final_20240320.csv` | 약 386MB | 같은 데이터셋, `seoul_purpose_admdong3_20240320.zip` |
| `HangJeongDong_ver20230101.geojson` | 약 34MB | [vuski/admdongkor](https://github.com/vuski/admdongkor) |

> 출처: 서울특별시·KT, 서울시 통신데이터

## 실행 방법

```bash
pip install pandas geopandas pyarrow matplotlib plotly
jupyter notebook od_analysis.ipynb   # data/ 폴더 데이터로 바로 실행
```

`main.ipynb`는 원본 CSV(2025-03-20)가 `data/data/` 폴더에 있어야 실행됩니다.
