# Anim Studio Horror Proof

This isolated experiment creates a six-second, vertical 3D horror shot with a rigged mannequin, an animated door, a shadow figure, red practical lighting, and a moving camera.

The GitHub Actions workflow downloads the official portable Blender 4.5.3 archive rather than installing Blender through apt. This avoids apt's large dependency graph and stale mirror 404 failures. FFmpeg is used from the hosted runner when available.

This is a feasibility prototype, not yet a full production integration of anim-studio's external character assets or animation library.
