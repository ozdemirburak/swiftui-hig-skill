---
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill]
runs: 3
---
Audit the UI of my app against Apple's Human Interface Guidelines and the App Store Review Guidelines. The project's files are in project/. It runs on iPhone and iPad, with a deployment target of iOS 18. For each problem, give the file and line, why it matters, and the fix.
