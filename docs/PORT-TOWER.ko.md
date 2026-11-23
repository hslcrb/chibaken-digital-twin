# 도쿄만 치바항 공원 · 치바 포트타워

[웹에서 둘러보기](https://twin.chibaken.rhee.life/coast.html?site=porttower) · [Blender 원본](../blender/coast/porttower.blend) · [배포 GLB](../public/assets/coast/porttower.glb)

![치바 포트타워의 안테나 끝부터 저층 파빌리온까지 담은 Blender 렌더](renders/porttower-tower.jpg)

![도쿄만 물과 인공 해안에 접한 치바항 공원 조감 Blender 렌더](renders/porttower-headland.jpg)

## 왜 치바 포트타워인가

앞선 후쓰곶 연구가 만 입구의 낮은 콘크리트 전망대를 다뤘다면, 이곳은 만 안쪽의 도시형 유리 전망탑이다. 현 전체 지형·해양·철도와 치바 도심 PLATEAU 건물 표본은 교체하지 않고, 도시 페이지와 전역 지도에 별도 항만 확대 링크를 연결했다. 이용자는 한 자리에서 타워 중심 화면과 항만 조감 화면을 오갈 수 있다. 이 장면은 시설 이용이나 항해 안내가 아니다.

## 기록을 그대로 적용한 것과 추정한 것

| 항목 | 구현 및 해석 |
| --- | --- |
| 탑 본체 · 안테나 | 운영사 제원인 125.15m와 137.25m를 같은 모델 지표면 기준으로 적용. 전망층 고도(운영사 113m)는 참고만 했으며 실제 내부는 만들지 않았다. |
| 몸체 평면 | 동서 15.12m·남북 26.18m 마름모 평면. 사각 상자로 대체하지 않고 네 면을 별도로 나누어 햇빛을 받는 각도를 구별했다. |
| 유리 · 광장 | 운영사가 설명한 반사유리의 푸른 색과 가는 격자 인상을 재현. 5,588장의 절차적 외관 패널은 원본 창호 조사 수치가 아니며, 포장 광장·저층 출입부의 외곽은 공개 사진을 바탕으로 근사했다. |
| 기준 위치 | 모델의 위치는 35.600434°N, 140.097852°E의 공개 참조점을 사용했다. 운영사 페이지의 각도 표기와 동일한 측지 기준임을 확인하지 못했기에 출처를 분리했다. |
| 지형 · 바다 | GSI DEM5A/DEM10B를 12m 간격으로 표본화한 1.44km 창(9,373개 유효 표본). 해면이 없는 표본은 지형을 만들지 않아 수면이 드러난다. 치바항 조감에서 보이는 물은 시각적 바다 표면이지 수심·파도·조석 모형이 아니다. |
| 해발 기준 | 이번 DEM 격자의 기준점 2.73m 위에 모델을 놓았다. 운영사 자료의 건물 부지 기준고와 DEM을 동치로 취급하지 않는다. 이 차이는 안테나와 지면의 상대 치수에 영향을 주지 않는다. |

## 제작 및 검증 과정

1. 운영사 안내와 브로슈어의 입면에서 탑 본체와 안테나의 기준을 나누고, 현대 좌표를 독립적인 위치 출처로 따로 적었다.
2. DEM 준비·피복 결합 도구에 선택 사이트 옵션을 추가했다. 포트타워만 다시 표본화할 때 이미 공급된 등대와 후쓰곶 데이터를 덮어쓰지 않는다.
3. 지형, 수면, 랜드마크를 동일 Blender 장면에 두되 별도 컬렉션에 정리했다. 유리 패널을 각각 독립 오브젝트로 만들지 않고 하나의 메쉬와 정점 색으로 묶었다. 저장된 카메라는 배포 메쉬에 포함되지 않는다.
4. 첫 렌더에서 본체를 크게 잡는 바람에 안테나와 기단이 잘렸다. 최종 카메라 폭을 174m에서 231m로 넓혀 한 화면에 모두 담고, 조감 렌더는 공원과 해안의 관계를 읽도록 따로 잡았다. 페이지에서 WebGL 초기화가 실패하면 이 최종 근접 렌더를 정지 대체 이미지로 표시한다.
5. GLB를 Three.js에서 읽어 본체 상단/안테나 상단의 높이와 본체 상단 마름모 메쉬의 동서/남북 폭을 다시 비교했다. 장식 유리 패널에는 모서리 줄눈이 있어 그 묶음의 전체 폭과는 구분했다. 두 렌더 중 근접 이미지와 실제 fallback이 바이트 단위로 같고, 전역·도심·해안 HTML의 동선 링크가 남는지도 확인한다.

## 출처

- [치바 포트타워 운영사 안내](https://www.chiba-porttower.com/guide.php) · [운영사 브로슈어](https://chiba-porttower.com/document/guidetour2017abr.pdf): 제원, 층별 용도, 반사유리 설명 및 공식 외관 참고. 사진을 메시/텍스처로 복제하지 않았다.
- [LinkData: Tower Japan](https://linkdata.org/work/rdf1s9873i/Tower_japan.html): 현재 배치 좌표 참고.
- [GSI 지리원 표고 타일](https://maps.gsi.go.jp/development/demtile.html) · [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access): 지표 높이 및 피복 분류(후자 CC BY 4.0). 타일과 체크섬은 `blender/coast/porttower-terrain.json`의 provenance에 있다.
- [현장 광장 사진](https://triple.guide/attractions/bf0a0d92-8256-4676-aa43-6bbb4fb5eccf) · [공원 전경 참고](https://ameblo.jp/kazutonotabi/entry-12624639494.html) · [외관 비교](https://travel.navitime.com/ja/area/jp/spot/02301-3000439): 현지 시점별 형태 확인용. 외부 사진은 저장소에 복제하지 않았다.

## 다시 만들기

커밋된 `porttower-terrain.json`으로 3–5번만 실행해도 된다. 1–2번은 원자료에서 다시 취득하는 경우다. Blender 4.3 계열과 Python GDAL로 검증했다.

```sh
# 1. GSI DEM fetch + ESA source tile
python tooling/prepare_coast.py --site porttower --cache .source-cache/coast
curl -fL 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N33E138_Map.tif' -o /tmp/chiba-worldcover.tif
# 2. WorldCover graft
/usr/bin/python3 tooling/prepare_coast_cover.py /tmp/chiba-worldcover.tif --site porttower
# 3. Blender model, render and GLB
blender -b --factory-startup -t 4 --python tooling/build_coast.py -- --site porttower
# 4. Reuse reviewed render in the WebGL fallback
cp docs/renders/porttower-tower.jpg public/assets/coast/porttower.jpg
# 5. App build and test
npm ci
npm run build && npm run verify
```

이 장면에는 실측 저층 평면, 출입 구역, 다른 공원 시설의 정확한 구조, 주변 항만 전체 건물, 실제 반사 환경과 계절 조경이 아직 없다. 도심 PLATEAU 연구의 기존 3타일 범위에도 변동이 없다.
