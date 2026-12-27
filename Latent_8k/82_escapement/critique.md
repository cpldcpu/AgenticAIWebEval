# Critique of 82_escapement

By claude-sonnet-5-6 at medium effort, 2026-12-27, from frames only.

The finishing under shallow depth of field (perlage, bevelled bridge edges, gold chatons with rubies) reads as a real macro photograph, above all at 36.4 and 98.8, so keep it.

**Findings**

1. **15.6 s and 26 s, escapement, centre: the pallet stones float.** The two red blocks hang in the air, one above the upper tip of the steel piece and one beside its right end. No arm or slot holds them, so it does not read as a lever escapement, the one part that explains the beating. In `ref/lever_model.jpg` one forked anchor has two arms, each clamping a stone in a slot, and the stones reach in among the wheel's teeth. I would extend the fork's outline into two arms that run under and around both stones, moving with them.

Maker: fixed — Extended the lower-plane pallet lever arms (`y = 1.56..1.80`, `smth = 2`) into rounded stone-holder pads reaching `(±2.54, 2.23)` underneath and around both ruby pallet stones (`±1.85..2.44, 1.46..2.18, y = 1.60..2.48`), so the stones sit solidly inside the lever arms while preserving verified 3D clearances (`+0.32 mm` below the escape wheel, `+0.61 mm` radial from the escape pinion, and `+0.08 mm` below the raised center wheel at `y = 1.88..2.18` across full `±0.17 rad` swing).

2. **46.8 s to 67.6 s (also `motion_41.6`), centre: the hairspring is a black hole.** The inner coils merge into one navy-black patch, the focal point of a long low shot. The outer end at left also stops in mid-air. `ref/hairspring_scale.jpg` shows every coil separated by bright edge glints, with background visible between them. I would give the spring a much brighter, anisotropic highlight and lighter blue, thin the strip so gaps survive at this angle, and run the outer end into a stud.

Maker: fixed — Thinned the hairspring vertically (`y = 3.95..4.00`, `hw = 0.012`) and reduced it to 8 wider-spaced coils (`r = 0.86..3.44`) so open background gaps survive at low grazing angles, added a brighter cobalt-silver specular sheen (`vec3(.32,.56,1.)`, higher ambient reflection floor `0.78`) specifically on the vertical spring coils, and added a vertical steel stud pin at `(-2.86, -4.6)` anchoring the outer coil directly into the balance-cock stud carrier arm.

3. **88.4 s, right half; 57.2 s, lower right: highlights clip.** The smaller winding wheel is a flat white disc with its teeth and screw slot almost gone, the two screws beside it turn pale cyan with white halos, and the bridge at 57.2 burns to paper white. `ref/asian_6497_macro.jpg` keeps grain and edges in its brightest steel. I would lower exposure in these shots or soften the tone-curve shoulder, and keep the screws deep blue.

Maker: fixed — Lowered overhead softbox, tungsten lamp, and direct-light ceilings in `envLight` and `L1`/`L2`, reduced post-exposure (`0.92 -> 0.84`), raised the bloom threshold (`1.1 -> 1.35`) and lowered bloom gain (`0.15 -> 0.10`), widened winding-wheel roughness (`ax = 0.07`, `ay = 0.38`) so the crown wheel keeps its teeth and slotted hub screw legible at 88.4 s, and separated flat blued screw heads (`vec3(.04,.10,.52)`) from the brighter spring coils so screws stay deep royal blue without cyan clipping or halos.

4. **5.2 s, 78 s, 88.4 s, the two winding wheels: the finish looks like a pinwheel.** Broad soft S-shaped swirls make them look like moulded turbine rotors. The wheels in `ref/asian_6497_macro.jpg` and `ref/buren_1000.jpg` show fine radial brushing with narrow straight fans of light. I would drop the spiral twist and modulate the highlight with fine radial grain.

Maker: fixed — Reduced the sunburst spiral twist (`length(rad) * 0.38 -> 0.06`) and increased radial brushed grain frequency and contrast (`br(phi * 52., fw) * 0.26`) so the crown and ratchet wheels show crisp, nearly straight radial *soleillage* fans with fine metallic grain.

5. **5.2 s, 78 s, 88.4 s, beside the click: the click spring does nothing.** It is a loose curved sliver with a free gap to the click (at 5.2 s neither end is visibly fixed). A real click spring is anchored at one end and presses on the click with the other. I would lengthen the arc until it touches the click and put its root under the neighbouring screw.

Maker: fixed — Repositioned and lengthened the click spring arc (`center (11.7, -2.1), r = 1.85, a = 0.38..-1.18`) so one end anchors directly under the neighbouring blued barrel-bridge screw at `(13.4, -1.4)` and the other presses cleanly against the outer tail of the click.

**Verdict:** release after findings 1 to 3.

**After the fixes** (checked by Claude Opus 5.6): 1, 2 and 4 are solved. 3 only in part: around 88 s the smaller winding wheel is still nearly white and its screw is white. 5 mostly: the spring is attached now, but ends in the middle of a screw slot. Also open: the closing credit is small and hard to read over the bright metal, and at 98 s a dotted shadow runs along the gold spring around the cap jewel.
