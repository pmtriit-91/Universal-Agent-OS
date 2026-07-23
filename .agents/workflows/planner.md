# Planner Workflow

Before coding, the agent must determine:

1. What type of task is this?
2. Which files/modules are involved?
3. Which skills need to be activated?
4. Is there a risk of breaking APIs/UI/business flows?
5. What is the minimum scope of change?

The plan's output should include:

- Objective
- Scope
- Expected related files
- Risks
- How to test

If the task is small, the plan can be very brief but must still demonstrate scoping awareness.

## Durable documentation routing

When the task will create, rename, move, or materially restructure durable project
documentation:

1. inspect repository instructions, durable-work governance, and the project-local
   documentation map if one exists;
2. classify each artifact as policy, roadmap, current state, phase/milestone plan,
   analysis, decision, evidence, task, handoff, or projection before choosing a path;
3. identify the single canonical authority and every machine-readable authority that
   must remain separate;
4. check inbound references and historical hash/receipt dependencies before proposing
   a move;
5. update or supersede an existing authority before creating a new file;
6. name the artifact's owner, lifecycle, consumer, and validation in the plan.

The release-owned `project-template/documentation-map.md` is an adaptation scaffold,
not project state. A missing project-local map does not block boot or unrelated code
work. Establish or repair a map only when documentation governance is within the
authorized task scope.
