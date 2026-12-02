# STRUX Eight-Minute Presentation

**Gene Lowelle Roallos and Francine Joy Lopez**

BSCE 3D · Numerical Method Solutions
Technological University of the Philippines – Manila · Professor Mark Airol B. Escranda

Read the quoted text. Use the [live cue sheet](STRUX_EIGHT_MINUTE_DEMO.md)
for the matching clicks and prepared evidence.

## 0:00–0:40 · Introduction

> Good day, Professor Escranda. We are Gene Lowelle Roallos and Francine
> Joy Lopez. Our project is STRUX, a three-dimensional structural analysis
> application. We chose the Forth Bridge because its cantilever form makes
> the load path visible and gives us a model large enough to test a complete
> software workflow. We will show how one project moves from model input
> and analysis to results, verification and reporting.

## 0:40–1:25 · Bridge Model

> The Explorer lists 861 nodes, 2,008 members and 16 supports. The
> Architectural view shows the bridge form and context. The Structural
> view emphasizes connectivity and section representation. Both use
> the same underlying analytical model. The visual context is excluded
> from stiffness, mass and loads. I can switch views and keep the same
> member selection.

## 1:25–2:20 · Geometry, Materials and Sections

> I will search for M1 in Model Explorer. Properties shows its end nodes,
> length, material, section and local axes. A node stores a position in
> global coordinates. A member links two nodes and has local directions
> for interpreting internal forces. The Reference Libraries include
> material and AISC section data. Hot Rolled identifies a source category.
> Strength still depends on the selected grade and verified properties.
> Our bridge uses documented academic properties. Library records remain
> separate from the bridge assignments unless explicitly applied.

## 2:20–3:10 · Supports, Loads and Combinations

> Supports restrain specified degrees of freedom. Those restraints affect
> how the model transfers forces and where reactions appear. Loads shows
> the basic cases, including self-weight, deck dead load and railway live
> load. Combinations apply factors to the basic cases. The interface
> distinguishes configured combinations from those actually executed.
> The bridge load assumptions and factors are documented as provisional.

## 3:10–4:20 · Numerical Method and Analysis

> I will run analysis now. STRUX assembles a global stiffness matrix from
> the member contributions. The material, section and orientation affect
> each contribution. The solver applies the restraints and solves the
> reduced linear system for displacements. It recovers reactions and
> member actions from that solution. The reference run solves nine basic
> cases and 26 combinations. We use a linear elastic frame idealization,
> so the results depend on the inputs and assumptions in the report.

## 4:20–5:35 · Results and Visualization

> In Results, I will show the C1 self-weight scenario. Support Reactions
> reports forces in global directions. The sign indicates each reaction’s
> direction. Maximum Member Forces keeps the axial sign and reports the
> maximum shear and moment resultants. Selected Member and Force Diagrams
> show member actions in local directions. The Model workspace can show
> the deformed shape with visual amplification. The results sheets provide
> the numerical displacements.

## 5:35–6:30 · Member Detail and Assessment

> M1’s report shows the scenario, geometry and local-to-global axis
> matrix. A station is measured from end I. I can inspect the force
> values, diagrams and signed extrema. Academic Steel Assessment
> identifies applicable checks and missing inputs. A unity ratio
> compares demand with a verified resistance for a particular limit
> state. STRUX recovers the analytical demand. Numerical resistance and
> unity remain unavailable pending verified inputs and an approved method.

## 6:30–7:15 · Take-Off and Deliverables

> Material Take-Off groups quantities by material and section. It
> estimates nominal weight from member length, area and unit weight.
> C1 Reconciliation compares that estimate with the modeled self-weight.
> STRUX can produce a calculation report, result CSVs and vector
> drawings. The A1 poster brings together model views, diagrams,
> validation evidence and limitations.

## 7:15–8:00 · Verification and Conclusion

> The reference replay passed 35 force-and-moment equilibrium checks
> and 548 independent benchmark checks. The benchmarks compare the solver
> against known answers for controlled models. The physical sections,
> load basis, resistance and serviceability of the historical bridge
> still require separate evidence and review. STRUX gives us an academic
> workflow we can trace from inputs to results and exports. Thank you.
