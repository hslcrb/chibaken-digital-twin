# chibaken-digital-twin
치바현 디지털 트윈 千葉県デジタルツイン
국외 타겟팅은 처음이군

**비공식 3D 지형 지도.** 보소반도와 도쿄만 연안 전체를 Blender 모델로 담고, 54개 시정촌의 행정경계를 둘러볼 수 있습니다. [공개 사이트](https://twin.chibaken.rhee.life/)

![Blender의 보소반도 조감 렌더](docs/renders/boso-oblique.jpg)

| 결과물 | 위치 |
| --- | --- |
| 편집 가능한 Blender 원본 | [blender/chiba-prefecture.blend](blender/chiba-prefecture.blend) |
| 정적 웹에서 쓰는 GLB | [public/assets/chiba-prefecture.glb](public/assets/chiba-prefecture.glb) |
| 선택형 여객철도 GLB | [public/assets/chiba-rail.glb](public/assets/chiba-rail.glb) · [철도 개발기](docs/RAIL.ko.md) |
| 자료·재현·한계 | [개발기](docs/DEVLOG.ko.md) · [자료 원본 SHA-256](docs/data-provenance.json) |
| 마일스톤 | [구현 계획](docs/ROADMAP.ko.md) |

```sh
npm ci
npm run dev
npm run build  # 정적 디렉터리: dist/
npm run verify
python -m unittest discover -s test
```

현재 범위는 **현 전역 지형·행정구역과 여객철도 표시**입니다. 건물·역사(驛舍)·실시간 교통은 첫 릴리스에서 구현하지 않았습니다. 입체감을 위해 높이를 9배로 과장했으므로 측량이나 안전 판단에 사용하지 마세요.

**해양 2차 확장:** 도쿄만·태평양의 NOAA ETOPO 2022 수심, 반대편 연안, 해수면/해저 전환 및 다섯 연안 시점. [해양 개발기와 Blender 렌더](docs/MARINE.ko.md)

지표의 숲·농경지·시가지는 [ESA WorldCover 분류와 재현 노트](docs/LANDCOVER.ko.md)를 참고하세요.

**연안 확대:** [이누보사키 등대](https://twin.chibaken.rhee.life/coast.html?site=inubosaki) · [스노사키 등대](https://twin.chibaken.rhee.life/coast.html?site=sunosaki). 두 장면의 실제 스케일, 자료, 원본 Blender와 4컷 렌더는 [연안 상세 개발기](docs/COAST-DETAIL.ko.md)에 정리했습니다.

[후쓰곶 전망탑 3D](https://twin.chibaken.rhee.life/coast.html?site=futtsu)도 추가했습니다. 공식 7×7m 층판 36매와 최상층 21.8m 기준, 실제 북단 기둥 좌표, [개발기와 렌더](docs/FUTTSU.ko.md).

[치바 포트타워 3D](https://twin.chibaken.rhee.life/coast.html?site=porttower): 125.15m 마름모 유리탑과 안테나, 도쿄만 쪽 치바항 공원. [개발기와 렌더](docs/PORT-TOWER.ko.md).

[가타카이 중앙해안 3D](https://twin.chibaken.rhee.life/coast.html?site=katakai): 구주쿠리 해안의 모래밭과 태평양 파랑대를 GSI 표고·지도 및 정사사진을 바탕으로 살펴봅니다. [개발기와 Blender 스틸](docs/KATAKAI.ko.md).

[뵤부가우라 해식 절벽 3D](https://twin.chibaken.rhee.life/coast.html?site=byobugaura): 조시 마리나 서쪽 절벽의 실제 표고와 지층 외관을 살펴볼 수 있습니다. [개발기와 Blender 스틸](docs/BYOBUGAURA.ko.md).

[니에몬지마·후토미 3D](https://twin.chibaken.rhee.life/coast.html?site=niemonjima): 보소반도 남쪽의 암반 섬, 후토미와 이어지는 바닷길을 실제 표고 위에 모델링했습니다. [출처·개발기와 Blender 스틸 2장](docs/NIEMONJIMA.ko.md).

[다테야마만·유히 잔교 3D](https://twin.chibaken.rhee.life/coast.html?site=tateyama): 도쿄만 입구 쪽 잔교의 T자 평면과 방파제, 보소반도 남서안의 해변을 8m 표본 표고에서 봅니다. [개발기·자료·Blender 렌더](docs/TATEYAMA.ko.md).
