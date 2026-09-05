# S2 — Irreducible Field + Privacy Proof

Status: VERIFIED design proof; owner Codex; task `aos18-s2`.
Predecessor [S1](s1-epistemic-contract.md); [execution authority](execution-plan.md).
Không collection, schema/storage hoặc engine được tạo tại S2.

| Candidate fact | Classification | Necessity, privacy và disposition |
| --- | --- | --- |
| Canonical subject kind/opaque ID/hash | DERIVABLE_LATER | Existing source đủ; output chỉ bounded ID/hash, không title/path |
| Recorded terminal disposition/reason | DERIVABLE_LATER | Chỉ field đã canonical; coarse taxonomy allowlist, unknown enum không echo |
| Plan dependencies/evidence references | DERIVABLE_LATER | Đọc committed receipt, không copy action/free text vào analytical output |
| Memory record/source freshness | DERIVABLE_LATER | Compare source hashes tại evaluation; không lưu copy memory summary |
| Exact routing synthetic input/expected label | DERIVABLE_LATER | Frozen test source công khai trong release payload; fixture không lấy user conversation |
| Original field prompt hoặc live tool transcript | UNNECESSARY | Không cần local synthetic claim; không logging hoặc reconstruct |
| Historical transient config/exposure | MUST_CAPTURE_CONTEMPORANEOUSLY_IF_CLAIM_DEPENDS_ON_IT | Field causal/rate claim không authorized/proven; giữ UNKNOWN, không capture để mở claim |
| Human acceptance/owner utility | MAY_REMAIN_UNKNOWN | Nếu không explicit canonical evidence, không suy từ success/handoff |
| Model ancestry/independence envelope | MAY_REMAIN_UNKNOWN | Không witnessed relation thì UNKNOWN; không tracking/account census |
| Account/session/host-instance ID | UNNECESSARY | Không material dependency cho claim hiện tại; cấm collection |
| Free-form error, arbitrary path, secret | UNNECESSARY | Bounded reason code thay thế; không echo parser exception |
| Analytical index/history/database | UNNECESSARY | Current bounded eval derive on demand; storage không tạo thêm evidence |

Không candidate nào đồng thời cần capture, irreducible, claim materially dependent,
không thể an toàn UNKNOWN và privacy cost justified. Vì vậy đề xuất D0 **zero new
persistent analytical state**; đây là kết luận từ claim envelope, không assertion rằng
mọi future field đều derivable. D0 phải decide riêng trước implementation.

## Minimize trước đọc và output

Default evaluator dùng synthetic corpus đã freeze; không scan conversation, private
attachments, environment hoặc telemetry directory. Diagnosis tương lai chỉ đọc explicit
canonical file được caller chọn, allowlisted root/type, bounded bytes, regular non-symlink
file; reject path escape và malformed/unsupported record trước phát hành claim.
Không xuất raw payload, arbitrary literal path, task title hoặc exception text. Output
allowlist: type, bounded ID/hash, reason code, outcome dimensions, unknowns, version,
corpus identity và bounded counts. Không network hoặc background persistence.

Feature-combination risk: ID/hash có thể link record trong cùng repository. Giữ local,
không account/host identity hoặc outbound export; caller chịu governed publication
boundary hiện có. Hash không được gọi là anonymization. Không cryptographic privacy claim.

## Failure và recovery proof obligation

Missing/corrupt/stale input chỉ vô hiệu analytical result; không đổi binding, Context,
lease hoặc ordinary task authority. Không migration/backfill vì không new state;
recompute từ corrected canonical evidence. Static corpus/version drift cần fail closed
hoặc explicit new result identity; không silently reuse previous claim.

Final Review PASS (correlated self-review): four classifications đủ, temporal field
không bị falsely gọi derivable, no indispensable private fact, UNKNOWN route giữ nguyên.
S2 chỉ design proof; I1/G2 phải kiểm runtime redaction/path/absence/corruption behavior.
Capacity: file này + `docs/evolution/aos-18/phase-charter.md`; docs <=180 lines,
source/test/data 0, paths 2, cases 0, seconds 120, concurrency 1, allocated 0;
generated transactions theo plan. Next D0.
