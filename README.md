# 서울 행정동 간 이동(OD) 흐름 시각화

서울시 행정동 단위 생활이동 데이터(2025년 3월 20일)를 가공해 **출발지(Origin) → 도착지(Destination) 이동량**을 집계하고, [Flowmap.city](https://www.flowmap.city/)로 서울 내부 이동 흐름을 시각화한 실습입니다.

2025년 1학기 **스마트시티의 이론과 실제** 수업 실습

🔗 **시각화 결과 보기:** https://app.flowmap.city/public/5e571c67-0909-4176-9076-eb156aece67b

## 실습 내용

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

## 사용 기술

Python · pandas · GeoPandas · Parquet · Flowmap.city

## 폴더 구조

```
main.ipynb                     실습 노트북
image/                         Flowmap 컬럼 매핑 화면
result/
├── seoul_location.parquet     서울 행정동 이름·중심점 좌표
└── seoul_od.parquet           서울 내부 OD 집계 결과 (용량 문제로 제외)
data/                          원본 데이터 (용량 문제로 제외)
```

## 데이터

용량이 큰 파일은 저장소에 포함하지 않았습니다.

| 파일 | 크기 | 설명 |
|---|---|---|
| `data/od_data_20250320.parquet` | 약 187MB | 2025-03-20 행정동 단위 목적별 이동 데이터 |
| `data/HangJeongDong_ver20230101.geojson` | 약 34MB | 행정동 경계 ([vuski/admdongkor](https://github.com/vuski/admdongkor)) |
| `result/seoul_od.parquet` | 약 25MB | 노트북 실행 결과 (서울 내부 OD 집계) |

## 실행 방법

```bash
pip install pandas geopandas pyarrow
jupyter notebook main.ipynb
```
