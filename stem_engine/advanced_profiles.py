"""Reviewed advanced extensions; preserve registered demonstration parameters."""
import re
PROFILES = {
 "K-Means Clustering": {
  "aliases": ("k means clustering", "kmeans", "k means"),
  "scenes": {
   0: ("Optimization Objective", "K-means minimizes within-cluster squared distances by jointly selecting cluster assignments and centroid positions. It is an unsupervised optimization problem.", ["Within-cluster sum of squares", "Assignments and centroids"]),
   1: ("Scaling and Initialization", "Feature scaling affects Euclidean distances, while initial centroid positions influence the solution. K-means plus plus spreads initial centers to improve initialization.", ["Feature scaling", "Initial centroids", "K-means++ initialization"]),
   3: ("Squared Error Objective", "The objective sums squared Euclidean distances to assigned centroids. For fixed assignments, differentiating this objective with respect to a centroid gives the arithmetic mean as its minimizer.", ["J = sum of squared distances", "Fixed assignments: centroid = mean", "Assignment and update reduce J"]),
   4: ("Objective Reduction", "For the eight displayed points, the initial squared error is eight. Updating both centroids to their cluster means reduces it to four, without changing assignments.", ["Initial squared error = 8", "Updated squared error = 4", "Centroids: (0.5, 0.5), (8.5, 8.5)"]),
   5: ("Convergence and Limitations", "Alternating updates cannot increase the objective. Convergence does not guarantee a global optimum, and outliers or poorly scaled features can distort clusters.", ["Non-increasing objective", "Local optimum", "Sensitivity to scaling and outliers"]),
  }},
 "Gradient Descent": {"aliases": ("gradient descent",), "scenes": {
  0: ("First-order Optimization", "Gradient descent is a first-order optimization method. For a differentiable objective, the negative gradient gives the direction of steepest local decrease.", ["First-order optimization", "Negative gradient"]),
  1: ("Curvature and Step Size", "The gradient specifies local slope, while curvature influences the stable learning rate. Our quadratic surface has equal curvature in both parameter directions.", ["Gradient", "Curvature", "Learning rate"]),
  3: ("Contraction Condition", "For this quadratic loss, each parameter is multiplied by one minus twice the learning rate. Convergence requires the absolute value of this factor to be below one.", ["L = x^2 + y^2", "Update factor = 1 - 2 * rate", "Stable: 0 < rate < 1"]),
  4: ("Geometric Loss Reduction", "A learning rate of zero point one five gives a contraction factor of zero point seven. The loss therefore shrinks by a factor of zero point four nine each iteration.", ["Initial loss = 3.17", "Parameter factor = 0.7", "Loss factor = 0.49"]),
  5: ("Convergence Conditions", "This convex quadratic has a unique global minimum. More general nonconvex objectives can have stationary points that are not global minima.", ["Convex quadratic", "Unique minimum in this model", "Nonconvex limitations"]),
 }},
 "Free Fall": {"aliases": ("free fall", "free fall under gravity"), "scenes": {
  0: ("Ideal Gravitational Motion", "Free fall near Earth's surface is modeled by constant gravitational acceleration. The approximation neglects drag and variations in the gravitational field.", ["Constant gravitational acceleration", "Negligible drag"]),
  1: ("Initial Conditions", "Choose upward as the positive coordinate direction. Initial height and velocity define the initial conditions, while acceleration is negative gravitational acceleration.", ["Upward positive", "Initial height and velocity", "Acceleration = -g"]),
  3: ("Integrating Acceleration", "Integrating constant negative acceleration gives velocity as initial velocity minus gravity times time. Integrating again gives height as a quadratic function of time.", ["v = v0 - g*t", "h = h0 + v0*t - g*t^2/2"]),
  4: ("Impact Boundary Condition", "Setting height to zero for a release from ten metres gives impact time as the square root of twenty divided by gravity, approximately one point four three seconds.", ["h = 0", "t = sqrt(20/9.81)", "Impact time = 1.43 s"]),
  5: ("Model Validity", "The constant acceleration solution is mass independent in vacuum. Drag and substantial changes in altitude require a more detailed force model.", ["Mass independent in vacuum", "Drag changes motion", "Constant-g approximation"]),
 }},
}
def supports(topic):
    from .topic_normalization import concept_query
    q = concept_query(topic)
    return any(q in p['aliases'] for p in PROFILES.values())
def extension(title,index):
    return PROFILES.get(title,{}).get('scenes',{}).get(index)

# Advanced extension for the existing two-metre pendulum demonstration.
PROFILES["Simple Pendulum"] = {
 "aliases": ("simple pendulum", "pendulum motion", "pendulum"),
 "scenes": {
  0: ("Angular Oscillation", "A simple pendulum is a constrained oscillator. Gravity supplies a restoring torque, and the small angle approximation makes its angular motion approximately harmonic.", ["Restoring torque", "Small-angle approximation"]),
  1: ("Angular Variables", "The angular displacement is measured from the downward vertical. String length and gravitational acceleration determine the natural frequency in the ideal small angle model.", ["Angle from vertical", "Length L", "Gravity g"]),
  3: ("Equation of Motion", "The angular acceleration equals negative gravity divided by length, multiplied by the sine of the angle. For small angles in radians, sine is approximately the angle.", ["θ″ = −(g/L) sin θ", "sin θ ≈ θ", "T ≈ 2π√(L/g)"]),
  4: ("Period Calculation", "For length two metres and gravity nine point eight one, the angular frequency is about two point two one radians per second. Dividing two pi by this frequency gives approximately two point eight four seconds.", ["L = 2 m; g = 9.81 m/s²", "ω ≈ √(9.81/2) = 2.21 rad/s", "T ≈ 2.84 s"]),
  5: ("Model Limitations", "The ideal small angle period is independent of bob mass. At larger amplitudes the period increases, while air resistance and pivot friction dissipate mechanical energy.", ["Mass-independent ideal period", "Large-angle corrections", "Damping dissipates energy"]),
 }}
