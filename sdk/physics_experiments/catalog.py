"""Public comparison protocols, not derived physical laws or hardware drivers."""
from dataclasses import dataclass
from fractions import Fraction as Q

# (mass, length, time, electric current, temperature); coherent SI.
DIM = {
    "1": (0,0,0,0,0), "m": (0,1,0,0,0), "m^2": (0,2,0,0,0),
    "A": (0,0,0,1,0), "V": (1,2,-3,-1,0), "ohm": (1,2,-3,-2,0),
    "W": (1,2,-3,0,0), "J": (1,2,-2,0,0), "F": (-1,-2,4,2,0),
    "H": (1,2,-2,-2,0), "C": (0,0,1,1,0), "K":(0,0,0,0,1),
    "J/K": (1,2,-2,0,-1), "kg*m/s": (1,1,-1,0,0),
    "kg*m^2/s": (1,2,-1,0,0), "Pa": (1,-1,-2,0,0),
    "K/m^3":(0,-3,0,0,1), "1/s":(0,0,-1,0,0), "m/s":(0,1,-1,0,0), "T":(1,0,-2,-1,0),
    "V/m": (1,1,-3,-1,0), "(V/m)^2": (2,2,-6,-2,0), "Hz": (0,0,-1,0,0),
}

@dataclass(frozen=True)
class Check:
    name: str
    unit: str
    terms: tuple

@dataclass(frozen=True)
class Experiment:
    id: str
    category: str
    kind: str
    title: str
    applicability: str
    method: str
    fields: tuple
    checks: tuple
    example: tuple
    adversary: tuple
    positive: tuple = ()
    subluminal: tuple = ()

def check(name, unit, *terms):
    return Check(name,unit,tuple((Q(c),tuple(v.split()) if v else ()) for c,v in terms))

def fields(spec):
    return tuple(tuple(item.split(":")) for item in spec.split())

def E(id, category, kind, title, applicability, method, spec, checks, values, bad, positive=(), subluminal=()):
    return Experiment(id,category,kind,title,applicability,method,fields(spec),tuple(checks),
                      tuple(values.split()),tuple(bad.split()),tuple(positive),tuple(subluminal))

def equality(name,u,a,b):
    return check(name,u,(1,a),(-1,b))

def squares(name,u,a,b):
    return check(name,u,*[(1,f"{v} {v}") for v in a.split()],*[(-1,f"{v} {v}") for v in b.split()])

def odd(name,u,a,b):
    return check(name,u,(1,a),(1,b))

EXPERIMENTS = (
E("voltage-offset","Electrical","invariance","Voltage difference under common offset",
  "Two independently referenced electrostatic potentials; same physical nodes; apply common reference offset only.",
  "Record both nodes relative to two reference conventions; compare differences. Simulator or isolated low-energy teaching instrument.",
  "p0:V n0:V p1:V n1:V",
  [check("difference","V",(1,"p1"),(-1,"n1"),(-1,"p0"),(1,"n0"))],
  "5 2 12 9","5 2 12 8"),
E("voltage-polarity","Electrical","covariance","Voltage polarity under terminal exchange",
  "Same stable potential difference; only interchange measurement orientation.",
  "Read differential voltage in both orientations in a safe isolated simulator or supervised low-energy bench.",
  "v0:V v1:V",[odd("polarity","V","v0","v1")],"3 -3","3 -2"),
E("current-reversal","Electrical","covariance","Current reversal / odd linear response",
  "Linear resistor, same temperature and resistance, negligible transient/offset; not a diode or arbitrary active circuit.",
  "Use a low-energy circuit simulator or existing calibrated I-V records at opposite voltages.",
  "v0:V v1:V i0:A i1:A",
  [odd("voltage","V","v0","v1"),odd("current","A","i0","i1"),
   check("cross_power","W",(1,"v0 i1"),(-1,"v1 i0"))],
  "2 -2 1/100 -1/100","2 -2 1/100 -1/200"),
E("power-reversal","Electrical","invariance","Electrical power under joint voltage/current sign reversal",
  "Same two-terminal orientation or an odd linear element; signed voltage and current follow passive convention.",
  "Supply paired voltage/current observations; separate polarity checks prevent accepting an unrelated equal-power pair.",
  "v0:V i0:A v1:V i1:A",
  [odd("voltage","V","v0","v1"),odd("current","A","i0","i1"),
   check("power","W",(1,"v1 i1"),(-1,"v0 i0"))],
  "3 1/100 -3 -1/100","3 1/100 -3 1/100"),
E("circuit-reciprocity","Electrical","reciprocity","Two-port transresistance reciprocity",
  "Linear reciprocal two-port, consistent terminals and reference directions, no active nonreciprocal elements; matched conditions.",
  "Read transfer impedance in forward and reverse directions; DC real-valued responses in ohms.",
  "z12:ohm z21:ohm",[equality("reciprocity","ohm","z12","z21")],"220 220","220 235"),
E("current-balance","Electrical","balance-companion","Kirchhoff current continuity",
  "One lumped node, negligible unmodelled charge accumulation, all branches with fixed sign.",
  "Collect synchronized incoming and outgoing currents; this is a continuity check, not itself a group symmetry.",
  "i1:A i2:A o1:A o2:A",
  [check("balance","A",(1,"i1"),(1,"i2"),(-1,"o1"),(-1,"o2"))],
  "1/100 2/100 1/200 1/40","1/100 2/100 1/200 1/50"),
E("charge-balance","Electrical","balance-companion","Charge conservation enclosing a system",
  "All named charge reservoirs or flux totals accounted for; same unit and sign convention.",
  "Supply total charge before/after and net imported charge; no inferred missing charge.",
  "q0:C q1:C qin:C",[check("balance","C",(1,"q1"),(-1,"q0"),(-1,"qin"))],
  "1/10 3/10 1/5","1/10 3/10 1/10"),
E("lc-energy","Electrical","balance-companion","Ideal LC energy exchange",
  "Fixed positive ideal C and L; isolated lossless model, no resistance or unmeasured ports.",
  "Compare two time snapshots from a circuit simulator or recorded LC traces, with component calibration.",
  "cap:F ind:H v0:V i0:A v1:V i1:A",
  [check("energy","J",("1/2","cap v1 v1"),("1/2","ind i1 i1"),("-1/2","cap v0 v0"),("-1/2","ind i0 i0"))],
  "1/1000000 1/1000000 0 1 1 0","1/1000000 1/1000000 0 1 2 0",positive=("cap","ind")),
E("thermal-reciprocity","Thermodynamics","reciprocity","Onsager cross-response equality",
  "Near equilibrium; conjugate force/flux scales specified in advance, variables of compatible time-reversal parity, zero time-reversal-odd bias.",
  "Estimate dimensionless normalized L12 and L21 independently; retain conversion scales and uncertainties in provenance. Use simulated or archival data.",
  "l12:1 l21:1",[equality("reciprocity","1","l12","l21")],"1/4 1/4","1/4 1/3"),
E("thermal-cycle","Thermodynamics","balance-companion","Closed-cycle first-law balance",
  "Working substance returns to the same internal-energy state; heat into system and work done by it positive; all ports included. Not proof of reversibility.",
  "Compare independently integrated heat and work for a cycle using model outputs or public calorimetry.",
  "heat:J work:J",[equality("cycle_energy","J","heat","work")],"30 30","30 29"),
E("elastic-reciprocity","Materials","reciprocity","Elastic tangent cross-stiffness",
  "Stable smooth conservative elastic state; same reference and loading point; no plasticity/hysteresis; normal stress/strain conjugacy.",
  "Measure two cross derivatives on a calibrated specimen, or use linear elastic simulation. Retain actual perturbation and units.",
  "c12:Pa c21:Pa",[equality("reciprocity","Pa","c12","c21")],"1000000 1000000","1000000 1010000"),
E("spatial-translation","Mechanics","invariance","Separation under common translation",
  "Same Cartesian axis, simultaneous points and common length calibration; both points undergo same translation.",
  "Record coordinates of two marked points before/after translation or use simulation.",
  "a0:m b0:m a1:m b1:m",
  [check("separation","m",(1,"b1"),(-1,"a1"),(-1,"b0"),(1,"a0"))],
  "2 7 10 15","2 7 10 14"),
E("planar-rotation","Mechanics","covariance","Euclidean planar rotation",
  "Same calibrated orthonormal 2-D coordinates; c,s describe specified rotation, not inferred from the output.",
  "Use a rotation-stage or camera coordinates with calibrated scale, or analytic synthetic vectors.",
  "x0:m y0:m x1:m y1:m c:1 s:1",
  [check("rotation_setting","1",(1,"c c"),(1,"s s"),(-1,"")),
   check("x","m",(1,"x1"),(-1,"c x0"),(1,"s y0")),
   check("y","m",(1,"y1"),(-1,"s x0"),(-1,"c y0")),
   squares("norm","m^2","x1 y1","x0 y0")],
  "5 0 3 4 3/5 4/5","5 0 3 -4 3/5 4/5"),
E("reflection","Mechanics","covariance","Planar parity reflection across y-axis",
  "Polar position coordinates, declared y-axis reflection (not axial vectors or universal parity of dynamics).",
  "Reflect coordinates of a marked point; compare both components and norm.",
  "x0:m y0:m x1:m y1:m",
  [odd("x","m","x0","x1"),equality("y","m","y0","y1"),squares("norm","m^2","x1 y1","x0 y0")],
  "3 4 -3 4","3 4 3 4"),
E("momentum-balance","Mechanics","balance-companion","Momentum conservation along one axis",
  "Isolated pair, negligible external impulse along declared axis; no hidden momentum carriers.",
  "Use simulated or recorded before/after collision data; derive momenta from independently calibrated masses/velocities.",
  "p10:kg*m/s p20:kg*m/s p11:kg*m/s p21:kg*m/s",
  [check("momentum","kg*m/s",(1,"p11"),(1,"p21"),(-1,"p10"),(-1,"p20"))],
  "3 2 1 4","3 2 1 3"),
E("angular-momentum","Mechanics","balance-companion","Angular momentum balance",
  "Fixed reference axis; isolated system with negligible external torque impulse.",
  "Use recorded or simulated angular momentum of two sectors before and after.",
  "l10:kg*m^2/s l20:kg*m^2/s l11:kg*m^2/s l21:kg*m^2/s",
  [check("balance","kg*m^2/s",(1,"l11"),(1,"l21"),(-1,"l10"),(-1,"l20"))],
  "3 1 2 2","3 1 2 3"),
E("em-duality","Electromagnetism","covariance","Vacuum EM quarter-turn duality",
  "Source-free vacuum Maxwell comparison; paired field component E and c_light*B in V/m; same reference frame. Not a material or charged-source symmetry.",
  "Use simulated source-free vacuum field pairs, applying a specified 90-degree duality rotation; compare normalized components.",
  "e0:V/m b0:V/m e1:V/m b1:V/m",
  [equality("electric","V/m","e1","b0"),odd("magnetic","V/m","b1","e0"),
   squares("pair_norm","(V/m)^2","e1 b1","e0 b0")],
  "3 4 4 -3","3 4 4 3"),
E("rf-reciprocity","Waves and signals","reciprocity","Complex RF two-port reciprocity",
  "Linear time-invariant reciprocal network; identical calibrated reference impedances and frequency; no nonreciprocal bias.",
  "Compare archived or simulated complex S12/S21 at one frequency; repeat across frequencies as separate records.",
  "r12:1 j12:1 r21:1 j21:1",
  [equality("real","1","r12","r21"),equality("imag","1","j12","j21")],
  "1/2 1/4 1/2 1/4","1/2 1/4 1/2 -1/4"),
E("acoustic-reciprocity","Waves and signals","reciprocity","Acoustic two-port complex transfer",
  "Reciprocal, linear, stationary acoustic system, matched normalized port conventions and frequency; no mean-flow bias.",
  "Swap source and receiver with independently calibrated port normalization; use stored or simulated complex transmission.",
  "r12:1 j12:1 r21:1 j21:1",
  [equality("real","1","r12","r21"),equality("imag","1","j12","j21")],
  "1/3 -1/4 1/3 -1/4","1/3 -1/4 1/3 1/4"),
E("optical-rotation","Optics","covariance","Ideal linear-polarization quarter turn",
  "Pure real Jones vector in fixed transverse axes after common normalization, ideal lossless 90-degree rotator.",
  "Use calibrated polarimetry reconstructed signed amplitudes or optical simulation; intensity alone does not recover phase/sign.",
  "x0:1 y0:1 x1:1 y1:1",
  [odd("x","1","x1","y0"),equality("y","1","y1","x0"),squares("intensity","1","x1 y1","x0 y0")],
  "3/5 4/5 -4/5 3/5","3/5 4/5 4/5 3/5"),
E("quantum-phase-gate","Quantum","covariance","Unitary S phase gate on one qubit",
  "Ideal pure-state comparison, fixed computational-basis phase convention, S=diag(1,i); input amplitudes from a simulator or specified reconstruction, not a single shot.",
  "Compare complex amplitudes before and after the gate. Report norm and each amplitude component separately.",
  "ar0:1 ai0:1 br0:1 bi0:1 ar1:1 ai1:1 br1:1 bi1:1",
  [check("initial_norm","1",(1,"ar0 ar0"),(1,"ai0 ai0"),(1,"br0 br0"),(1,"bi0 bi0"),(-1,"")),
   check("final_norm","1",(1,"ar1 ar1"),(1,"ai1 ai1"),(1,"br1 br1"),(1,"bi1 bi1"),(-1,"")),
   equality("a_real","1","ar1","ar0"),equality("a_imag","1","ai1","ai0"),
   odd("b_real","1","br1","bi0"),equality("b_imag","1","bi1","br0")],
  "3/5 0 4/5 0 3/5 0 0 4/5","3/5 0 4/5 0 3/5 0 0 -4/5"),
E("quantum-global-phase","Quantum","invariance","Global phase invariance of basis probabilities",
  "Ideal normalized pure state; transformation is a declared global i factor, not a relative phase gate.",
  "Compare simulator amplitudes and squared magnitudes; absolute phase is not a standalone device observable.",
  "ar0:1 ai0:1 br0:1 bi0:1 ar1:1 ai1:1 br1:1 bi1:1",
  [check("initial_norm","1",(1,"ar0 ar0"),(1,"ai0 ai0"),(1,"br0 br0"),(1,"bi0 bi0"),(-1,"")),
   odd("a_real","1","ar1","ai0"),equality("a_imag","1","ai1","ar0"),
   odd("b_real","1","br1","bi0"),equality("b_imag","1","bi1","br0"),
   squares("p_a","1","ar1 ai1","ar0 ai0"),squares("p_b","1","br1 bi1","br0 bi0")],
  "3/5 0 4/5 0 0 3/5 0 4/5","3/5 0 4/5 0 0 3/5 0 -4/5"),
)

def boost_checks():
    return [
        check("lorentz_factor","1",(1,"g g"),(-1,"g g b b"),(-1,"")),
        check("ct_transform","m",(1,"ct1"),(-1,"g ct0"),(1,"g b x0")),
        check("x_transform","m",(1,"x1"),(-1,"g x0"),(1,"g b ct0")),
        check("interval","m^2",(1,"ct1 ct1"),(-1,"x1 x1"),(-1,"ct0 ct0"),(1,"x0 x0")),
    ]

EXPERIMENTS += (
E("lorentz-boost","Special relativity","covariance","Lorentz boost and invariant interval",
  "1+1 Minkowski chart, ct and x in metres, subluminal beta and positive gamma independently specified; frame origin common, x-axis boost.",
  "Compare two descriptions of the same event displacement; use exact model values or appropriately calibrated archival frame records.",
  "ct0:m x0:m ct1:m x1:m b:1 g:1",boost_checks(),
  "5 0 25/4 -15/4 3/5 5/4","5 0 25/4 15/4 3/5 5/4",positive=("g",),subluminal=("b",)),
E("spacetime-translation","Special relativity","invariance","Spacetime displacement under origin shift",
  "Same inertial chart basis and units, common spacetime translation, no boost or change of orientation.",
  "Supply coordinates of two events before and after a common origin shift.",
  "ta0:m xa0:m tb0:m xb0:m ta1:m xa1:m tb1:m xb1:m",
  [check("ct_displacement","m",(1,"tb1"),(-1,"ta1"),(-1,"tb0"),(1,"ta0")),
   check("x_displacement","m",(1,"xb1"),(-1,"xa1"),(-1,"xb0"),(1,"xa0"))],
  "0 0 5 3 7 2 12 5","0 0 5 3 7 2 12 6"),
E("proper-time","Special relativity","covariance","Inertial clock time dilation / proper interval",
  "Constant subluminal relative speed; same pair of events on one inertial clock worldline; ct values are c_light times elapsed times.",
  "Use a relativistic clock simulation or independently calibrated recorded clock data; do not mix coordinate time and proper time.",
  "ct_rest:m ct_lab:m x_lab:m b:1 g:1",
  [check("lorentz_factor","1",(1,"g g"),(-1,"g g b b"),(-1,"")),
   check("dilation","m",(1,"ct_lab"),(-1,"g ct_rest")),
   check("worldline","m",(1,"x_lab"),(-1,"b ct_lab")),
   check("proper_interval","m^2",(1,"ct_lab ct_lab"),(-1,"x_lab x_lab"),(-1,"ct_rest ct_rest"))],
  "4 5 3 3/5 5/4","4 5 -3 3/5 5/4",positive=("g","ct_rest","ct_lab"),subluminal=("b",)),
E("relativistic-light-cone","Special relativity","invariance","Null displacement under Lorentz boost",
  "Two descriptions of the same 1+1 null displacement under a prescribed subluminal x boost; homogeneous Minkowski chart.",
  "Use synthetic event pairs or calibrated signal-event records; this does not measure physical c from a dimensionless model.",
  "ct0:m x0:m ct1:m x1:m b:1 g:1",boost_checks()+[
   check("null_before","m^2",(1,"ct0 ct0"),(-1,"x0 x0")),
   check("null_after","m^2",(1,"ct1 ct1"),(-1,"x1 x1"))],
  "4 4 2 2 3/5 5/4","4 4 2 -2 3/5 5/4",positive=("g","ct0","ct1"),subluminal=("b",)),
E("local-relativistic-frame","General relativity interface","covariance","Local orthonormal tangent-frame Lorentz comparison",
  "At ONE event in a Lorentzian spacetime, calibrated orthonormal tetrad components of the same tangent vector, related by a prescribed x boost. No finite-region flatness assumption.",
  "Use a specified curved-spacetime model/tetrad or independent local frame data; this only tests a local Lorentz identity, not Einstein equations or curvature.",
  "ct0:m x0:m ct1:m x1:m b:1 g:1",boost_checks(),
  "5 0 25/4 -15/4 3/5 5/4","5 0 25/4 15/4 3/5 5/4",positive=("g",),subluminal=("b",)),
E("stationary-redshift","General relativity interface","invariance","Stationary-spacetime photon Killing-frequency relation",
  "Static spacetime with timelike Killing direction; static emitter/receiver; lapse factors alpha independently calibrated from the specified metric; no moving-observer or dynamic-spacetime claim.",
  "Compare archived or model-based frequencies and independently declared lapse factors; do not estimate lapse from the same frequencies being tested.",
  "alpha_e:1 alpha_r:1 f_e:Hz f_r:Hz",
  [check("killing_frequency","Hz",(1,"alpha_e f_e"),(-1,"alpha_r f_r"))],
  "4/5 1 500 400","4/5 1 500 450",positive=("alpha_e","alpha_r","f_e","f_r")),
)

EXPERIMENTS += (
E("tvsp-maxwell-reciprocity","Thermodynamics","reciprocity","TVSP Maxwell mixed-response symmetry",
  "Smooth equilibrium U(S,V), fixed other variables, dU=T dS-P dV. Compare partial T/partial V at fixed S to minus partial P/partial S at fixed V.",
  "Use independently estimated finite-difference slopes with truncation/measurement bounds or a declared smooth potential; preserve the held-fixed coordinate.",
  "dt_dv:K/m^3 dp_ds:K/m^3",[odd("mixed_derivative","K/m^3","dt_dv","dp_ds")],
  "2 -2","2 2"),
E("charge-flux-reciprocity","Electrical","reciprocity","Conservative charge–flux mixed derivatives",
  "Smooth conservative U(Q,Phi), dU=v dQ+I dPhi, independently varied Q and flux, fixed other variables; not an arbitrary dissipative RLC network.",
  "Compare partial voltage/partial flux to partial current/partial charge from a declared model or calibrated response data.",
  "dv_dphi:1/s di_dq:1/s",[equality("mixed_derivative","1/s","dv_dphi","di_dq")],
  "3/5 3/5","3/5 4/5"),
E("onsager-casimir","Thermodynamics","reciprocity","Onsager–Casimir reversal of time-odd bias",
  "Near-equilibrium linear response with independently established product of time-reversal parities p=+1 or -1; reverse all applicable time-odd biases; matched conjugate normalized scales.",
  "Compare normalized L12 at B with L21 at -B, including the prescribed parity sign. Keep source/calibration and bias convention in provenance.",
  "b0:T b1:T l12:1 l21:1 p:1",
  [odd("bias","T","b0","b1"),check("parity","1",(1,"p p"),(-1,"")),
   check("cross_response","1",(1,"l12"),(-1,"p l21"))],
  "1/10 -1/10 1/4 -1/4 -1","1/10 -1/10 1/4 1/4 -1"),
E("pressure-offset","Fluid dynamics","invariance","Pressure differences under a common offset",
  "Incompressible constant-property flow when only pressure gradient matters; no cavitation, compressibility or pressure-dependent constitutive response.",
  "Use two pressure taps and two reference conventions in simulation or calibrated archived data.",
  "p0:Pa q0:Pa p1:Pa q1:Pa",
  [check("pressure_difference","Pa",(1,"p1"),(-1,"q1"),(-1,"p0"),(1,"q0"))],
  "120000 110000 130000 120000","120000 110000 130000 119000"),
E("stokes-reciprocity","Fluid dynamics","reciprocity","Creeping-flow reciprocal response",
  "Steady incompressible Newtonian Stokes regime, same geometry and reciprocal boundary conditions, normalized conjugate forces and flows; no inertial or active nonreciprocal effects.",
  "Compare independently estimated dimensionless off-diagonal mobility coefficients in a numerical Stokes solver or calibrated microfluidic records.",
  "m12:1 m21:1",[equality("reciprocity","1","m12","m21")],
  "1/5 1/5","1/5 1/4"),
E("galilean-boost","Mechanics","invariance","Relative velocity under Galilean boost",
  "Nonrelativistic one-axis comparison, common velocity offset, same event/time conventions.",
  "Record or simulate two velocities in two frames with declared frame shift.",
  "a0:m/s b0:m/s a1:m/s b1:m/s v:m/s",
  [check("a_transform","m/s",(1,"a1"),(-1,"a0"),(1,"v")),
   check("b_transform","m/s",(1,"b1"),(-1,"b0"),(1,"v")),
   check("relative_velocity","m/s",(1,"a1"),(-1,"b1"),(-1,"a0"),(1,"b0"))],
  "5 2 3 0 2","5 2 4 1 2"),
E("mechanical-time-reversal","Mechanics","covariance","Time reversal of a mechanical state",
  "Time-reversal-even potential, no magnetic or dissipative effects, declared momentum reversal at a fixed position; instantaneous comparison, not proof of reversible trajectory.",
  "Compare phase-space state and its reverse from a model or calibrated state reconstruction.",
  "x0:m x1:m p0:kg*m/s p1:kg*m/s",
  [equality("position","m","x0","x1"),odd("momentum","kg*m/s","p0","p1")],
  "2 2 3 -3","2 2 3 3"),
E("fourier-time-shift","Waves and signals","covariance","Complex Fourier coefficient under a time shift",
  "Same fixed Fourier convention X(f)=integral x(t) exp(-i2pi f t) dt; exact or bounded prescribed C=cos(2pi f tau), S=sin(2pi f tau); complete support or periodic consistent sampling.",
  "Compare normalized complex coefficients for original and shifted signal; set phase from independent delay/frequency (not fit to output). Treat leakage/finite-window effects as limitations.",
  "r0:1 j0:1 r1:1 j1:1 c:1 s:1",
  [check("phase_setting","1",(1,"c c"),(1,"s s"),(-1,"")),
   check("real","1",(1,"r1"),(-1,"c r0"),(-1,"s j0")),
   check("imag","1",(1,"j1"),(-1,"c j0"),(1,"s r0")),
   squares("magnitude","1","r1 j1","r0 j0")],
  "4/5 3/5 24/25 -7/25 3/5 4/5","4/5 3/5 24/25 7/25 3/5 4/5"),
E("cubic-material-axis","Materials","invariance","Cubic material axis-equivalent elastic response",
  "Known cubic symmetry, aligned crystallographic axes, same homogeneous small-strain state, temperature and reference conditions; no arbitrary anisotropic claim.",
  "Compare independently measured normal longitudinal stiffnesses on three equivalent crystal axes, or model results.",
  "cxx:Pa cyy:Pa czz:Pa",
  [equality("xy","Pa","cxx","cyy"),equality("xz","Pa","cxx","czz")],
  "1000000 1000000 1000000","1000000 1000000 990000"),
E("atomic-rotational-degeneracy","Atomic physics","invariance","Rotationally degenerate spectral transition comparison",
  "Declared rotationally invariant atomic model, corresponding degenerate magnetic-sublevel transitions, no external splitting fields and valid selection rules; not every pair of spectral lines is degenerate.",
  "Use public spectroscopy for appropriately identified lines or an atomic model; include level identifiers, external fields and resolution in provenance.",
  "nu_a:Hz nu_b:Hz",[equality("degeneracy","Hz","nu_a","nu_b")],
  "500000000000000 500000000000000","500000000000000 500000001000000",positive=("nu_a","nu_b")),
E("length-contraction","Special relativity","covariance","Inertial length contraction",
  "Rod parallel to velocity, rest proper length, laboratory length measured at simultaneous lab endpoints; inertial relative motion; beta and gamma independently declared.",
  "Use calibrated relativistic model or suitable recorded data, with simultaneity conventions explicitly stated.",
  "l_rest:m l_lab:m b:1 g:1",
  [check("lorentz_factor","1",(1,"g g"),(-1,"g g b b"),(-1,"")),
   check("contraction","m",(1,"l_rest"),(-1,"g l_lab"))],
  "5 4 3/5 5/4","5 5 3/5 5/4",positive=("l_rest","l_lab","g"),subluminal=("b",)),
E("relativistic-doppler","Special relativity","covariance","Longitudinal relativistic Doppler",
  "Source rest frame; inertial receiver moving along photon direction, beta positive for recession; measured receiver frequency equals gamma(1-beta) times source frequency; no medium or gravitational redshift.",
  "Use a stated relativistic model or calibrated frequency data; determine relative speed independently.",
  "f0:Hz f1:Hz b:1 g:1",
  [check("lorentz_factor","1",(1,"g g"),(-1,"g g b b"),(-1,"")),
   check("doppler","Hz",(1,"f1"),(-1,"g f0"),(1,"g b f0"))],
  "1000 500 3/5 5/4","1000 2000 3/5 5/4",positive=("f0","f1","g"),subluminal=("b",)),
)

# Static protocol validation: declarations, dimensional consistency and fixture width.
BY_ID = {e.id:e for e in EXPERIMENTS}
if len(BY_ID) != len(EXPERIMENTS):
    raise RuntimeError("duplicate experiment")
for e in EXPERIMENTS:
    units = dict(e.fields)
    if len(units)!=len(e.fields) or len(e.example)!=len(units) or len(e.adversary)!=len(units):
        raise RuntimeError(f"invalid fields: {e.id}")
    if not set(e.positive+e.subluminal)<=set(units) or len({c.name for c in e.checks})!=len(e.checks):
        raise RuntimeError(f"invalid check/domain names: {e.id}")
    for name in e.subluminal:
        if units[name]!="1": raise RuntimeError("subluminal beta must be dimensionless")
    for c in e.checks:
        if not c.terms or len(c.terms)>32:
            raise RuntimeError("core coordinate limit")
        for coeff, variables in c.terms:
            dim=tuple(sum(DIM[units[v]][i] for v in variables) for i in range(5))
            if dim != DIM[c.unit] or not coeff:
                raise RuntimeError(f"dimension mismatch: {e.id}/{c.name}/{variables}")
