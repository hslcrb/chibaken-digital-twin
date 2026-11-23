# 04 · 같은 바다를 바라보는 두 등대

큰 지형에서 먼저 동쪽 태평양 연안과 서쪽 도쿄만 입구를 확인했다. 등대 자체를 전역 지도에 떠 있는 높은 기호로 그리는 대신 두 곳을 **미터 단위로 열리는 별도 Blender 장면**으로 만들었다. 현 전역의 해수면·해저·경계·철도는 그대로 두고, 관심이 있는 방문객만 상세 GLB를 연다.

| 지역 | 공식 좌표와 높이 | 이 모델에서 확인할 부분 |
| --- | --- | --- |
| [이누보사키 · 犬吠埼灯台](https://twin.chibaken.rhee.life/coast.html?site=inubosaki) | 35°42′28″N, 140°52′07″E, 31m. [일본 해상보안청](https://www.kaiho.mlit.go.jp/03kanku/choshi/page_aton/aton_inubosaki.html) · [문화청](https://www.bunka.go.jp/kindai/todai/002/index.html). | 태평양을 향한 갑각, 위로 좁아지는 흰 벽돌 등탑과 등롱, 외부 난간. |
| [스노사키 · 洲埼灯台](https://twin.chibaken.rhee.life/coast.html?site=sunosaki) | 34°58′32.975″N, 139°45′30.674″E, 15m. [일본 문화청](https://www.bunka.go.jp/kindai/todai/027/index.html). | 도쿄만 입구 해안, 낮고 넓은 원통형 등탑, 상부 치형 장식과 부속사. |

등대 공식 좌표는 카메라만 놓는 점이 아니라 **타워의 중심 원점**이다. GSI DEM에서 중심 지표를 각각 24.13m, 16.95m로 읽어 그 위에 구조물을 놓았다. 높이는 각각 31m, 15m를 말하지만 창문·지붕 세부 폭, 난간 두께, 부속 건물의 치수 등은 측량값이 아니다. 공식 사진과 설명으로 식별 가능한 주 외관만 해석했다. 시설 내부, 실제 등화 주기, 등대 주변의 모든 건물·산책로·방파제는 모델링하지 않았다.

## 전경과 근접 렌더

| 카메라 | 이누보사키 | 스노사키 |
| --- | --- | --- |
| 구조물 근접 | ![이누보사키 등탑](renders/inubosaki-tower.jpg) | ![스노사키 등탑](renders/sunosaki-tower.jpg) |
| 해안 전경 | ![이누보사키 곶](renders/inubosaki-headland.jpg) | ![스노사키 곶](renders/sunosaki-headland.jpg) |

![이누보사키 등대 지형·모델·공개 웹의 제작 흐름](coast-flow.svg)

## 데이터와 검수

- 두 장면 모두 중심에서 동서·남북 각각 ±720m, 121×121점, 12m 격자다. [GSI 표고 타일 사양](https://maps.gsi.go.jp/development/demtile.html)에 따라 DEM5A PNG의 signed RGB를 읽고 결측치에서 DEM10B를 찾는다. 여전히 자료가 없는 곳을 0m 지형으로 만들지 않는다. 이누보사키에서 DEM5A 4,784점 + DEM10B 112점, 스노사키에서 각각 6,020점 + 519점을 사용했다. **출처: 国土地理院「地理院タイル（標高タイル）」を加工して作成.**
- 둘의 원색은 [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access) 10m 분류와 지형 경사에서 만든 장식이다. **Contains modified ESA WorldCover 2021 v200 data (CC BY 4.0).** 녹지·시가지 색이 실제 사진이나 건물 배치를 뜻하지 않는다.
- 가까이 볼 때 12m DEM 표본이 한계다. 작은 방파제와 암반 경계가 계단처럼 보여도 측량하지 않은 세부 형상을 덧그리지 않았다. 해수면은 정적인 색·미세 리플 장면으로 해저 모델과 별개다. 이 정적 외관 모형을 실제 연안 관측이나 항해에 쓰지 않는다.
- 3D 뷰어는 파일당 하나의 선택된 해안만 읽으며 대기 중 렌더를 반복하지 않는다. 필요한 경우 같은 URL에서 Blender 스틸을 표시한다. URL의 `site`는 두 프로젝트 값만 받으며 알 수 없는 값은 이누보사키로 돌아간다.
- GLB 로더 검증은 각 원본 높이를 실제 메쉬의 최하점·최상점 차와 비교하고, 중심 지표는 DEM 데이터와 비교한다. 이전 현 전역 레이어 검증과 구분했다.

## 다시 만들기

```sh
python tooling/prepare_coast.py --cache /path/to/gsi-cache
python tooling/prepare_coast_cover.py /path/to/ESA_WorldCover_10m_2021_v200_N33E138_Map.tif
blender -b --python-exit-code 1 -P tooling/build_coast.py -- --site inubosaki
blender -b --python-exit-code 1 -P tooling/build_coast.py -- --site sunosaki
npm run verify
```

두 시점을 유지되는 원본 Blender 파일에 각각 보존한다. 원본 다운로드는 생성할 때만 필요하고, Git에 포함한 조사 데이터만으로 모델을 다시 만들 수 있다. 지형 그리드의 출처 URL·SHA-256, GIS와 카메라 조건은 분리되어 있어 이후 자료로 갱신할 수 있다.

**추가 작업:** 등대 두 곳과 같은 정적 뷰어에서 [후쓰곶 관측탑](FUTTSU.ko.md)을 선택할 수 있다. 구조 형식과 공식 좌표의 기준점 의미가 달라 별도 개발기로 구분했다.
