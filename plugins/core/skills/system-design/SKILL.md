---
name: system-design
description: Design the structure of a feature or system before it is built, so several people can build it in parallel and no logic is duplicated across services. Use when a task asks for a design, an architecture, interfaces between services, or how to split work.
---

# System design

The goal of a design is to let a team build in parallel without stepping on each other, and
to make the decisions that are expensive to change later on purpose, not by accident.

Write it to `context/<request>/design.md` in the context repo, short enough to read in five
minutes. It should cover:

- the services or modules, and the interface between each pair;
- the data model;
- what goes in the shared library: logic that two or more services need, with its layout;
- how the work splits into separate files, so each person building it owns their own;
- the decisions you made and the risks, each with its reason.

Ground it in the code that exists: read the repos first, and reuse what is there.

Some decisions belong to the person or the manager (scope, or trade-offs that change cost or
timeline). Put those to them as a question instead of deciding.
