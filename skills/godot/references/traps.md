# Traps

Engine and editor behaviour that surprised an agent and was confirmed. A trap marked `4.6+` holds from that version on, and one marked `4.7` was seen on that version: check `config/features` in `project.godot` before relying on it.

## GDScript and the scene tree

- **Signal arguments** aren't checked against the declaration at `emit()`. A mismatch errors only in the handler, at emit time. Typed handler parameters catch it.
- **`bind()`** appends its arguments after the signal's. `unbind(n)` drops the signal's last `n`.
- **Typed `Dictionary.has()`** (4.4+): a key of the wrong type is an error, not `false`. Convert the key first.
- **Typed dictionaries** (4.4+) need both type arguments, and nested typed collections (`Dictionary[String, Array[int]]`) aren't supported. `get()` still returns `Variant`, so type the receiving variable.
- **Nested typed constants** (4.6–4.7, godot#88753): `godot-cli check types` fails them.
- **Variadic functions** (4.5+): the rest parameter is `...args: Array`. A typed `Array[int]` isn't supported there.
- **`global_position` before `add_child`** is resolved against no parent. Set the local `position`, or set the global one after adding the node.
- **`_ready()`** runs once, at the first entry into the tree, not on every entry. A freshly instantiated scene has its children before it enters the tree.
- **Traits** don't exist in 4.7. The trait proposals were closed unmerged.
- **`uid://` autoloads** (4.7): the autoload dialog writes `Name="*uid://…"` to project.godot. On a first import, before the UID cache resolves it, the analyzer types that autoload as a bare `Node`, so every script reading its members fails `Cannot infer the type`, then passes on a retry. Name each autoload by its `res://` path, rewriting what the dialog wrote. Upstream: [godot#119100](https://github.com/godotengine/godot/issues/119100).

## Editor and toolkit

- **Pinned shader defaults**: saving a ShaderMaterial from the editor writes every uniform's current default into the `.tres` (60 to 110 lines). After that, changing the shader's defaults no longer reaches it. `godot-cli mcp call` drops the pins its save adds; otherwise edit the single `shader_parameter/` line as text with the editor closed.
- **Toolkit 1.1.x**:
  - `resource_write` that changes a script drops properties and saves an Object as a String.
  - `resource_write` on `shader_parameter/x` can save the wrong value when the toolkit's own tool runs it. `godot-cli mcp call resource_write` fits each value to its declared type and checks the saved file, so use that.
  - `node_set_property` with a Godot literal string for a struct (`"Vector3(1, 2, 3)"`) on a sub-resource path (`shape:size`) stores a zero and reports SET_FAILED, or success in a batch. `godot-cli mcp call` reads the literal or refuses it before any set, so use that, or the tagged form (`{"type": "Vector3", …}`).
  - `scene_create_node` runs `class_name` scripts live and saves stray `metadata/` lines.
  - `node_call_method` doesn't run `@tool` builders.
  - `script_check` reports false errors after a rescan; confirm with `godot-cli check types`.
- **Unique names** (`%Name`) are scoped to the scene that owns the node, not the whole tree.

## Importing assets

- **Stale UIDs**: an `.import` file (often a `.glb.import`) can keep the `uid://` of an extracted resource that has since moved. Search `.import` files for the old UID after moving resources.
- **Vertex colours** become albedo only when the material's name ends in `-vcol`. Export the colours linear, because sRGB colours in `COLOR_0` draw too light.
- **FBX**: Godot imports FBX with ufbx. ASCII FBX clips can give one-frame bone pops that binary FBX doesn't, so convert ASCII to binary before importing.
- **Import a retargeted clip at its source's frame rate** (`animation/fps`). Resampling above that blends quaternions without fixing their sign, and a bone swings about 170° for a frame.

## Physics and navigation

- **Bodies added this frame** don't block ray casts yet. Wait two physics frames, or call `force_raycast_update()` after moving a `RayCast3D`.
- **`NavigationAgent3D`** stops once inside `target_desired_distance`, so it never walks to a target closer than that.
- **A `NavigationAgent3D` on a ramp** can stall with zero velocity and an unfinished path (4.7, unresolved).
- **Jolt ray casts** return `face_index` as -1 unless `physics/jolt_physics_3d/queries/enable_ray_cast_face_index` is on, which costs about 25% more memory on `ConcavePolygonShape3D`. Contacts between kinematic and static bodies aren't reported unless `physics/jolt_physics_3d/simulation/generate_all_kinematic_contacts` is on.
- **Generated floors**: a mesher (surface nets, marching cubes) can't mesh a layer thinner than one grid cell, which leaves holes in both the floor and its collision. Sweep collision rays over every walkable cell.
- **Path costs** (4.7) are per region and per link, with navigation layers as query filters. There are no per-agent costs. For per-type costs, twin the links on separate navigation layers and filter each agent type's queries.

## Rendering

- **`ALPHA` in a spatial shader** moves the material to the transparent pass, which loses shadows, SSAO, depth sorting and motion vectors. Cut-outs use `ALPHA_SCISSOR_THRESHOLD` instead.
- **`VISIBILITY_RANGE_FADE_SELF`** moves a fading instance into the transparent pass. A shader that writes `ALPHA` then overrides the fade, so both LODs draw whole, unsorted and without motion vectors, and flicker under FSR2 and TAA. Dither the crossfade in the opaque pass instead.
- **Reflection atlas**: `rendering/reflections/reflection_atlas/reflection_count` defaults to 64 probes per scenario, shared by every camera. Going over it crashes (`reflection_probe_instance_end_render`). A hidden probe still holds its slot. Free the slot with `set_base(RID())`, keep live only the probes of the area being drawn, and guard the count. `instance_set_scenario(RID())` also frees the slot but leaves a probe that's mid-render on the render list, which crashes with `scenario is null`.
- **`get_base()`** returns `RID(0)` for `ReflectionProbe` and `Light3D` nodes, which set their base through the `RenderingServer` directly, so a save-and-restore of the base kills the node for good. Re-create the node with `duplicate()` in place, and check that it renders again.
- **MultiMesh with motion vectors** double-buffers its instances. Calling `multimesh_set_mesh` and then writing per-instance data leaves an empty buffer, and the instances vanish. Write the buffer back whole after a mesh swap (`mm.buffer = mm.buffer`).
- **Depth fade against the sky**: the sky's cleared depth reads as solid, so a fade shader treats the sky as a wall right behind the surface. Treat cleared depth as infinitely far.
- **Built-in samplers** such as `TEXTURE`, passed into a shader function, compile in the editor but error in headless runs. Sample in the main function and pass the colour.
- **`TIME`** wraps at 3600 seconds by default (`rendering/limits/time/time_rollover_secs`).
- **Reflection probes**:
  - A probe renders once, one face a frame, and only when it's in view. Until then the room shows the fallback, and a shot taken then reads cold or blue.
  - A probe's `blend_distance` band at the box faces means walls, floors and ceilings take almost none of their own probe. Use blend 0 when the box matches the room.
  - Probes capture lights whose `layers` match their `cull_mask`. Put lights the player carries on a layer that no probe captures.
  - Mirror-smooth surfaces (roughness about 0.03) point-sample glints into the capture, and the blurred mips then wash the whole room pale. Keep wet surfaces at roughness 0.16 or above.
  - In dark ambient light, specular occlusion removes most reflections, and SSR adds little. Polished or wet materials there turn it off: `disable_specular_occlusion` on a `StandardMaterial3D`, `render_mode specular_occlusion_disabled` in a shader.

## 2D

- **Parent scale**: a `CollisionShape2D` under a scaled node is scaled with it, and non-uniform scale distorts circles and capsules. Size the shape instead.
- **Tile collision at seams**: separate square colliders on adjacent tiles can catch a sliding body on their seams. Test sliding along long runs; `TileMapLayer.physics_quadrant_size` (default 16) groups cells into one body per quadrant, and a single hand-made collision polygon removes seams entirely.
- **Snapped transforms with a smoothed camera** jitter the player against the background by a pixel. Snap the camera and its target the same way, or round the camera's final position yourself.

## Animation

- **Tweening a Control inside a container** is undone by the next layout pass ([UI](#ui)).
- **Root motion at loop boundaries** can jump by a whole cycle. Clamp or skip the frame where the clip wraps.
- **Custom timeline looping.** With `AnimationNodeAnimation.use_custom_timeline` enabled, set the node's `loop_mode` explicitly for a looping clip. The custom timeline uses the node's loop setting.
- **Stale bone poses at partial modifier influence (observed in 4.7.2).** A modifier can skip an unchanged bone without clearing its pending blend flag, and a later modifier can blend in a stale pose. If a grip or foot jumps on the first blended frame, keep the modifier's `influence` at 1 and interpolate from the incoming pose in the modifier's own code.

## UI

- **`ScrollContainer`** can keep a stale scroll-bar length after its list is rebuilt. Wait a frame, then reset the scroll.
- **Container children** get their transforms from the container, and its sort (4.7) resets them, so a tween on a child's position is undone at the next layout pass. Animate through the offset transform, or tween a child inside it.

## Audio

- **`max_polyphony`** defaults to 1, so a short sound repeated quickly cuts off the previous play.
- **Leaks at quit**: a sound still playing at shutdown can show up as a leak until the next mix. Stop the players before quitting.

## Performance

- **An uncapped frame of a `godot-cli` run reads 8.3 ms or more on macOS**, even with vsync off, while the root viewport is presented (4.7). Take the root off it: `RenderingServer.viewport_attach_to_screen(root.get_viewport_rid(), Rect2(), DisplayServer.INVALID_WINDOW_ID)`.
- **`OS.delay_msec()` overshoots on macOS**: 120 ms took about 230 ms in a run with no window (4.7). Time what it did rather than trust its argument.
- **`Performance.TIME_PROCESS` and `TIME_PHYSICS_PROCESS`** report the slowest step of the last second, updated once a second. Reading them every frame overstates both the mean and the p95. Time steps with `Time.get_ticks_usec()` instead.
- **`viewport_get_render_info` after `force_draw`** counts only the visible pass, so a MultiMesh or a GridMap octant counts once.
- **GPU time** from `viewport_get_measured_render_time_gpu()` is that viewport's drawing alone, so it never includes presenting. Sum it over every viewport that draws. It reads 0 on macOS (Metal, 4.7).

## Tests and runs

- **Heavy procedural builds in one GUT process** can segfault after several runs (4.7). Run them as scenarios in separate processes.
- **A headless and a drawn run** pace frames differently, so frame-dependent measurements (IK offsets, timings) differ between them. Measure each claim in the mode it's made for.

## Exporting

- **A successful export doesn't prove the build works.** Export can exit 0 despite GDScript errors (4.7). Run `godot-cli check types` before exporting, then launch the built binary and check its log.
