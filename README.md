# chibaken-digital-twin
- [옛 호타 저택과 사쿠라 정원: 본채 다섯 동의 외관과 Blender 렌더](docs/SAKURA-HOTTA.ko.md)
- [사쿠라 무가 저택 거리: 다케이·다지마·가와라 외관과 Blender 렌더](docs/SAKURA-SAMURAI-STREET.ko.md)
- [사쿠라성터 공원과 국립역사민속박물관: 현존 해자·토루와 렌더 2컷](docs/SAKURA-CASTLE-PARK.ko.md)
- [사쿠라 후루사토 광장: 사란카·수변·풍차, Blender 스틸 2컷](docs/SAKURA-FURUSATO-SQUARE.ko.md)
- [사쿠라 첫 상세: 후루사토 광장 리프데 풍차](docs/SAKURA-LIEFDE.ko.md)
- [후나바시 학교 외관: 초등학교·중학교](docs/FUNABASHI-CAMPUS.ko.md)
치바현 디지털 트윈 千葉県デジタルツイン
국외 타겟팅은 처음이군

**비공식 3D 지형 지도.** 보소반도와 도쿄만 연안 전체를 Blender 모델로 담고, 54개 시정촌의 행정경계를 둘러볼 수 있습니다. [공개 사이트](https://twin.chibaken.rhee.life/)

![Blender의 보소반도 조감 렌더](docs/renders/boso-oblique.jpg)

| 결과물 | 위치 |
| --- | --- |
| 편집 가능한 Blender 원본 | [blender/chiba-prefecture.blend](blender/chiba-prefecture.blend) |
| 정적 웹에서 쓰는 GLB | [public/assets/chiba-prefecture.glb](public/assets/chiba-prefecture.glb) |
| 선택형 여객철도 GLB | [public/assets/chiba-rail.glb](public/assets/chiba-rail.glb) · [철도 개발기](docs/RAIL.ko.md) |
| 자료·재현·한계 | [한·영·일 개발기](docs/devlog/README.md) · [문서 색인](docs/README.md) · [자료 원본 SHA-256](docs/data-provenance.json) |
| 마일스톤 | [구현 계획](docs/ROADMAP.ko.md) |

```sh
npm ci
npm run dev
npm run build  # 정적 디렉터리: dist/
npm run verify
python -m unittest discover -s test
```

현재 범위는 **전역 지형·철도, 도심·마을·해안 상세**입니다. 별도 뷰어를 열지 않고 같은 지도의 실제 위치에서 [치바 도심·항만](https://twin.chibaken.rhee.life/?view=chiba-city), [다코마치](https://twin.chibaken.rhee.life/?view=tako-town), [오타키마치](https://twin.chibaken.rhee.life/?view=otaki-town)를 봅니다. 두 마을은 지도에 있는 건물 윤곽을 사용했고 높이는 근사입니다. 전역 표고 과장은 9배, 상세에선 1배입니다. [통합 지도 개발기·출처·렌더](docs/UNIFIED.ko.md)

**해양 2차 확장:** 도쿄만·태평양의 NOAA ETOPO 2022 수심, 반대편 연안, 해수면/해저 전환 및 다섯 연안 시점. [해양 개발기와 Blender 렌더](docs/MARINE.ko.md)

지표의 숲·농경지·시가지는 [ESA WorldCover 분류와 재현 노트](docs/LANDCOVER.ko.md)를 참고하세요.

**연안 확대:** [이누보사키 등대](https://twin.chibaken.rhee.life/?view=inubosaki) · [스노사키 등대](https://twin.chibaken.rhee.life/?view=sunosaki). 두 장면의 실제 스케일, 자료, 원본 Blender와 4컷 렌더는 [연안 상세 개발기](docs/COAST-DETAIL.ko.md)에 정리했습니다.

[후쓰곶 전망탑 3D](https://twin.chibaken.rhee.life/?view=futtsu)도 추가했습니다. 공식 7×7m 층판 36매와 최상층 21.8m 기준, 실제 북단 기둥 좌표, [개발기와 렌더](docs/FUTTSU.ko.md).

[치바 포트타워 3D](https://twin.chibaken.rhee.life/?view=porttower): 125.15m 마름모 유리탑과 안테나, 도쿄만 쪽 치바항 공원. [개발기와 렌더](docs/PORT-TOWER.ko.md).

[가타카이 중앙해안 3D](https://twin.chibaken.rhee.life/?view=katakai): 구주쿠리 해안의 모래밭과 태평양 파랑대를 GSI 표고·지도 및 정사사진을 바탕으로 살펴봅니다. [개발기와 Blender 스틸](docs/KATAKAI.ko.md).

[뵤부가우라 해식 절벽 3D](https://twin.chibaken.rhee.life/?view=byobugaura): 조시 마리나 서쪽 절벽의 실제 표고와 지층 외관을 살펴볼 수 있습니다. [개발기와 Blender 스틸](docs/BYOBUGAURA.ko.md).

[니에몬지마·후토미 3D](https://twin.chibaken.rhee.life/?view=niemonjima): 보소반도 남쪽의 암반 섬, 후토미와 이어지는 바닷길을 실제 표고 위에 모델링했습니다. [출처·개발기와 Blender 스틸 2장](docs/NIEMONJIMA.ko.md).

[다테야마만·유히 잔교 3D](https://twin.chibaken.rhee.life/?view=tateyama): 도쿄만 입구 쪽 잔교의 T자 평면과 방파제, 보소반도 남서안의 해변을 8m 표본 표고에서 봅니다. [개발기·자료·Blender 렌더](docs/TATEYAMA.ko.md).

[치바 시청 북동 고층부](https://twin.chibaken.rhee.life/?view=city-hall-northeast): PLATEAU 외피 위에 공개 기본설계의 띠창을 근사했습니다. [중간 개발기와 전후 렌더](docs/CHIBA-INTERIM-RESEARCH.ko.md).

[사쿠라시 전역 OSM 건물](https://twin.chibaken.rhee.life/?view=sakura-osm-city) · [건물 7,004개의 데이터·Blender·렌더 기록](docs/SAKURA-OSM-CITY.ko.md). 도심 130개 표본과 각 랜드마크는 별도의 상세 보기입니다.

[야치요시·나리타시 OSM 전역과 Blender 렌더](docs/CHIBA-OSM-MUNICIPALITIES.ko.md)도 선택해 볼 수 있습니다.

[사쿠라 숲](docs/OSM-SAKURA-FOREST.ko.md)과 [야치요·나리타 숲](docs/OSM-MUNICIPAL-FORESTS.ko.md)의 OSM 출처, Blender 원본과 렌더를 확인할 수 있습니다.

[인자이·요쓰카이도 전역 OSM 건물과 Blender](docs/OSM-ADJACENT-CITIES.ko.md)도 지도에서 볼 수 있습니다.

[인자이·요쓰카이도 숲과 Blender 렌더](docs/OSM-ADJACENT-FORESTS.ko.md)도 정리했습니다.

[사쿠라 야토미 골짜기](docs/SAKURA-YATOMI-RELIEF.ko.md)는 10m 표본으로 별도 열 수 있습니다.

[야치요 신카와 강변 단구](docs/YACHIYO-SHINKAWA-RELIEF.ko.md)의 10m 표고·도로·하천 상세 모델도 준비했습니다.
