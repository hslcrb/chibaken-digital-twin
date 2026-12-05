# Chiba digital twin — integrated development history

## E01
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/data-provenance.json
### ko
전역 지도는 N03 행정경계와 GSI DEM 자료를 기반으로 한다. 출처 장부는 54개 시정촌, 20620개 육지 표본 중 20619개 실측 표본과 1개 보간 표본, 전역 표고 과장 9배를 기록한다. 해시는 원본 추적 근거이며 이번 작업에서 원격 데이터 자체를 다시 내려받아 검증하지는 못했다.
### en
The regional map uses N03 administrative boundaries and GSI DEM data. Its provenance ledger records 54 municipalities, 20619 measured and 1 filled sample out of 20620 land samples, and 9-fold vertical exaggeration. The hashes document provenance; this work did not download and revalidate the upstream data.
### ja
全域地図はN03の行政界とGSIのDEMデータを使用する。出典台帳には54市町村、陸地サンプル20620点のうち実測20619点と補間1点、標高の9倍強調が記録されている。ハッシュは原資料を追跡する根拠であり、今回は元データの再取得・検証を行えていない。

## E02
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/src/atlas.ts
### ko
Three.js의 정사영 카메라와 GLB 로더를 사용한다. 메타데이터와 모델에서 각각 54개 시정촌을 확인하고, 사용자 조작·리사이즈·자산 도착·레이어 변경 시에만 렌더를 요청한다. 기기 픽셀 비율 상한은 1.7이다. 이는 코드 관찰이며 실제 프레임 속도 측정은 아니다.
### en
The atlas uses a Three.js orthographic camera and GLB loader. It checks for 54 municipalities in both metadata and the model and requests rendering on interaction, resize, asset arrival or layer change. The device pixel ratio is capped at 1.7. This is a code observation, not a measured frame rate.
### ja
Three.jsの正射影カメラとGLBローダーを使う。メタデータとモデルの双方で54市町村を確認し、操作・サイズ変更・アセット到着・レイヤー変更時に描画を要求する。デバイスピクセル比の上限は1.7である。これはコードの観察であり、実測フレームレートではない。

## E03
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/src/orbit-depth.ts
### ko
PR #1의 조감 절단선 수정은 모델 경계의 깊이를 계산하고 렌더용 카메라를 시선 축에서 후퇴시키며 far 평면을 확장한다. 원래 OrbitControls의 자세와 구도를 유지하는 선택이다. 실제 수정 패치를 읽었으나 전후 이미지와 현재 브라우저 재현은 확인하지 못했다.
### en
The overview clipping fix in PR #1 calculates depth from the model bounds, retreats the render camera along the viewing axis and extends the far plane. This preserves the original OrbitControls pose and framing. The patch was inspected, but the before-and-after images and current browser reproduction were not verified.
### ja
PR #1の俯瞰クリッピング修正はモデル境界から深度を計算し、描画用カメラを視線軸に沿って後退させ、far平面を拡張する。元のOrbitControlsの姿勢と構図を保つ選択である。パッチは確認したが、前後画像と現時点のブラウザー再現は未確認である。

## E04
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/src/ground-transition.ts
### ko
전역 지형과 상세 지면의 접합은 동일한 월드 좌표에서 경계 거리를 계산하고 상세·전역 마스크에 적용한다. 코드에는 알파 페이드와 디더링 분기가 있으며 상세 투명 표면의 depthWrite를 끈다. 지도 전체의 접합 정확도나 실제 셰이더 화면 품질까지 보증하지 않는다.
### en
Regional and detail ground transitions compute distance to a boundary in the same world coordinates and apply it to the detail and regional masks. The code contains alpha-fade and dithering branches and disables depthWrite for the transparent detail surface. This does not establish seamless accuracy everywhere or actual shader image quality.
### ja
全域地形と詳細地表の接合は共通のワールド座標で境界距離を計算し、詳細・全域のマスクに適用する。コードにはアルファフェードとディザリングの分岐があり、透明な詳細面のdepthWriteを無効化する。地図全域の接合精度や実際のシェーダー画質までは保証しない。

## E05
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/devlog/README.md
### ko
기존 개발기 색인은 전역 지형, 철도·해양, 연안·도심, 상세 모델, 다섯 도시와 숲, 지형 접합, 운영 공개의 7개 주제를 한영일로 연결한다. 기존 문서는 보존하고 본 기록은 별도의 단일 원천으로 관리한다. 역사적 운영 공개는 현재 배포 확인과 다르다.
### en
The existing devlog index links 7 topics in Korean, English and Japanese: regional terrain, rail and sea, coast and city, detailed models, five cities and woodland, terrain seams, and public operation. Existing documents are preserved; this record is maintained as a separate single source. Historical public operation is not present-day deployment verification.
### ja
既存の開発記録索引は全域地形、鉄道・海洋、沿岸・市街、詳細モデル、5市と森林、地形接合、公開運用という7章を韓英日で結び付ける。既存資料を保存し、本記録は別の単一原典で管理する。過去の公開運用は現在の配備確認とは異なる。

## E06
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/README.md
### ko
기존 문서 색인은 자료와 모델, 검증, 배포를 분리하며 렌더를 현장 사진이나 측량으로 취급하지 않는다. 공개 데이터의 재사용 조건은 각각의 출처를 따라야 한다. 모든 라이선스 원문 및 모델 권리, 전체 커밋·부모별 변화, 실제 시각 자산 검토는 미완료이며 개인 위치 추적 자료는 수집하지 않는다.
### en
The existing documentation index distinguishes sources, models, verification and deployment; renders are not field photographs or surveys. Reuse conditions follow each data source. Full license-text and model-rights review, complete commit and parent-level changes, and visual-asset inspection remain incomplete; personal location tracking data is not collected.
### ja
既存の資料索引は出典・モデル・検証・配備を区別し、レンダーを現地写真や測量結果として扱わない。再利用条件は各データ出典に従う。全ライセンス原文とモデルの権利、全コミット・親ごとの差分、実際の視覚資料の確認は未完了であり、個人の位置追跡データは収集しない。

## E07
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/RAIL.ko.md
### ko
철도 레이어는 N02 2025년판을 N03 경계로 잘라 846개 구간 레코드와 386개 역 선형 레코드를 얻었다고 기존 문서에 기록되어 있다. 이는 고유 역사 수가 아니며, 철도의 높이와 폭은 읽기 위한 시각 표현이다. 문서에 따르면 CC BY 4.0 출처를 명시하고 선택할 때만 별도 GLB를 로드한다. 이번 작업에서 원본 데이터와 기존 시험을 재실행하지 못했다.
### en
The earlier rail log records clipping the 2025 N02 edition to the N03 boundary to obtain 846 segment records and 386 station-line records. These are not counts of unique stations, and rail heights and widths are visual representations. The log identifies CC BY 4.0 attribution and loading a separate GLB only on selection. Upstream data and the earlier tests were not rerun in this work.
### ja
既存の鉄道記録では2025年版N02をN03境界で切り出し、846区間レコードと386駅線形レコードを得たとされる。固有の駅数ではなく、鉄道の高さと幅は可読性のための視覚表現である。記録はCC BY 4.0の出典表示と選択時のみ別GLBを読み込む方式を示す。今回は元データと既存試験の再実行を行えていない。

## E08
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/UNIFIED.ko.md
### ko
기존 개발기는 별도 페이지와 카메라를 열던 흐름에서 하나의 WebGL 장면에서 상세를 확대하는 흐름으로 바뀌었다고 설명한다. 전역 9배 표고와 상세 1배 높이를 구분하고, 상세 지형과 기존 바다의 경계 및 연속 요청의 순서를 처리한다. 마을 건물의 높이와 지붕, 도로 폭 및 수면은 근사이며 실제 용도나 내부 공간을 뜻하지 않는다.
### en
The earlier log describes moving from separate pages and cameras to zooming into detail within one WebGL scene. It distinguishes 9-fold regional elevation from 1-fold detail height and addresses terrain-to-sea transitions and ordering of overlapping requests. Village building heights and roofs, road widths and water surfaces are approximations, not verified functions or interior spaces.
### ja
既存の記録では別ページとカメラを開く方式から、単一のWebGLシーンで詳細を拡大する方式への変更が説明される。全域の9倍標高と詳細の1倍高さを区別し、地形と海の境界や連続要求の順序を処理する。町の建物高さ・屋根・道路幅・水面は近似であり、用途や内部空間の実証ではない。

## E09
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/CHIBA-OSM-MUNICIPALITIES.ko.md
### ko
기존 문서는 OSM 건물 윤곽을 N03 행정경계로 분류해 야치요 15449개와 나리타 19148개를 생성했다고 기록한다. ODbL 1.0 출처, 원본 스냅샷, 높이 태그와 층수 환산 및 기본값을 구분한다. 140m 간격 지형은 광역 해석용이며 정밀 실측 입면은 아니다. 당시 Blender 재개방과 웹 시험은 기록된 결과이지 이번 재현 결과가 아니다.
### en
The existing log records classifying OSM building footprints by N03 administrative boundaries and creating 15449 for Yachiyo and 19148 for Narita. It distinguishes ODbL 1.0 provenance, the source snapshot, height tags, floor-derived estimates and defaults. Terrain sampled at 140m is for regional interpretation, not surveyed façades. Earlier Blender reopening and web tests are reported historical results, not current reproduction.
### ja
既存の記録ではOSM建物外形をN03行政界で分類し、八千代15449件と成田19148件を作成したとされる。ODbL 1.0の出典、元スナップショット、高さタグ、階数換算と既定値を区別する。140m間隔の地形は広域把握用で、実測立面ではない。当時のBlender再読込とウェブ試験は過去の記録であり、今回の再現結果ではない。

## E10
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/OSM-REGIONAL-TERRAIN-SEAMS.ko.md
### ko
다섯 도시의 지형 접합 감사 문서는 140m 상세 지형과 실제 전역 GLB의 삼각형을 같은 좌표와 1배 고도에서 비교했다고 기록한다. 전역 지면이 없는 위치는 0으로 채우지 않고 미표본으로 남겼다. 야토미 구역의 접합 수정과 다섯 도시 전체의 미수정 경계를 구분한 것은 수치의 한계를 드러내는 설계 판단이다. 현장 측량 오차로 해석해서는 안 된다.
### en
The five-city seam audit records comparing 140m detail terrain against triangles in the actual regional GLB at matching coordinates and 1-fold elevation. Locations without regional ground were recorded as unsampled rather than filled with 0. Distinguishing the corrected Yatomi patch from uncorrected five-city seams exposes the limits of the numerical findings. These are not field-survey errors.
### ja
5市の接合監査記録では140m詳細地形と全域GLBの実際の三角形を同一座標・1倍標高で比較したとされる。全域地面のない場所を0で埋めず未標本とした。弥富の修正領域と5市の未修正境界を区別することは数値の限界を示す設計判断である。現地測量誤差とは解釈できない。

## E11
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/YACHIYO-SHINKAWA-RELIEF.ko.md
### ko
신카와 상세 개발기는 10m 간격 161×161 격자와 25921개 표고 표본을 기록한다. 표시용 외곽 높이를 접합하되 원본 표고와 도로·수로·건물 지지 격자를 보존했다는 설명이다. 문서에서 제시한 140m 전역 모델과의 차이는 두 모델의 차이이지 현장 오차가 아니다. 실제 재현 및 동일 시점 이미지 비교는 이번 작업에서 수행하지 못했다.
### en
The Shinkawa detail log records a 161×161 grid at 10m spacing and 25921 elevation samples. It describes joining display-only outer elevations while retaining the original elevations and support grids for roads, waterways and buildings. Differences against the 140m regional model are inter-model differences, not field errors. Reproduction and same-view image comparison were not performed in this work.
### ja
新川の詳細記録には10m間隔の161×161格子と25921点の標高サンプルが記載される。表示用外縁標高を接合しつつ、元標高と道路・水路・建物の支持格子を保持したという説明である。140m広域モデルとの差はモデル間の差であって現地誤差ではない。今回は再現と同一視点画像の比較を実施できていない。
