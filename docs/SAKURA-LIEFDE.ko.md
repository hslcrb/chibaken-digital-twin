# 사쿠라 후루사토 광장: 리프데 외관 연구

광장·사란카·수변을 함께 보려면 [후루사토 광장 외관](SAKURA-FURUSATO-SQUARE.ko.md)을 참고하십시오. 이 문서는 풍차 단독 모델의 제작 기록입니다.

[아틀라스 경로](https://twin.chibaken.rhee.life/?view=sakura-liefde) (이 변경이 웹에 배포된 뒤 사용 가능) · [Blender 원본](../blender/sakura/liefde.blend) · [GLB](../public/assets/sakura/liefde.glb)

![사쿠라 리프데 Blender 외관 렌더. 주변 평원은 설명용입니다.](renders/sakura-liefde.jpg)

## 실제 시설과 모델의 경계

- [사쿠라시 공식 풍차 페이지](https://www.city.sakura.lg.jp/soshiki/koenryokuchika/3/5/6008.html)에서 명칭, 본체 높이 15.6m, 날개 4개와 지름 27.5m, 지상형 배수풍차 및 외벽 벽돌을 확인했습니다. 시의 사진은 비교 자료로만 보고 저장소에는 내려받은 사진을 넣지 않았습니다.
- [사쿠라 후루사토 광장](https://www.city.sakura.lg.jp/tourism/2/15396.html)은 공원 위치와 사란카 관리동을 확인하는 출처입니다. 광장 웹지도 중심점을 풍차의 위치로 쓰지 않았습니다. 리프데의 개별 좌표는 [공개 참조점 Q1968648](https://www.wikidata.org/wiki/Q1968648)에서 35.741339°N, 140.201669°E를 사용했습니다. 측량 기준점은 아닙니다.
- 콘크리트 내부는 만들지 않았습니다. 렌더의 들판은 설명용이며 GLB에는 포함하지 않았습니다. 몸체 기울기, 창호·문, 벽돌 배치, 지붕 형상, 날개가 향한 방위와 가새 치수는 사진을 보고 해석한 것이므로 실측값으로 쓰지 마십시오.

## 다시 만들기

```sh
blender -b -t 6 -P tooling/build_sakura_liefde.py
npm ci
npm run build
npm run verify
```

Blender 4.3.2에서 원본을 열면 모델과 렌더 카메라·조명이 함께 들어 있습니다. 아틀라스에 전달되는 모델은 재질당 한 메시인 GLB입니다. 브라우저에서 사쿠라 링크를 누르면 해당 위치 주변의 기존 지면을 그대로 둔 채 풍차만 추가됩니다. 정밀 공원 지형·관리동·호숫가는 이 버전에 들어 있지 않습니다.
