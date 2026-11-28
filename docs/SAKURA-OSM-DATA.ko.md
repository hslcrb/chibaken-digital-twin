# 사쿠라시 전역 · OSM 건물 데이터

이 파일은 **© OpenStreetMap contributors**, [ODbL 1.0](https://www.openstreetmap.org/copyright) 데이터입니다. [압축 GeoJSON](../public/data/osm/sakura-city.geojson.gz)을 받아 풀면 전체 객체의 유형과 안정 ID, 외곽 좌표, 내부 링, 높이 추정에 사용하는 원본 태그를 읽을 수 있습니다. ODbL 대상을 코드·다른 데이터 라이선스와 섞지 않습니다.

[Geofabrik 간토 자료](https://download.geofabrik.de/asia/japan/kanto.html)의 PBF 헤더 표준시 2026-11-27 21:21:21을 기준으로 했습니다. Geofabrik 전체 파일(525,776,779 B)의 SHA-256, 로컬 추출 조각의 SHA-256 및 날짜가 데이터에 포함됩니다. [국토수치정보 N03](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html)에서 기존 아틀라스가 사용하는 사쿠라시 코드 12212 경계를 소유 판정에만 사용했습니다. 하나의 대표점이 경계에 포함되는지 판정하며, 건물이 경계를 넘더라도 지붕 면을 강제로 자르지 않습니다. 지도 좌표를 N03로 바꿔 쓰지 않았습니다.

| 행정경계 선별 | 실제 출력 |
| --- | ---: |
| 고유 OSM 건물 ID | 7,004 |
| 단일 way | 6,989 |
| multipolygon relation | 15 |
| 사각 추출 여유 안에 있으나 시 경계 밖 | 34,868 |
| 사각 소유권 경계 밖 | 84 |

지도에 등록되어 있으나 면으로 조립할 수 없는 개방 선, 독립 `building:part`만 존재하는 부분, 이 스냅샷 이후의 수정, 미등록 현실 건물은 포함한 것으로 주장하지 않습니다. 시 경계가 바뀌면 동일 추출을 비교해야 합니다. 부지나 층고 등 건축 허가 목적 측량 자료가 아닙니다.

추출 예:

```sh
osmium extract --bbox 140.123,35.621,140.305,35.770 --strategy smart \
  --output /tmp/sakura-region.osm.pbf kanto.osm.pbf
python tooling/extract_osm_buildings.py /tmp/sakura-region.osm.pbf /tmp/sakura-city.geojson \
  --bbox 140.123 35.621 140.305 35.770 --municipality 12212 \
  --source-url https://download.geofabrik.de/asia/japan/kanto-latest.osm.pbf \
  --upstream-timestamp 2026-11-27T21:21:21Z \
  --upstream-sha256 7a098b5bab90b48552bd768b125971298eced83b9047bba6cdc6a0000d3b9542
gzip -n -9 -c /tmp/sakura-city.geojson > public/data/osm/sakura-city.geojson.gz
```

검증은 원본 건물 ID 유일성, 관계 수, 모든 대표점의 시 경계 포함 여부, 합성 multipolygon 중정과 중복 way의 처리를 확인합니다. 소수 좌표와 누락을 바르게 비교할 수 있도록 원본 참조 해시가 다른 추출은 같은 데이터로 표시하지 않습니다.
