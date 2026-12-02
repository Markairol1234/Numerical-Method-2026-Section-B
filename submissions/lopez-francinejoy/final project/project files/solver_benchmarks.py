"""Independent frame benchmarks. Run python -B solver_benchmarks.py --csv PATH."""
import argparse
from contextlib import ExitStack, contextmanager
import csv
from dataclasses import asdict, dataclass
from pathlib import Path
from unittest.mock import patch

import numpy as np

import bridge_core as core
import bridge_reports as reports

E, G, AREA, IY, IZ, J, ALPHA = 200e6, 80e6, .02, 6e-5, 1.2e-4, 9e-5, 12e-6
FIXED = (1, 1, 1, 1, 1, 1)
DOFS = core.GLOBAL_DOFS
RTOL = 1e-9


@contextmanager
def isolated_frame(nodes, members, supports, *, section=None, material=None):
    """Install separate synthetic data for the production assembly/recovery path."""
    groups = {member: "DECK_CHORD" for member, _, _ in members}
    section = {**{"A": AREA, "Iy": IY, "Iz": IZ, "J": J,
                  "torsion_basis": "catalog_J"}, **(section or {})}
    section.update(A_mm2=section["A"] * 1e6, Ix_1e6mm4=section["Iz"] * 1e6,
                   Iy_1e6mm4=section["Iy"] * 1e6)
    material = {**{"E_MPa": E / 1000, "G_MPa": G / 1000, "density_kNm3": 77,
                   "therm_1e-6_C": ALPHA * 1e6}, **(material or {})}

    def clear():
        for func in (core.member_properties, core._rotation_matrix,
                     core.element_stiffness_global, core._element_stiffness_readonly):
            func.cache_clear()

    clear()
    try:
        with ExitStack() as stack:
            values = dict(NODES=nodes, MEMBERS=members, SUPPORTS=supports, MEMBER_GROUPS=groups,
                          SECTIONS={"Synthetic": section}, MATERIALS={"Synthetic": material},
                          MEMBER_SECTION_IDS=dict.fromkeys(groups, "Synthetic"),
                          MEMBER_MATERIAL_IDS=dict.fromkeys(groups, "Synthetic"),
                          _MEMBER_NODE_MAP={m: (i, j) for m, i, j in members})
            for key, value in values.items():
                stack.enter_context(patch.object(core, key, value))
            stack.enter_context(patch.object(reports, "MEMBERS", members))
            yield
    finally:
        clear()


def frame_model(cases):
    return core.FrameModel(cases, core.Diaphragm("test", "none", 0, 1, []))


def displacement(model, result, node, dof):
    eq = model.dof_map[node, dof]
    return 0.0 if eq < 0 else result.displacements[eq]


def hermite_curvature(s, length):
    return np.array([(12*s-6)/length**2, (6*s-4)/length,
                     (6-12*s)/length**2, (6*s-2)/length])


def planar_reference(nodes, members, actions):
    """Independent dense 2D energy integration, fixed column bases at nodes 1 and 4."""
    n = len(nodes) * 3
    matrix = np.zeros((n, n))
    elements = []
    for member, i, j in members:
        chord = np.asarray(nodes[j])[:2] - np.asarray(nodes[i])[:2]
        length = np.linalg.norm(chord)
        c, s = chord / length
        rotate = np.array([[c,s,0],[-s,c,0],[0,0,1]])
        transform = np.kron(np.eye(2), rotate)
        local = E * AREA / length * np.outer([1,0,0,-1,0,0], [1,0,0,-1,0,0])
        bending_eqs = [1,2,4,5]
        inertia = IY if abs(c) < 1e-15 else IZ
        for x in (0.5 - 0.5/np.sqrt(3), 0.5 + 0.5/np.sqrt(3)):
            curvature = hermite_curvature(x, length)
            local[np.ix_(bending_eqs,bending_eqs)] += E * inertia * length/2 * np.outer(curvature,curvature)
        slots = [3*(node-1)+idx for node in (i,j) for idx in range(3)]
        matrix[np.ix_(slots,slots)] += transform.T @ local @ transform
        elements.append((member,slots,local,transform))
    free = [3,4,5,6,7,8]
    disp = np.zeros(n)
    disp[free] = np.linalg.solve(matrix[np.ix_(free,free)], actions[free])
    return disp, matrix @ disp - actions, {
        member: local @ (transform @ disp[slots]) for member,slots,local,transform in elements
    }


@dataclass(frozen=True)
class Result:
    benchmark: str
    quantity: str
    units: str
    reference: str
    expected: float
    actual: float
    absolute_error: float
    relative_error: float | None
    absolute_tolerance: float
    relative_tolerance: float
    passed: bool


def run_benchmarks(capture=None):
    records = []

    def check(name, qty, unit, expected, actual, equation):
        expected, actual = float(expected), float(actual)
        error = abs(actual - expected)
        atol = {"m":1e-11, "rad":1e-11, "kN":1e-8, "kN.m":1e-8}[unit]
        records.append(Result(name,qty,unit,equation,expected,actual,error,
                              error/abs(expected) if abs(expected)>atol else None,
                              atol,RTOL,error <= atol+RTOL*abs(expected)))

    def balance(name, result):
        check(name,"global force residual norm","kN",0,result.equilibrium.force_norm,"sum(force)")
        check(name,"global moment residual norm","kN.m",0,result.equilibrium.moment_norm,"sum(r x F + M)")
        check(name,"joint force residual max","kN",0,result.equilibrium.joint_force_max,"joint balance")
        check(name,"joint moment residual max","kN.m",0,result.equilibrium.joint_moment_max,"joint balance")

    length, force, w, moment = 4., 10., 3., 6.
    for dof, force_axis, rotation, inertia in (("DY","Y","RZ",IZ),("DZ","Z","RY",IY)):
        for divisions in (2, 4, 8):
            nodes = {i+1:(i*length/divisions,0.,0.) for i in range(divisions+1)}
            members = [(f"M{i}",i,i+1) for i in range(1,divisions+1)]
            end = divisions+1
            mid = divisions//2+1
            supports = {1:(1,1,1,1,0,0),end:(0,1,1,0,0,0)}
            with isolated_frame(nodes,members,supports):
                cases = [core.LoadCase(1,"central load","test",nodal_loads=[
                            core.NodalLoad(mid,**{f"f{force_axis.lower()}":-force})]),
                         core.LoadCase(2,"uniform load","test",distributed_loads=[
                            core.MemberDistributedLoad(m,force_axis+"-",w) for m,_,_ in members])]
                model = frame_model(cases)
                for case in cases:
                    result = model.solve_case(case)
                    name = f"simple-{force_axis}-{divisions}-{case.id}"
                    total = force if case.id==1 else w*length
                    peak = force*length/4 if case.id==1 else w*length**2/8
                    delta = (force*length**3/48 if case.id==1 else 5*w*length**4/384)/(E*inertia)
                    for node in supports:
                        check(name,f"reaction N{node}","kN",total/2,
                              result.reactions[node][1 if force_axis=="Y" else 2],"symmetry, sum(F)=0")
                    check(name,"midspan displacement","m",-delta,displacement(model,result,mid,dof),"Euler-Bernoulli midspan")
                    check(name,"midspan rotation","rad",0,displacement(model,result,mid,rotation),"symmetry")
                    end_forces = reports._member_end_forces(model,result.displacements,{case.id:1})
                    check(name,"midspan moment magnitude","kN.m",peak,
                          abs(end_forces[f"M{mid-1}"][11 if force_axis=="Y" else 10]),"simple-span equilibrium")
                    first = end_forces["M1"]
                    check(name,"first-element i-end shear","kN",total/2,
                          first[1 if force_axis=="Y" else 2],"simple-span vertical reaction")
                    balance(name,result)
                    if capture is not None and name.startswith("simple-Y-2-"):
                        capture(name, model, case, result, end_forces)

        for divisions in (1, 2, 4, 8):
            nodes = {i+1:(i*length/divisions,0.,0.) for i in range(divisions+1)}
            members = [(f"M{i}",i,i+1) for i in range(1,divisions+1)]
            end = divisions+1
            axis = force_axis.lower()
            rot_axis, rot_sign = ("z",1) if axis=="y" else ("y",-1)
            with isolated_frame(nodes,members,{1:FIXED}):
                cases = [core.LoadCase(1,"tip force","test",nodal_loads=[
                            core.NodalLoad(end,**{f"f{axis}":force})]),
                         core.LoadCase(2,"tip moment","test",nodal_loads=[
                            core.NodalLoad(end,**{f"m{rot_axis}":rot_sign*moment})]),
                         core.LoadCase(3,"uniform","test",distributed_loads=[
                            core.MemberDistributedLoad(m,force_axis+"+",w) for m,_,_ in members])]
                model = frame_model(cases)
                for case,(df,rf,sf,sm) in zip(cases,(
                        (force*length**3/3,force*length**2/2,force,force*length),
                        (moment*length**2/2,moment*length,0,moment),
                        (w*length**4/8,w*length**3/6,w*length,w*length**2/2)),strict=True):
                    result = model.solve_case(case)
                    name = f"cantilever-{force_axis}-{divisions}-{case.id}"
                    check(name,"tip displacement","m",df/(E*inertia),displacement(model,result,end,dof),"Euler-Bernoulli cantilever")
                    check(name,"tip rotation","rad",rot_sign*rf/(E*inertia),displacement(model,result,end,rotation),"Euler-Bernoulli cantilever")
                    check(name,"support force","kN",-sf,result.reactions[1][1 if axis=="y" else 2],"sum(F)=0")
                    check(name,"support moment","kN.m",-rot_sign*sm,result.reaction_moments[1][2 if axis=="y" else 1],"sum(M)=0")
                    end_forces = reports._member_end_forces(model,result.displacements,{case.id:1})
                    end_force = end_forces["M1"]
                    check(name,"i-end moment","kN.m",-rot_sign*sm,end_force[5 if axis=="y" else 4],"root action")
                    balance(name,result)
                    if capture is not None and name.startswith("cantilever-Y-2-"):
                        capture(name, model, case, result, end_forces)

    for coords, reverse in (((4.,0.,0.),False),((2.,3.,6.),True),((0.,0.,5.),True)):
        nodes={1:(0.,0.,0.),2:coords}
        members=[("M1",2,1)] if reverse else [("M1",1,2)]
        axis=np.asarray(coords)/np.linalg.norm(coords)
        for area, modulus, load in ((AREA,E,25.),(AREA,E,-25.),(2*AREA,E,25.),(AREA,E/2,25.)):
            name=f"axial-{coords}-{area:g}-{modulus:g}-{load:g}"
            with isolated_frame(nodes,members,{1:FIXED},section={"A":area},
                                material={"E_MPa":modulus/1000}):
                case=core.LoadCase(1,"axial","test",nodal_loads=[core.NodalLoad(2,*(load*axis))])
                model=frame_model([case])
                result=model.solve_case(case)
                tip=[displacement(model,result,2,dof) for dof in DOFS[:3]]
                check(name,"axial displacement","m",load*np.linalg.norm(coords)/(modulus*area),
                      np.dot(tip,axis),"PL/EA")
                check(name,"support projected force","kN",-load,np.dot(result.reactions[1],axis),"sum(F)=0")
                actions=reports._member_end_forces(model,result.displacements,{1:1})["M1"]
                check(name,"signed tension at local j end","kN",load,actions[6],"local cut force convention")
                balance(name,result)

    torsion_shapes = (("circle", np.pi*.08**4/2, np.pi*.08**2, np.pi*.08**4/4, np.pi*.08**4/4),
                      ("ellipse", np.pi*.12**3*.06**3/(.12**2+.06**2), np.pi*.12*.06,
                       np.pi*.12*.06**3/4, np.pi*.12**3*.06/4))
    for shape,j,area,iy,iz in torsion_shapes:
        for l,g,torque in ((3.,G,12.),(5.,G/2,-12.)):
            with isolated_frame({1:(0,0,0),2:(l,0,0)},[("M1",1,2)],{1:FIXED},
                                section={"J":j,"A":area,"Iy":iy,"Iz":iz},
                                material={"G_MPa":g/1000}):
                case=core.LoadCase(1,"torque","test",nodal_loads=[core.NodalLoad(2,mx=torque)])
                model=frame_model([case])
                result=model.solve_case(case)
                name=f"torsion-{shape}-{l:g}"
                check(name,"tip twist","rad",torque*l/(g*j),displacement(model,result,2,"RX"),"TL/GJ")
                check(name,"support torque","kN.m",-torque,result.reaction_moments[1][0],"sum(Mx)=0")
                actions=reports._member_end_forces(model,result.displacements,{1:1})["M1"]
                check(name,"i-end torque","kN.m",-torque,actions[3],"end action")
                check(name,"j-end torque","kN.m",torque,actions[9],"end action")
                balance(name,result)

    for dt in (35.,-35.):
        for restrained in (False,True):
            supports={1:FIXED}
            if restrained:
                supports[2]=(1,0,0,0,0,0)
            with isolated_frame({1:(0,0,0),2:(length,0,0)},[("M1",1,2)],supports):
                case=core.LoadCase(1,"thermal","test",temperature_loads=[core.TemperatureLoad(["M1"],dt)])
                model=frame_model([case])
                result=model.solve_case(case)
                name=f"thermal-{dt:+g}-{'restrained' if restrained else 'free'}"
                check(name,"tip translation","m",0 if restrained else ALPHA*dt*length,
                      displacement(model,result,2,"DX"),"alpha dT L")
                actions=reports._member_end_forces(model,result.displacements,{1:1})["M1"]
                check(name,"axial tension at local j end","kN",-E*AREA*ALPHA*dt if restrained else 0,
                      actions[6],"N=-EA alpha dT")
                check(name,"root axial reaction","kN",E*AREA*ALPHA*dt if restrained else 0,
                      result.reactions[1][0],"force balance")
                balance(name,result)

    nodes={1:(0,0,0),2:(0,3,0),3:(5,3,0),4:(5,0,0)}
    members=[("M1",1,2),("M2",2,3),("M3",4,3)]
    with isolated_frame(nodes,members,{1:FIXED,4:FIXED}):
        for name,nodal in (("portal-gravity",[core.NodalLoad(2,fy=-8),core.NodalLoad(3,fy=-8)]),
                           ("portal-lateral",[core.NodalLoad(3,fx=12)])):
            case=core.LoadCase(1,name,"test",nodal_loads=nodal)
            model=frame_model([case])
            result=model.solve_case(case)
            f=np.zeros(12)
            for load in nodal:
                f[(load.node_id-1)*3:load.node_id*3]=[load.fx,load.fy,load.mz]
            u,r,actions=planar_reference(nodes,members,f)
            for n in (2,3):
                for i,axis in enumerate(("DX","DY","RZ")):
                    check(name,f"N{n} {axis}","rad" if i==2 else "m",u[(n-1)*3+i],
                          displacement(model,result,n,axis),"independent dense planar energy integration")
            for n in (1,4):
                actual=[*result.reactions[n][:2],result.reaction_moments[n][2]]
                for i,value in enumerate(actual):
                    check(name,f"base N{n} component {i}","kN.m" if i==2 else "kN",r[(n-1)*3+i],
                          value,"independent dense planar energy integration")
            recovered=reports._member_end_forces(model,result.displacements,{1:1})
            # Vertical elements choose global Z as reference. Compare in-plane
            # axial, shear and moment in the planar axes, not the solver roll.
            for member,i,j in members:
                vertical=nodes[i][0]==nodes[j][0]
                indices=[0,2,4,6,8,10] if vertical else [0,1,5,6,7,11]
                signs=np.array([1,-1,1,1,-1,1]) if vertical else np.ones(6)
                for idx,value in enumerate(recovered[member][indices]*signs):
                    check(name,f"{member} local action {idx}","kN.m" if idx%3==2 else "kN",
                          actions[member][idx],value,"independent dense planar energy integration")
            balance(name,result)
            if capture is not None:
                capture(name, model, case, result, recovered)

    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv",type=Path)
    parser.add_argument("--walkthrough", type=Path, help="Save actual matrices for small beam and portal fixtures.")
    args=parser.parse_args()
    if args.walkthrough:
        import json
        from benchmark_walkthrough import capture_fixture

        fixtures = {}
        rows = run_benchmarks(lambda name, *data: fixtures.update({name: capture_fixture(*data)}))
        with args.walkthrough.open("x", encoding="utf-8") as stream:
            json.dump(fixtures, stream, allow_nan=False)
    else:
        rows = run_benchmarks()
    if args.csv:
        with args.csv.open("w",newline="",encoding="utf-8") as file:
            writer=csv.DictWriter(file,fieldnames=list(asdict(rows[0])))
            writer.writeheader()
            writer.writerows(map(asdict,rows))
    failures=[row for row in rows if not row.passed]
    print(f"{len(rows)} response checks; {len(failures)} failures")
    for row in failures:
        print(row)
    return bool(failures)


if __name__=="__main__":
    raise SystemExit(main())
