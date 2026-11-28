# 사쿠라 무가 저택 거리 · 2026-11-28 개발기

사쿠라성터 남동쪽의 **옛 다케이·다지마·가와라 저택**을 하나의 확대 장면에 넣었다. 세 저택은 서쪽에서 동쪽 순서 그대로이며, 공개 거리와 지붕, 회벽, 목조 외벽, 정면의 문, 도로변 흙담과 생울타리를 Blender 메시로 제작했다. 주변 현대 주택이나 저택 내부는 모델링하지 않았다.

![서쪽 다케이부터 다지마와 가와라까지, 무가 저택 거리 Blender 조감](renders/sakura-samurai-street.jpg)
![길가에서 본 다지마 저택의 목조 입면과 문, Blender 렌더](renders/sakura-samurai-gate.jpg)

## 어떤 자료를 어떻게 썼는가

| 대상 | 확인된 자료 | 장면에 남긴 근사 |
| --- | --- | --- |
| 옛 다케이 저택 (旧武居家住宅) | [치바현 문화재 기록](https://www.pref.chiba.lg.jp/kyouiku/bunkazai/bunkazai/q111-086.html), [사쿠라시 답사지 3쪽](https://www.city.sakura.lg.jp/material/files/group/1/bukeyashiki_worksheet.pdf#page=3) | 어두운 지붕과 서로 물러난 두 출입면. 금속의 정확한 조성과 문짝 치수는 단정하지 않았다. |
| 옛 다지마 저택 (旧但馬家住宅) | [사쿠라시 무가 저택 안내](https://www.city.sakura.lg.jp/tourism/2/13039.html), [같은 답사지](https://www.city.sakura.lg.jp/material/files/group/1/bukeyashiki_worksheet.pdf#page=3) | 넓은 초가지붕과 돌출 날개, 크림색 회벽, 짙은 하부 목재. 평면형은 지도 윤곽을 따르고 지붕의 높이와 경사는 추정했다. |
| 옛 가와라 저택 (旧河原家住宅) | [사쿠라시 지정 문화재 목록](https://www.city.sakura.lg.jp/soshiki/bunkaka/bunkazai/sakurabunkazai/genre/3413.html), [같은 답사지](https://www.city.sakura.lg.jp/material/files/group/1/bukeyashiki_worksheet.pdf#page=3) | 어두운 초가와 밝은 회벽, 꺾인 지붕 끝과 노출 목재. 외벽 창살은 공개 사진을 바탕으로 단순화했다. |
| 도로·지형 | [국토지리원 표고](https://maps.gsi.go.jp/development/demtile.html), [지도 벡터](https://maps.gsi.go.jp/development/vt.html), [항공사진 안내](https://maps.gsi.go.jp/development/ichiran.html#seamlessphoto) | 340×340m에 5m 간격 4,761점(9.10–29.87m), 공개 도로 선분 49개. 도로 높이는 DEM을 따르며 노폭은 도로 분류별 추정이다. |

[공식 보수 공고](https://www.city.sakura.lg.jp/soshiki/bunkaka/oshirase/23134.html)는 다지마 **한 채만** 2026년 12월 10일–2027년 3월 20일 지붕 이엉 보수를 예정한다고 안내한다. 이 장면은 11월 28일 보수 **전의 참고 모델**이다. 현재 관람 가능 여부나 작업 현장을 나타내지 않는다. GSI 지도 윤곽의 수평 투영 면적은 세 저택 순서대로 125.68 / 215.85 / 181.20㎡이며, 시의 기록 면적 76 / 169 / 144㎡와 같은 지표가 아니다.

출처 표기: **出典：国土地理院「地理院タイル（標高タイル・ベクトルタイル）」を加工して作成**. [GSI 이용 조건](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html)에 따라 파생임을 명시한다. 시의 사진과 항공사진은 참고로만 열었으며 저장소와 모델에 복제하지 않았다. 원본 타일 주소와 SHA-256은 [파생 입력](../blender/sakura/samurai-street.json)의 `source.tiles`에 있다.

## 모델링, 시행착오, 검증

- 문화재 안내 핀 하나를 세 건물의 위치로 쓰지 않았다. 지도 폴리곤을 중심점과 면적 범위로 각각 재선택하고, 지붕 저면은 경계 내에서 반 미터 격자 셀과 교차해 삼각분할했다. 분할 전후 수평 면적 오차가 0.013㎡를 넘으면 제작을 중단한다. 담과 정원 입구 위치, 발 디딤돌, 나무 배치는 사진을 참고해 근사한 것이며 개체별 측량 자료가 아니다.
- 초기에 안쪽으로 줄인 외벽 폴리곤의 방향이 반전돼 목재와 창살이 회벽 뒤에 그려졌다. 내측 링을 반시계 방향으로 고정해 바깥으로 밀어내는 방향을 수정했다. 첫 지상 카메라도 이곳의 28m 안팎 표고보다 낮았다. 실제 높이에서 다시 맞추고 길에서 보는 각도를 확인했다. 가와라 입구도 해당 대지 쪽으로 옮겼다.
- 경주에서 참고한 원칙대로 가까이 선택할 때만 GLB를 가져오며, 63개의 생울타리와 128그루의 주변 수목은 두 개의 공유 메시로 인스턴싱한다. 어떤 나무도 최적화를 위해 제거하거나 다른 곳으로 옮기지 않았다. 큰 목재나 지붕은 개체별 모양을 유지한다. 상세 DEM과 광역 지면의 경계는 같은 디더 전환을 사용한다. 충돌 대상으로 상세 지면·흙담·회벽과 기단을 포함하고, 도로 표면과 수관은 넣지 않았다.
- 1차 브라우저 검사는 상세 링크를 등록하지 않아 버튼을 찾지 못했다. 직접 URL과 별개로 HTML 메뉴에 링크를 추가한 뒤 선택·초기화·뒤로 가기를 다시 확인했다.

| 같은 카메라의 비교 | 일반 GLB | 인스턴싱 GLB |
| --- | ---: | ---: |
| 전송용 GLB 크기 | 866,344 B | 830,796 B |
| 인스턴스 개수대로 펼친 삼각형 | 138,948 | 138,948 |
| 로컬 Chromium WebGL 호출 / 1280px | 209회 | 30회 |
| 로컬 Chromium WebGL 호출 / 390px | 206회 | 30회 |

Chromium SwiftShader로 같은 장면의 캔버스를 비교했다. 채널 차이가 3/255를 넘은 픽셀은 넓은 화면 11px(0.00097%), 좁은 화면 3px(0.00150%)였다. 첫 페이지는 이 GLB를 받지 않으며 첫 선택 시 한 번 요청했다. 같은 페이지에서 초기화 후 뒤로 돌아오면 재요청하지 않았다. **이 수치는 실기기 FPS나 메모리 측정이 아니다.** Node 33개 및 Python 16개, TypeScript/Vite 빌드를 통과했다. Cycles 렌더 2장은 1,440×900, 36 샘플이다. 초가와 목재 미세 요철은 Blender 렌더에만 반영되고 웹에서는 동일한 메시의 버텍스 색과 간소화된 표면을 사용한다. 실측 도면이나 사진 측량 없이 만든 외관 모델이며, 내부와 실제 지붕 세부 치수를 복원한 것은 아니다.

## 다시 만들기

[Blender 원본](../blender/sakura/samurai-street.blend) · [GLB](../public/assets/sakura/samurai-street.glb) · [사쿠라성터 개발기](SAKURA-CASTLE-PARK.ko.md)

```sh
# 공개 지형·지도 원본에서 다시 가공할 때만 네트워크가 필요하다.
python -m pip install mapbox-vector-tile shapely
python tooling/prepare_sakura_samurai.py

# 저장소의 파생 입력에서 모델을 다시 생성할 때는 네트워크가 필요 없다.
blender -b --python-exit-code 1 --python tooling/build_sakura_samurai.py
CHIBA_SAMURAI_INSTANCING=0 CHIBA_SAMURAI_EXPORT_ONLY=1 \
  CHIBA_SAMURAI_OUTPUT=/tmp/samurai-plain \
  blender -b --python-exit-code 1 --python tooling/build_sakura_samurai.py
npm ci
npm run verify
npm run build
```
