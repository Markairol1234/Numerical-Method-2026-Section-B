"""Phase 2 formulation, diagnostics, and reproducible benchmark tests."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import splu

import bridge_core as core
import bridge_reports as reports
from bridge_results import station_forces_for_member
from model_editor import copy_project
from solver_benchmarks import (
    AREA, E, FIXED, G, IY, IZ, J, displacement, frame_model, hermite_curvature,
    isolated_frame, run_benchmarks,
)
from solver_diagnostics import StabilityError, check_linear_solution, scaled_stiffness_condition


class TestSolverValidation(unittest.TestCase):
    def test_independent_benchmarks(self):
        for row in run_benchmarks():
            with self.subTest(benchmark=row.benchmark, quantity=row.quantity):
                self.assertTrue(row.passed, row)

    def test_frame_stiffness_energy_reference(self):
        base = np.array([E,G,AREA,4.,IY,IZ,J])
        for parameters in [base, *(base * (1 + np.eye(7)[i]) for i in range(7))]:
            e,g,a,l,iy,iz,j = parameters
            actual = core._frame_stiffness_local(*parameters)
            reference = np.zeros((12,12))
            for i,k,rigidity in ((0,6,e*a),(3,9,g*j)):
                gradient = np.zeros(12)
                gradient[[i,k]] = [-1/l,1/l]
                reference += l * rigidity * np.outer(gradient,gradient)
            for station in (0.5 - 0.5/np.sqrt(3), 0.5 + 0.5/np.sqrt(3)):
                curvature = hermite_curvature(station,l)
                for dofs, inertia, signs in (([1,5,7,11],iz,[1,1,1,1]),
                                             ([2,4,8,10],iy,[1,-1,1,-1])):
                    curvature_with_signs = curvature * signs
                    reference[np.ix_(dofs,dofs)] += e*inertia*l/2*np.outer(
                        curvature_with_signs,curvature_with_signs)
            np.testing.assert_allclose(actual,reference,atol=1e-9,rtol=1e-12)
            np.testing.assert_array_equal(actual,actual.T)
            eigenvalues=np.linalg.eigvalsh(actual)
            self.assertGreaterEqual(eigenvalues[0],-1e-8)
            self.assertEqual(np.count_nonzero(eigenvalues>1e-8),6)
            for translation in np.eye(3):
                u=np.r_[translation,np.zeros(3),translation,np.zeros(3)]
                np.testing.assert_allclose(actual@u,0,atol=1e-9)
            for rotation in np.eye(3):
                u=np.r_[np.zeros(3),rotation,np.cross(rotation,[l,0,0]),rotation]
                np.testing.assert_allclose(actual@u,0,atol=1e-9)

    def test_rotation_orientation_and_energy(self):
        for point in ((4,0,0),(0,4,0),(0,0,4),(1,2,3),(1e-7,3,1e-7)):
            nodes={1:(0.,0.,0.),2:point}
            for first,second in ((1,2),(2,1)):
                with isolated_frame(nodes,[("M1",first,second)],{1:FIXED}):
                    l,*axes=core.local_axes(first,second,27.)
                    basis=np.array(axes)
                    np.testing.assert_allclose(basis@basis.T,np.eye(3),atol=3e-15)
                    self.assertAlmostEqual(np.linalg.det(basis),1.)
                    np.testing.assert_allclose(basis[0],(np.asarray(nodes[second])-nodes[first])/l)
                    _,base_y,base_z=core.local_axes(first,second)[1:]
                    np.testing.assert_allclose(basis[1],np.cos(np.deg2rad(27))*base_y+np.sin(np.deg2rad(27))*base_z)
                    actual,t=core.element_stiffness_global("M1")
                    local=core._frame_stiffness_local(E,G,AREA,l,IY,IZ,J)
                    u=np.linspace(-0.01,0.01,12)
                    self.assertAlmostEqual(u@actual@u,(t@u)@local@(t@u),places=10)
                    np.testing.assert_allclose(actual@u,t.T@(local@(t@u)),atol=1e-10,rtol=1e-12)
                    with self.assertRaisesRegex(ValueError,"orientation"):
                        core.local_axes(first,second,float("nan"))

    def test_inclined_equivalent_load_resultants_and_reference_point(self):
        nodes={1:(1,2,3),2:(3,5,9)}
        l=7
        with isolated_frame(nodes,[("M1",1,2)],{1:FIXED}):
            point=core.MemberPointLoad("M1",.3,"Z+",11)
            uniform=core.MemberDistributedLoad("M1","Y-",2)
            model=frame_model([core.LoadCase(1,"mixed","test",point_loads=[point],
                                            distributed_loads=[uniform])])
            case=model.load_cases[0]
            result=model.solve_case(case)
            _,f,_=model._load_vectors(case)
            blocks=f.reshape(2,6)
            expected=np.array([0,-2*l,11])
            np.testing.assert_allclose(blocks[:,:3].sum(axis=0),expected,atol=1e-12)
            start,end=map(np.array,nodes.values())
            expected_moment=np.cross(start+.3*(end-start),[0,0,11])+np.cross((start+end)/2,[0,-2*l,0])
            np.testing.assert_allclose(
                (np.cross([start,end],blocks[:,:3])+blocks[:,3:]).sum(axis=0),expected_moment,atol=1e-11)
            np.testing.assert_allclose(result.reactions[1],-expected,atol=1e-8)
            ref=np.array((2.,4.,8.))
            new=model.equilibrium(result.displacements,f,reference=ref)
            old=result.equilibrium
            np.testing.assert_allclose(new.moment_residual,
                np.asarray(old.moment_residual)-np.cross(ref,old.force_residual),atol=1e-11)

    def test_point_load_station_discontinuity(self):
        stations=station_forces_for_member("M1",np.array([0,5,0,0,0,0]+[0]*6),
                                          4.,np.zeros(3),[(2.,np.array([0,-10,0]))])
        x=stations["stations_m"]
        center=np.flatnonzero(x==2.)[0]
        self.assertEqual(stations["shear_y_kN"][center-1],-5.)
        self.assertEqual(stations["shear_y_kN"][center],5.)
        self.assertEqual(stations["moment_z_kNm"][center],10.)
        self.assertEqual(stations["moment_z_kNm"][-1],0.)

    def test_superposition_and_combination_cache(self):
        with isolated_frame({1:(0,0,0),2:(4,0,0)},[("M1",1,2)],{1:FIXED}):
            a=core.LoadCase(1,"axial","test",nodal_loads=[core.NodalLoad(2,fx=8)])
            b=core.LoadCase(2,"mixed","test",nodal_loads=[core.NodalLoad(2,fy=5,mx=4)])
            model=frame_model([a,b])
            r1,r2=model.solve_case(a),model.solve_case(b)
            for alpha,beta in ((1.5,-2.),(-.25,1.6)):
                combo=core.LoadCombination(99,"same id","test",{1:alpha,2:beta})
                force,u=model.solve_combination(combo)
                np.testing.assert_allclose(force,alpha*model.load_vector(a)[0]+beta*model.load_vector(b)[0],atol=1e-12)
                np.testing.assert_allclose(u,alpha*r1.displacements+beta*r2.displacements,atol=1e-12)
                saved=force.copy()
                force[:] = 0
                np.testing.assert_array_equal(model.load_vector_cached_combo(combo),saved)
                np.testing.assert_allclose(model.combination_equilibrium[99].joint_residuals,0,atol=1e-8)
                combined=reports._member_end_forces(model,u,combo.factors)["M1"]
                end1=reports._member_end_forces(model,r1.displacements,{1:1})["M1"]
                end2=reports._member_end_forces(model,r2.displacements,{2:1})["M1"]
                np.testing.assert_allclose(combined,alpha*end1+beta*end2,atol=1e-9)
                full=alpha*model._load_vectors(a)[1]+beta*model._load_vectors(b)[1]
                support=model._compute_reactions(u,full,include_moments=True)[1]
                np.testing.assert_allclose(support, alpha*np.r_[r1.reactions[1],r1.reaction_moments[1]]+
                                           beta*np.r_[r2.reactions[1],r2.reaction_moments[1]],atol=1e-9)

    def test_instability_and_nonfinite_diagnostics(self):
        nodes={1:(0,0,0),2:(4,0,0)}
        for supports,extra,message in (({1:(1,1,1,0,0,0)},{},"rigid-body"),
                                       ({1:FIXED},{3:(8,0,0)},"Isolated")):
            with isolated_frame(nodes|extra,[("M1",1,2)],supports):
                case=core.LoadCase(1,"load","test",nodal_loads=[core.NodalLoad(2,fx=8)])
                with self.assertRaisesRegex(StabilityError,message):
                    frame_model([case]).solve_case(case)
        matrix=csc_matrix([[1.,1.-1e-11],[1.-1e-11,1.]])
        self.assertGreater(scaled_stiffness_condition(matrix,splu(matrix)),1e10)
        with self.assertRaisesRegex(StabilityError,"Nonfinite"):
            check_linear_solution(matrix,np.array([0.,np.nan]),np.zeros(2),2.)
        with self.assertRaisesRegex(StabilityError,"backward error"):
            check_linear_solution(matrix,np.array([0.,1.]),np.zeros(2),2.)

    def test_release_input_is_rejected_without_modifying_databases(self):
        with TemporaryDirectory() as folder:
            directory=Path(folder)
            copy_project(core.DATA_DIR,directory)
            path=directory/"members.csv"
            with path.open(encoding="utf-8-sig",newline="") as f:
                data=list(csv.reader(f))
            data[0].append("release_i")
            for i,row in enumerate(data[1:],start=1):
                row.append("RZ" if i==1 else "")
            with path.open("w",encoding="utf-8",newline="") as f:
                csv.writer(f).writerows(data)
            with self.assertRaisesRegex(core.DatabaseError,r"members.csv:2: release_i"):
                core.load_model_database(directory)

    def test_diaphragm_slave_input_order(self):
        nodes={1:(0,0,0),2:(2,0,0),3:(4,0,0),4:(6,0,0)}
        members=[("M1",1,2),("M2",2,3),("M3",3,4)]
        with isolated_frame(nodes,members,{1:FIXED}):
            case=core.LoadCase(1,"mixed","test",nodal_loads=[core.NodalLoad(4,fx=7,fz=2)])
            models=[core.FrameModel([case],core.Diaphragm("d","test",0,2,slaves))
                    for slaves in ([3,4],[4,3])]
            outcomes=[model.solve_case(case) for model in models]
            np.testing.assert_array_equal(outcomes[0].displacements,outcomes[1].displacements)
            np.testing.assert_allclose(outcomes[1].equilibrium.joint_residuals,0,atol=1e-8)

    def test_forces_and_couples_applied_directly_at_support(self):
        with isolated_frame({1:(0,0,0),2:(4,0,0)},[("M1",1,2)],{1:FIXED}):
            case=core.LoadCase(1,"restrained load","test",nodal_loads=[
                core.NodalLoad(1,fz=7,my=-3)])
            result=frame_model([case]).solve_case(case)
            np.testing.assert_array_equal(result.displacements,0)
            np.testing.assert_array_equal(result.reactions[1],[0,0,-7])
            np.testing.assert_array_equal(result.reaction_moments[1],[0,3,0])
            np.testing.assert_array_equal(result.equilibrium.joint_residuals,0)

    def test_disconnected_components_warn_or_fail_by_restraint_rank(self):
        nodes={1:(0,0,0),2:(4,0,0),3:(10,0,0),4:(14,0,0)}
        members=[("M1",1,2),("M2",3,4)]
        case=core.LoadCase(1,"test","test",nodal_loads=[core.NodalLoad(4,fx=1)])
        with isolated_frame(nodes,members,{1:FIXED,3:FIXED}):
            model=frame_model([case])
            model.solve_case(case)
            self.assertIn("disconnected components",model.diagnostic_warnings[0])
        with isolated_frame(nodes,members,{1:FIXED}):
            with self.assertRaisesRegex(StabilityError,"containing node 3"):
                frame_model([case]).solve_case(case)

    def test_global_assembly_at_shared_node_with_unequal_properties(self):
        nodes={1:(0,0,0),2:(2,0,0),3:(5,0,0)}
        members=[("M1",1,2),("M2",2,3)]
        with isolated_frame(nodes,members,{1:FIXED}):
            new_section=dict(core.SECTIONS["Synthetic"], A=3*AREA, A_mm2=3*AREA*1e6)
            core.SECTIONS["Larger"]=new_section
            core.MEMBER_SECTION_IDS["M2"]="Larger"
            model=frame_model([])
            active=model.assemble_stiffness().toarray()
            eq=[model.dof_map[node,"DX"] for node in (2,3)]
            k1=E*AREA/2
            k2=E*3*AREA/3
            np.testing.assert_allclose(active[np.ix_(eq,eq)],[[k1+k2,-k2],[-k2,k2]],rtol=1e-12)
            np.testing.assert_allclose(active,active.T,rtol=1e-12)
