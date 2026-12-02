# Evidence required before a reconstruction handoff

- Source identities and provenance, actual visual observations, primary/complementary/unused reference list, measured versus estimated dimensions, unseen-surface assumptions.
- Scene-specific builder and spec, editable shell and furniture, openings physically clear, appropriate materials/textures and correctly aimed cameras. Native metre scale and Blender Z-up / glTF Y-up mapping documented.
- Open source/lateral/reverse renders; compare layout, lighting and materials. Record observed defects and repairs. Never approve from filenames or automated scores.
- Reopen `scene.blend` in a fresh compatible Blender process, inspect geometry/materials/cameras and render. Preserve packed texture resources.
- Validate portable GLB with Khronos validator, import in a separate consumer and inspect. Reopen runtime GLB with all declared sidecars and verify resource paths; portable and runtime products have different capabilities.
- Build the actual Three.js viewer; test in Chrome desktop and narrow viewport: scene ready, orbit/pan/zoom/reset, source/3D toggle, presets and applicable controls, error/retry, download bytes, console/network errors. Narrow emulation is not a physical mobile-device test. Label software WebGL separately from hardware acceleration.
- Keep the official img2 review stages/gates and AHa acceptance as applicable. Neither replaces visual review.
- Hand off `blender/scene.blend`, `exports/scene.glb`, `exports/runtime/`, `renders/`, `viewer/`, generation sources, exact local start/reproduction commands and limits in README. Check links after packaging; materialize cache-dependent inputs when a standalone archive is requested.
- Installation fixtures prove only mechanisms. Without a real user photo/video, do not claim reconstruction fidelity or production acceptance.
