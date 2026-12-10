---
name: build-unity-player
description: Build, package, and verify Unity players for a requested platform or build profile. Use for player artifacts, build failures, and player smoke tests.
---

# Build Unity players

1. Locate the intended Unity project root and read `ProjectSettings/ProjectVersion.txt`. Use the matching Editor and confirm the target is supported by its installed modules and required SDKs. Resolve the target, build profile or configuration, and output path from the request and repository guidance. Use the project's default where it answers the request.
2. Use the repository's documented build command, CI entry point, or Editor menu first. Honor project setup for scenes, assets, defines, signing, and dedicated-server configuration when applicable. Keep configuration and serialized assets intact when the task is to produce a build. Keep credentials out of commands and shared logs.
3. If the project's Editor is already open, use its supported build entry point or Editor integration. Use only one Editor process per project checkout. For a closed checkout, use the matching Editor and the project's batch entry point. If the project has no wrapper, use its configured build from the Editor or the command-line options supported by that Editor version. For a custom batch build, use `-batchmode -quit -projectPath <root> -executeMethod <qualifiedStaticMethod> -logFile <log>` with the target or profile arguments that method expects. Resolve each target explicitly when building multiple platforms.
4. Use a fresh output directory when supported. For a fixed output location, verify that the expected artifacts came from this run. Check the exit status, current build report or log, and target-specific output. Some custom build methods can return successfully after logging a failed or canceled build. If the build is for handoff, capture the revision and any uncommitted inputs that went into it.
5. Run the requested or documented smoke check when the target can be run in the available environment. Report the Unity version, target and configuration, artifact path, result, and log or smoke-test evidence. For compile-only work, use the [Unity validation skill](../validate-unity-project/SKILL.md).
