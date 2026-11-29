# November 29 · public viewer deployment and rollback

[한국어](2026-11-29-public-viewer.ko.md) · [English](2026-11-29-public-viewer.en.md) · [日本語](2026-11-29-public-viewer.ja.md) · [Index](../README.md)

On November 24 the production, default Pages and deployment-hash hostnames had separate Access rules. On November 29 **only the custom production hostname was opened without login**. The Pages rules, DNS, GitHub visibility and policies on other properties were not modified.

One public-viewer rule was added solely to the application with the custom hostname as its only destination. The existing Google and email PIN rules were retained. That change followed confirmation that Pages had successfully deployed the selected commit to the custom alias. Roll back by removing only the new public rule in that app, then verify that unauthenticated root, detail and GLB requests again require login. No shared policy or alias needs editing.

| Anonymous request | Before | After |
| --- | --- | --- |
| Custom root | Access 302 | 200, with the repository link in the header |
| Custom Yatomi detail URL | Individual baseline not recorded | 200 |
| Custom Yatomi GLB | Individual baseline not recorded | 200 and `glTF` header verified |
| Default Pages and pinned deployment hosts | Protection intentionally retained | 302 to Access on both |
| Custom Shinkawa detail URL | Not recorded | 200 in the follow-up check after 18:00 KST |

HTTP validation proves the HTML and asset delivery, not rendering on a particular device. Deployment and access were verified separately.

[Public viewer](https://twin.chibaken.rhee.life/) · [Yatomi](https://twin.chibaken.rhee.life/?view=sakura-yatomi) · [Shinkawa](https://twin.chibaken.rhee.life/?view=yachiyo-shinkawa) · [`42ad280f`](https://github.com/hslcrb/chibaken-digital-twin/commit/42ad280fec37a52d55f59296a86043e94f8d529c) · [2026-11-24 historical rollout](../../2026-11-24-access-rollout.ko.md)
