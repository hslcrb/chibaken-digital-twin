# 후쓰곶의 메이지 백년 기념 전망탑

도쿄만을 내려다보는 후쓰곶 전역 카메라에 이어, 이번에는 곶 끝 전망탑과 가까운 지형을 **1:1 스케일의 독립 Blender 장면**으로 만들었다. [3D 뷰어](https://twin.chibaken.rhee.life/coast.html?site=futtsu)

![후쓰곶 전망탑 가까이](renders/futtsu-tower.jpg)
![후쓰곶의 날씬한 해안선](renders/futtsu-headland.jpg)

## 측정한 것·추정한 것

[치바현의 공원 시설 기록](https://www.pref.chiba.lg.jp/kouen/toshikouen/guidemap/documents/150th-futtu.pdf)은 전망탑의 7×7m 바닥 36매, 21.8m 최상층을 기록한다. [후쓰시 안내](https://www.city.futtsu.lg.jp/0000000524.html)의 사진·설명과 대조해 여러 갈래로 퍼지는 기둥, 계단, 층판, 금속 난간의 외관을 모델링했다. 바닥 36매 모두를 같은 크기로 만들고 최상층 **바닥 윗면**을 21.8m로 맞췄다. 난간은 그 위로 올라간다. 기둥 간격과 층별 평면 배치, 계단 개수나 연결 구조는 설계도 실측이 아니며, 관람 동선을 알려 주거나 구조적 검토를 할 수 있는 모델이 아니다.

일본 수산청의 [어업권 경계 공고 자료](https://www.jfa.maff.go.jp/j/enoki/attach/pdf/gyogyouken_jouhou3-286.pdf)는 전망탑의 북쪽 끝 기둥(東45号の4)을 35°18′46.9214″N, 139°47′07.7583″E로 명시한다. 이 좌표를 **중심점으로 오인하지 않고**, 북단 기둥을 원점에 놓고 본체는 곶의 안쪽으로 배치했다. 정확한 회전각과 나머지 모서리 점은 확인되지 않아 사진에 따른 근사다. 해당 원점의 지표 표본은 1.94m였다.

지형은 [국토지리원 표고 타일](https://maps.gsi.go.jp/development/demtile.html) DEM5A 1,164점과 DEM10B 188점을 읽은 121×121점·12m 간격 격자다. 해안 색상은 [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access) 10m 분류에서 가져왔으며, 수면은 정적인 장식이다. 곶의 낮은 수심, 조석·침수·수영 안전 자료는 이 상세 모델로 판단하지 않는다.

**출처 표기:** 国土地理院「地理院タイル（標高タイル）」を加工して作成. Contains modified ESA WorldCover 2021 v200 data (CC BY 4.0). 제원과 기둥 좌표는 위 기관 자료에서 각각 인용했으며, 사진 자체를 재배포하지 않는다.

## 재현과 검증

```sh
python tooling/prepare_coast.py --cache /path/to/gsi-cache
python tooling/prepare_coast_cover.py /path/to/ESA_WorldCover_10m_2021_v200_N33E138_Map.tif
blender -b --python-exit-code 1 -P tooling/build_coast.py -- --site futtsu
npm run verify
```

이 모델은 기존 전역 GLB나 두 등대의 GLB를 수정하지 않는다. 3D 페이지에서 후쓰를 선택할 때만 해당 메쉬를 읽는다. 자동 테스트는 Blender에서 나온 층판 메쉬의 실제 꼭짓점 범위와 메타데이터를 검사하고, 지형 중심값·격자 간격·자료 라이선스를 확인한다. 확대 전후는 실제 렌더에서 별도로 비교했다.
