# Blender proof notes

The shot is generated procedurally from Blender meshes and keyframes. This file is tracked with the renderer source so changes to the renderer contract trigger its isolated validation workflow.

Workflow validation is pinned to Blender 4.5.3 and uses the authenticated Actions artifact handoff from the full-audio pilot.

The headless runner installs EGL/OpenGL runtime libraries before launching Blender.

The Blender binary download now uses the official mirror endpoint while retaining the official checksum verification.
