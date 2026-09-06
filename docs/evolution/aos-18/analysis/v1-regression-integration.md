# V1 — Regression integration checkpoint

Status LOCAL-VERIFIED; task `aos18-v1-regression`; predecessor [G2](g2-failure-isolation.md).
Existing `.agents/evals/agent-os-evals.json` đăng ký 6 case aos18-learning-*;
`test_runner.py --shard` chỉ adapter JSON cho bounded unittest modules, không framework mới.
Mỗi shard selector độc lập, <=20 tests; runner hiện hữu giữ 90s timeout, heartbeat và
process-tree kill, zero retries. Không thay expected behavior của legacy cases.

Current integration result: 6/6 drivers PASS, gồm router 13, plan 8, memory 8,
recurrence 7, proposal 7, faults 8 — 51 assertions/tests trong 6 independent shards.
Governance delta: 3/3 cases PASS (integrity-core, cumulative-phase-review-enforcement,
portable-documentation-governance). Runtime source không đổi so với node-specific tests;
replay được biện minh bởi new runner registration/integration, không claim full legacy suite.
G2 isolation evidence reused vì predicates/runtime inputs không đổi.

Final Review PASS_AFTER_REMEDIATION (correlated): JSON registry reserialization tạo
format churn không cần thiết đã loại bỏ; giữ original bytes của existing cases và chỉ
append 6 definitions. No semantic change giữa measured và format-corrected registry.
Manifest regenerated sau formatting; no verified release provenance.

Capacity: test_runner.py <=150 source/test lines, eval registry data <=12000 bytes,
README.md + file này + charter <=180 docs lines; generated manifest/Context riêng.
Paths 5 non-generated, selected case driver <=20, seconds 120, concurrency 1, allocated 0.
Root cardinality same-base; Final Review before commit. Next: cumulative review, evidence
reachability/current-state/handoff; chưa Team Lead acceptance hoặc AOS19.
