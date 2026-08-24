# AOS-17 Decision — Local-Verified Baseline closeout

Trạng thái: **ACCEPTED — CURRENT CUMULATIVE REVIEW IS NEXT**

Ngày: 2026-08-24

Decision ID: `AOS17-W6-D2`

## Context và authority

Hosted run #123 không chạy test nào: cả ba job kết thúc với `runner_id=0`, zero
steps vì GitHub Actions billing/spending limit. Run đã consumed. Trên exact source
freeze `42386345722ce9f1dcdb86ea3f85e83b17deeac4`, local behavioral đạt `67/67`
và offline portability đạt `83/83` trên `11/11` shard, attempt một và zero retry.

Owner chỉ thị:

- defer mọi AOS-17 hosted dispatch cho đến khi hạn ngạch reset đầu tháng 09/2026;
- chấp nhận tuple local trên làm technical basis để package và terminal handoff
  AOS-17 dưới classification **Local-Verified Baseline**;
- tiếp tục closeout nhưng không mở AOS-18.

Owner directive là authority cho acceptance/operating choice, không phải runtime
evidence. `docs/release-policy.md` vẫn là authority cho verified release: local
verification không thay hosted Ubuntu/macOS/Windows run và manifest release không
được tạo khi required gate 8 chưa đạt.

## Decision

Chọn **close AOS-17 bằng Local-Verified Baseline, defer canonical verified release**.

1. T1j local tuple được dùng đúng phạm vi declared local envelope. Không claim
   hosted, Ubuntu/macOS/Windows, cross-platform runtime hay field maturity.
2. W6-P2-T1k current cumulative re-review được mở sau handoff decision này và
   Context Memory `FRESH`; reviewer phải xét toàn bộ `c66b3a5..HEAD`, T1j failure và
   exact claim boundary.
3. T1l canonical two-commit verified release không chạy trong AOS-17 closeout và
   không mutate manifest. Material hosted gap có owner là project owner, target
   phase `AOS-19`, earliest dispatch `2026-09-01` Asia/Ho_Chi_Minh, và acceptance:
   quota/runner allocation được owner xác nhận restored; source/workflow/registry/
   manifest guards được pin fresh; local `67/67 + 83/83` và đúng một hosted
   Ubuntu/macOS/Windows `67/67 + 83/83` tuple pass; sau đó mới được tạo current
   phase verified release theo release policy. Failure consume tuple, zero retry.
4. Sau accepted T1k, T1n replay local package/update/application-data preservation
   và doctors trên current source, không build verified manifest. Output là local
   checkpoint evidence, không phải canonical release provenance.
5. Terminal T2 chỉ được mở sau T1k và T1n handoff. Handoff phải ghi rõ
   `verified_release=false`, `hosted_ci=DEFERRED`, `aos18_opened=false`.

## Challenge và alternatives

- **Mission drift:** không phát hiện. Quyết định giữ continuity/portability evidence
  cục bộ và owner sovereignty, không đổi capability outcome của orchestration.
- **Circular success:** đã loại bỏ bằng cách tách phase closeout khỏi verified
  release. T1k, T1n và T2 có oracle riêng; owner approval không tự làm test pass.
- **Outcome không đo được:** local tuple, package/update gates, doctors, Git state và
  claim flags đều hữu hạn, hash-bind được.
- **Scope quá rộng:** graph mới chỉ có docs-governance → cumulative review → local
  package checkpoint → terminal handoff; zero source/test/workflow/manifest mutation.
- **Invariant không enforce được:** hosted claim bị chặn bằng explicit
  `verified_release=false`, no-dispatch rule và release policy hiện hành. Lịch tháng
  không tự chứng minh quota restored; vẫn cần owner confirmation và fresh guards.
- **Product truth suy diễn:** chỉ classification/deferral do Owner cung cấp được xem
  là owner truth. Technical pass/fail vẫn lấy từ Git/test/runtime evidence.

Alternatives:

- Chờ quota rồi giữ nguyên graph: kỹ thuật sạch nhất nhưng bị Owner reject cho AOS-17
  closeout hiện tại.
- Sửa global release policy để local thay hosted: rejected; một giới hạn tài khoản
  tạm thời không đủ evidence để hạ safety/provenance gate xuyên project.
- Gọi baseline là verified release: rejected vì falsify hosted evidence và vi phạm
  release policy.
- Chọn Local-Verified Baseline với bounded defer: selected; bảo toàn facts, cho phép
  handoff hữu hạn và giữ đường promotion có acceptance rõ.

## Risk, recovery và claim limits

- Operational risk: AOS-17 chưa có current hosted proof sau atomic-lock remediation.
- Portability risk: offline portability tests không chứng minh runner thực trên ba OS.
- Compliance/cost: không dispatch trước quota reset; không thay đổi billing setting.
- Black swan: local environment có thể cùng blind spot với implementation; current
  reviewer phải disclose `correlated` và không suy independent validation.
- Recovery: decision docs có thể được supersede bằng owner-approved roadmap decision;
  canonical release chỉ resume qua task claim mới, fresh guards và release policy.

Việc close phase không có nghĩa hosted gap đã resolved, AOS-17 có canonical verified
release, package đã được public/published/deployed, hay AOS-18 được mở.

## Final Review

Verdict: `PASS`. Capacity admission: source/test `0/0`, documentation growth
`142/300`, machine-data growth `4191/16384`, generated Context paths disclosed;
zero workflow/manifest mutation, hosted dispatch hoặc retry. Documentation governance
`6/6`, phase-review contract `6/6`, Core manifest `510/510`, Lifecycle `BOUND` và
Genesis revision 2 confirmed. Reviewer relation: `correlated-self-review`; không
claim independent validation. T1k chỉ claimable sau durable handoff và Context Memory
trở lại `FRESH`.
