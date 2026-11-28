# 치바 OSM 확장 · 야치요시와 나리타시

사쿠라시에 이어 **야치요 15,449개, 나리타 19,148개** OSM 건물 윤곽을 국토지리원 표고 위 Blender의 벽·지붕 메시로 만들었다. 서로 다른 N03 시 경계 기준 세 도시 41,601개다. 도심 130개 표본과 수작업 랜드마크는 별도 보기이므로 더하지 않는다. 지도에 없는 실물 건물과 정밀 입면 전수는 포함하지 않았다.

| 야치요 | 나리타 |
| --- | --- |
| ![야치요 건물 분포의 Blender 조감](renders/yachiyo-city.jpg) | ![나리타 건물 분포의 Blender 조감](renders/narita-city.jpg) |

[Geofabrik 간토 스냅샷](https://download.geofabrik.de/asia/japan/kanto.html), 2026-11-27 21:21:21 UTC를 재사용했다. Osmium smart extraction으로 행정경계에 여유를 둬 관계 구성원을 남기고, N03 대표점 기준으로 시를 분리했다. 경계에 걸친 지붕을 자르는 대신 건물을 하나의 도시에만 배정했다. GeoJSON에는 **© OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright)**가 적용된다. 출처와 해시는 [사쿠라에서 시작한 데이터 문서](SAKURA-OSM-DATA.ko.md)와 이어진다. 높이 태그는 사용할 수 있는 m 값만 적용했고, 해당 값 자체를 이 프로젝트에서 실측한 것은 아니다.

| 검사 | 야치요 12221 | 나리타 12211 |
| --- | ---: | ---: |
| 전체 고유 OSM ID / relation | 15,449 / 11 | 19,148 / 29 |
| m 높이 태그 / 층수 근사 / 기본값 | 737 / 44 / 14,668 | 13 / 708 / 18,427 |
| 지면 범위 / 표본 간격 | 10.92km / 140m | 20.72km / 140m |
| GSI DEM10B 점 / 원본 타일 | 6,241 / 49 | 22,201 / 132 |
| Blender 건물 배치 수 | 36 | 123 |
| GLB 원본 → Meshopt float | 15,043,116 → 5,203,512 B | 17,373,700 → 6,342,324 B |
| 접지 보정 후 삼각형 / 퇴화한 삼각형 | 253,721 / 0 | 315,851 / 0 |

접근할 때마다 새로 요청하지 않는 기존 선택식 뷰를 썼다. 사쿠라에서 작은 면이 무너졌던 위치 양자화는 적용하지 않았다. 지도에서 정확한 위치를 알 수 있지만, 140m 간격 표고는 광역을 읽는 용도다. 도로 노면·녹지 경계·건물 현관은 상세 실측으로 오인하지 않는다. 두 도시의 Blender 원본을 Blender 4.3.2에서 다시 열고 건물 ID 수를 대조했다.

## 재현

1. 아래 GeoJSON을 풀어 tooling/prepare_osm_scene.py에 입력한다. 야치요 중심 140.1074031 / 35.7382071125, half 5460; 나리타 중심 140.3608497925 / 35.8128186395, half 10360. 공통 옵션은 step 140, chunk 1400, regional-dem이다.
2. 원본 타일 없이 다시 만들려면 파생 JSON 압축을 해제한다. tooling/build_osm_scene.py를 Blender 백그라운드 모드로 실행하고 도시명-city.json을 이중 하이픈 뒤의 인자로 전달한다. 자세한 명령은 [사쿠라 전역 재현 단계](SAKURA-OSM-CITY.ko.md#다시-만들기)를 따른다.
3. Node GLTFLoader에서 위치·삼각형·퇴화 여부를 대조하고, 프로덕션 빌드의 로컬 Chromium에서 지도를 열어 각 상세를 선택한다.

- **야치요:** [ODbL 발자국](../public/data/osm/yachiyo-city.geojson.gz) · [입력](../blender/osm/yachiyo-city.json.gz) · [Blender](../blender/osm/yachiyo-city.blend) · [GLB](../public/assets/osm/yachiyo-city.glb)
- **나리타:** [ODbL 발자국](../public/data/osm/narita-city.geojson.gz) · [입력](../blender/osm/narita-city.json.gz) · [Blender](../blender/osm/narita-city.blend) · [GLB](../public/assets/osm/narita-city.glb)

390px·1280px Chromium에서 첫 화면은 OSM GLB 요청 0회였고, 야치요→나리타→사쿠라를 선택했을 때 각각 한 파일만 로드했다. 뒤로 나리타에 돌아와도 추가 요청은 0회였고 표시 수치와 뷰를 확인했다. 최종 Node, Python, TypeScript 및 프로덕션 빌드가 통과했다. 기기 성능을 재거나 51개 나머지 시정촌을 포함했다고 주장하지 않는다. 접지 보정 및 동일 장면은 [외벽 검증](OSM-TERRAIN-CONTACT.ko.md)을 참조한다.
