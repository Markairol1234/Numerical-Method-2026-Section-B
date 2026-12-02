# GEO-001 terminal geometry audit

The audit began on phase-9-member-detail-and-material-takeoff at ccff202d65912a2a5f83a4f5921af0351703a8bc. The working tree already held a modified calculation PDF and untracked user CSVs, trial logs and report samples. The accepted Phase 9 ZIP matched SHA-256 3de5214ebcd2d6722b9423a91df72776d61c92c524f0df9ba30022cd63cfaa9a.

Both user screenshots were inspected. Screenshot 003033 shows the terminal posts and corresponds visually to the maximum-X end. Screenshot 003049 shows the gap and corresponds visually to the minimum-X end. This pairing follows the controlled replay and connectivity. The screenshot title alone cannot establish its original absolute project path, revision or backend. The displayed asymmetry is reproducible on the accepted model.

## Active project and terminal records

The controlled Windows replay through bridge_app.main opened C:/Projects/Forth_Bridge_Project/model_data, with model revision f53c10691d9483c8af8c3f63b691064dce3956c84d773c066e6693080bba13bd. All six active database CSVs match the accepted Phase 9 archive after newline normalization. The inspected records were nodes.csv, members.csv, supports.csv, materials.csv, sections.csv and visual_context.csv. Coordinates below are in solver global X, Y, Z in metres, with Y vertical. The source CSV order maps to solver (x_m, z_m, y_m).

M1182 is UPPER_CHORD, assigned UPPER_CHORD section and BridgeSteel material. Its I end is N511 at (0, 56, −9.5) and its J end is N512 at (17.13, 61.1, −9.5). It is 17.873077519 m long. N511 also joins M1267, M1882 and M1967. N512 also joins M1183. Its I end is 10.038645 m from support N426 at (0, 46, −10.38) in the same terminal plane. M1182 is the upper chord segment leading inward from that region.

| Record comparison | X = 0 m | X = 1,457.2 m |
|---|---|---|
| Nodes on terminal plane | 9 | 9 |
| Members touching terminal plane | 25 | 27 |
| Upper chord endpoints | N511 and N729 | N595 and N813 |
| Lower chord support endpoints | N426 and N644 | N510 and N728 |
| Upper and lower transverse ties | M1882 and M1881 | M1966 and M1965 |
| Direct upper-chord-to-support posts | N426–N511 and N644–N729 have no member records | M1434 joins N510–N595. M1868 joins N728–N813. Both are MAIN_POST |
| Inboard main diagonal pairs | M1266/M1267 and M1700/M1701 | M1432/M1433 and M1866/M1867 |
| Deck posts and shorter vertical deck webs | M1013/M1447 and M507/M760 | M1097/M1531 and M675/M928 |

In each plane the two upper chord endpoints are at Y = 56 m, Z = ±9.5 m. Lower chord support endpoints are at Y = 46 m, Z = ±10.38 m. The four supports retain identical analytical restraint flags (1,1,1,0,0,0), marked PROVISIONAL_ACADEMIC. No visual-context endpoint falls within 60 m of either terminal plane. Both ends retain deck, chord and diagonal connectivity. The two direct posts at maximum X explain the difference in member counts.

## Rendering and provenance

Controlled OpenGL and Matplotlib captures used orthographic undeformed wireframe with members and supports visible, node markers and loads hidden, and each terminal framed at the same azimuth and elevation. OpenGL's input and Matplotlib's two visible wireframe collections each accounted for all 2,008 analytical segments. OpenGL coordinates matched to 0.001 m for the segment comparison, and Matplotlib matched exactly. Both backends reproduced the gap and successfully picked M1182 at X = 0 m and M1434 at X = 1,457.2 m. In both cases single-click selected the recorded member and double-click opened its Member Detail Report. Renderer omission, visibility filtering, overlap and stale caching do not explain the reported gap for this model revision. See the [replay](PHASE_9_GEO001_NATIVE.txt) and [probe](phase9_geo001_probe.py).

The protected Phase 0 ZIP, stabilized Phase 0.5 ZIP and original Git member table at c6c2e0b match all 2,008 ordered member IDs, endpoint pairs and groups. The active node CSV also matches both early ZIP copies byte for byte. The current historical geometry member export confirms the same four direct-post lookup results. Git adds the nodes, supports and context at 008949f. Phase 1 updates the member assignments and support schema without changing the relevant member topology. The authoritative available academic geometry is the accepted checked-in CSV dataset, documented in MODEL_DATABASE.md. The repository and inspected archives supplied no instructor-approved original geometry establishing whether the absent terminal connections were intended.

## Disposition

Confirmed analytical record asymmetry (D/E), with intended geometry unresolved (G). A missing record in the table is confirmed for each minimum-X pair. Whether the academic model should include either connection is undocumented. Instructor clarification is required before any analytical change. The next action is to ask whether the current terminal detail is intentional and request an approved marked-up academic drawing or native model if a revision is intended.

A connectivity change could affect stiffness, self-weight, applicable generated loads, reactions, member forces, displacements, force and sampled translation envelopes, academic demand records and Material Take-Off. Member Detail Report, the comprehensive calculation report and vector drawings would also require revision-aware verification. The retained 23,305,785 exact numerical comparisons apply to the unchanged 35-scenario academic baseline. They do not validate a different connectivity revision.

This checkpoint contains documentation and controlled evidence only. No production source or analytical data changed. The full 241-test suite was not rerun because no source correction was required. Both protected PDF values and the three protected CSV contents were verified. Existing outputs, trial logs and archives were preserved, and no new cumulative ZIP was generated. Phase 10 is ready for separate software authorization on the accepted snapshot, with GEO-001 disclosed as open until the intended academic terminal detail is confirmed.
