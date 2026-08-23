# AOS-17 W6 — Remediation committed whitespace trước release

Ngày lập: 2026-08-23
Task lập kế hoạch: `aos17-w6-p3-t1a-release-remediation-plan`
Predecessor: `handoff-816c3ee8eabc05b37df77705`
Trạng thái: **T1a CURRENT; T1b và T1c BLOCKED**

## Vấn đề và quyết định

Fresh local release tuple tại `63c6c6b` đã pass `67/67 + 83/83`, nhưng canonical
committed-whitespace gate với range base là verified manifest AOS-16 `0637f53` đã
fail trên một surplus blank line tại EOF của
`docs/evolution/aos-16/handoff.md`. Dòng này được tạo bởi content commit
`56b5995`, sau verified manifest AOS-16, nên không được né bằng cách đổi range base.

Quyết định là giữ nguyên release policy và split tuần tự thành một remediation
one-line rồi một fresh release tuple. Original historical blob và receipt provenance
vẫn phải reachable qua Git; sửa current projection không rewrite commit hay receipt
lịch sử. Không dispatch hosted, build manifest hoặc claim release trong T1a/T1b.

## Dependency graph hữu hạn

`T1 failure handoff → T1a plan handoff → T1b whitespace handoff → T1c verified release handoff → W6-P3-T2 terminal`

### T1a — Lập replacement plan

Exact scope:

- `docs/evolution/aos-17/analysis/phase-decomposition-plan.md`
- `docs/evolution/aos-17/analysis/w6-release-whitespace-remediation.md`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Capacity envelope: tối đa `220` dòng documentation growth, `8192` byte machine-data
growth, zero source/test line, zero manifest mutation và zero hosted dispatch.

Acceptance: plan phải bind đủ exact scope, dependency, capacity, acceptance,
verification, Final Review và handoff riêng cho T1b/T1c; không đổi release policy,
product truth hoặc AOS-18 state.

### T1b — Remediate đúng một committed whitespace

Exact scope:

- `docs/evolution/aos-16/handoff.md`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Pin HEAD, origin/main, finding path/line và SHA-256 current/original blob.
2. Chứng minh commit `56b5995` cùng historical receipt evidence còn Git-reachable.
3. Xóa đúng surplus blank line cuối file; không đổi semantic text.
4. Parse JSON, chạy `git diff --check`, documentation governance và phase-review
   contract; commit/push đúng ba scoped path.
5. Trên committed HEAD mới, chạy committed-whitespace gate từ `0637f53`, Lifecycle,
   Genesis và Context Memory doctors; Final Review rồi durable handoff.

Capacity envelope: đúng `1` dòng semantic-neutral deletion trong historical doc;
tối đa `80` dòng evidence/status growth, zero source/test, zero manifest mutation,
zero hosted dispatch. Nếu gate còn finding khác, `STOP_AND_SPLIT`; không sửa nối tiếp
ngoài scope.

Acceptance: committed-whitespace pass; historical blob và receipt provenance vẫn
reachable; docs/phase contracts pass; Lifecycle `BOUND`, Genesis `confirmed`, không
claim release.

### T1c — Fresh verified release

Exact scope:

- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Pin fresh HEAD/origin, previous verified manifest commit `0637f53`, workflow,
   eval registry và working-manifest hashes.
2. Chạy một local tuple mới: bounded aggregate loại đúng portability case, rồi
   standalone portability đủ `11` shard; attempt một, zero automatic retry.
3. Chạy mọi release-policy gate, gồm whitespace, Core/vendor/skills/routing,
   package/provenance, cross-project, Context Memory, V8/V9 migration, update,
   portable path, client bridge và privacy/ownership checks.
4. Chỉ khi preflight pass, dispatch `Agent OS CI` đúng một lần trên pinned main với
   full range base `0637f53`; monitor compact, không rerun mù. Ubuntu/macOS/Windows
   đều phải pass; failure sẽ `STOP_AND_SPLIT`.
5. Ghi exact run/job/artifact evidence và claim limits, rồi tạo content commit chứa
   ba non-manifest path. Release-owned bytes tại content commit phải đúng bytes đã
   verify.
6. Dùng canonical builder tạo `aos17-v9.1.0-canonical` với `source_commit` đúng
   content commit và source locator canonical; commit riêng chỉ generated manifest.
7. Replay Core, manifest provenance, package, cross-project, doctors, Git diff và
   origin parity; Final Review rồi durable release handoff.

Capacity envelope: tối đa `220` dòng documentation growth, `16384` byte machine-data
growth, một generated manifest path, zero source/test growth, một hosted dispatch,
zero automatic retry. Content commit và manifest commit phải tách riêng.

Acceptance: local `67/67 + 83/83`; hosted Ubuntu/macOS/Windows pass trên exact tuple;
manifest `verified-release` có `510` entries và bind đúng content commit; application
state được bảo toàn; zero blocker/material/unowned finding. Claim chỉ áp dụng cho
declared release envelope, không phải field maturity, absolute safety hoặc AOS-18.

## Final Review và handoff

Từng task tự chạy Final Review tương ứng exact scope. Review trong cùng phiên/model
là correlated self-review, không được gọi là independent. Mỗi task có content
checkpoint và Context Memory handoff riêng; chỉ durable handoff + `FRESH` mới mở
successor. W6-P3-T2 terminal vẫn blocked đến verified release handoff của T1c.
