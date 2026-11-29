# 11.29 · 치바현 공개 뷰어 배포와 복구

[한국어](2026-11-29-public-viewer.ko.md) · [English](2026-11-29-public-viewer.en.md) · [日本語](2026-11-29-public-viewer.ja.md) · [Index](../README.md)

11월 24일에는 운영·Pages 기본·해시 배포 주소가 개별 Access 정책을 사용했다. 11월 29일에는 **운영 커스텀 도메인만 로그인 없이 열었다.** Pages 기본·하위 해시 주소의 계정 전용 규칙, DNS, GitHub 저장소 공개 설정, 다른 사이트 정책은 변경하지 않았다.

커스텀 호스트를 단독 대상으로 가진 앱에만 공개 뷰어 규칙을 1개 추가했다. 기존 Google·이메일 PIN 규칙은 보존했다. Cloudflare Pages의 운영 성공과 해당 커스텀 주소가 붙은 것을 확인한 뒤 적용했다. 되돌리려면 그 앱의 새 공개 규칙만 제거한 후, 인증 없는 루트·상세·GLB가 다시 로그인으로 응답하는지 확인한다. 공유 정책이나 Pages 별칭을 고칠 필요는 없다.

| 인증 없는 요청 | 공개 전 | 공개 후 |
| --- | --- | --- |
| 운영 루트 | Access 302 | 200; GitHub 버튼의 실제 링크 확인 |
| 운영 야토미 상세 주소 | 개별 사전 결과는 기록하지 않음 | 200 |
| 운영 야토미 GLB | 개별 사전 결과는 기록하지 않음 | 200, `glTF` 헤더 확인 |
| Pages 기본 및 해당 해시 배포 주소 | 접근 제한 유지가 목적 | 각각 302, Access 로그인 확인 |
| 운영 신카와 상세 주소 | 미기록 | 18시대 재검산 200 |

200은 HTML·정적 자산 확인으로 실기 렌더 그 자체가 아니다. 배포·접근 확인은 별개의 단계다.

[Public viewer](https://twin.chibaken.rhee.life/) · [Yatomi](https://twin.chibaken.rhee.life/?view=sakura-yatomi) · [Shinkawa](https://twin.chibaken.rhee.life/?view=yachiyo-shinkawa) · [`42ad280f`](https://github.com/hslcrb/chibaken-digital-twin/commit/42ad280fec37a52d55f59296a86043e94f8d529c) · [2026-11-24 historical rollout](../../2026-11-24-access-rollout.ko.md)
