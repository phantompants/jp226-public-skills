# Drawing requirements

## Contents
1. Views
2. Dimensioning
3. GD&T
4. Bill of materials
5. Material and manufacturing
6. Quality
7. Technical notes
8. Title block and document control
9. Graphics

## 1. Views

Include all that are needed to define the geometry and function. All views come from the same master geometry and use the stated projection method.

- **Orthographic:** front, rear, left, right, top and bottom. If a view adds no information, it may be left out; say which and why in the validation report.
- **Isometric:** assembled view; exploded view for assemblies; detail isometrics of complex parts.
- **Sections:** full, half, offset and local as suited, with standard cutting plane lines. Typical set: A-A main longitudinal centre section; B-B transverse interface; C-C functional connection; D-D local material or wall thickness. Show cavities, walls, ribs, bosses, fasteners, clearances and mating interfaces.
- **Details:** enlarged, with scale stated, for critical interfaces, fasteners, locating features, radii and chamfers, threads, snap fits, sealing surfaces, contact surfaces and process-sensitive geometry.

## 2. Dimensioning

- Cover overall, component and interface sizes, centre distances, diameters, radii, wall thicknesses, holes, threads, chamfers, edge breaks, angles, assembly clearances and locating dimensions.
- Prefer baseline or ordinate dimensioning from the datums. Avoid chains that stack tolerance. Dimension each feature once; mark reference values in brackets.
- Use plus/minus tolerances for sizes (diameters, widths, thicknesses). Locate features with theoretically exact dimensions plus position or profile tolerances, not plus/minus distances (ISO 14405-2 explains why).
- Dimensions must close across all views and sections, and every one traces to the master geometry or a named requirement.

## 3. GD&T (ISO 1101 and related)

- **Datums:** A primary, B secondary, C tertiary, from functional interfaces. Show the datum features and the reference frame, and state what degrees of freedom each removes.
- **Characteristics**, only where function justifies them: straightness, flatness, roundness, cylindricity, parallelism, perpendicularity, angularity, position, coaxiality or concentricity, symmetry, line profile, surface profile, circular run-out, total run-out.
- **Define:** size and geometric tolerances, general tolerances, functional clearances, assembly tolerances, material condition modifiers (ISO 2692) where useful, datum precedence and inspection requirements.
- Show a stack-up calculation for each functional clearance or fit, worst case at least.

GD&T specification table:

| No. | Feature | Characteristic | Zone and value | Modifier | Datums | Functional reason | Inspection method | Basis |
|---|---|---|---|---|---|---|---|---|

## 4. Bill of materials

Include every component, fastener, purchased part and subassembly. Item numbers match the balloons on the exploded and assembly views.

| Item | Part number | Description | Qty per assembly | Material and grade | Manufacturing process | Revision | Remarks |
|---|---|---|---|---|---|---|---|

## 5. Material and manufacturing

State, where they apply: material designation, grade and standard; mechanical properties with their source (supplier datasheet or standard); surface finish; coatings; heat treatment; corrosion protection; welding; moulding; shrinkage; draft; machining allowances; edge condition; surface quality.

**Injection moulded parts** also define: nominal wall, rib thickness, boss geometry, draft, gate location, parting line, ejector location, sink, flash and warpage limits. Gate, parting line and ejector positions stay `P` until the toolmaker agrees them. Shrinkage sets the tool cavity size; it is not a part tolerance, so never add one to the other.

**Other processes**, as they apply: tool access and internal radii (machining); bend radius, K-factor, grain and flat pattern (sheet metal); draft, allowance and porosity acceptance (casting); weld symbols, procedure and inspection level (welding); build direction, support, anisotropy and post-processing (additive).

## 6. Quality

**CTQ characteristics** affect safety, function, assembly, interchangeability, reliability or appearance. Classify (for example critical, major, minor) with the reason, and flag them on the drawing.

Inspection plan:

| No. | Characteristic | Requirement | CTQ class | Method | Equipment | Sample and frequency | Acceptance | Record |
|---|---|---|---|---|---|---|---|---|

Methods: CMM, optical, height gauge, micrometer, caliper, go/no-go gauge, functional gauge, surface roughness instrument, visual. Check the method can resolve the tolerance (a common guide is gauge uncertainty of about one tenth of the tolerance band).

Refer to, where applicable: First Article Inspection, Control Plan, Measurement System Analysis, Cp/Cpk, PPAP, non-conformance, engineering change and traceability. Set acceptance limits (for example a minimum Cpk) only where a real requirement supports them; otherwise `TBD`.

## 7. Technical notes

Numbered notes covering: units and projection; standards; general tolerances; material; process; surface finish; deburring and edges; assembly; inspection; special characteristics; revision and traceability; unresolved items.

## 8. Title block and document control

Company or project, title, drawing number, part number, revision, sheet number, scale, units, projection symbol, author, design engineer, checker, quality approval, approval date, standards, classification and release status. Leave names and dates blank unless supplied; never fill in a signature.

Revision history:

| Rev | Date | Description of change | By | Checked | Approved |
|---|---|---|---|---|---|

## 9. Graphics

White background, black linework, consistent line weights, centre and hidden lines, standard hatching, legible dimensions and arrows, consistent lettering, zoned border, clear tables, suitable scales (ISO 5455). No decoration or photorealistic backgrounds. Keep space between views, dimensions, notes and tables. Legibility beats fitting more in.
