"""Conservative profile-first planning for basic registered STEM concepts."""
import re
from animation_engine.scientific_router import select_scientific_route
from .specialized_knowledge import get_scientific_profile

ROLES = ("introduction", "core_components", "mechanism", "model_explanation", "worked_example", "summary")
LABELS = ("Introduction", "Core Components", "Working Mechanism", "Scientific Model", "Worked Example", "Key Takeaways")
KEYS = ("introduction", "components", "mechanism", "model", "example", "summary")

def norm(value):
    return " ".join(re.sub(r"[\W_]+", " ", str(value).casefold()).split())

def match_profile(topic, level):
    from .engineering_profiles import lookup
    entry = engineering_entry(topic, level)
    if entry and level in {"beginner", "intermediate", "advanced"}:
        p = entry["profile"]
        return p, entry["subject"], [f"Identify the components of {p['title']}.", f"Explain the mechanism of {p['title']}.", f"Interpret the model of {p['title']}.", f"Apply {p['title']} to an example."]
    from .advanced_profiles import supports, extension
    if level not in {"beginner", "intermediate"} and not (level == "advanced" and supports(topic)):
        return None
    route = select_scientific_route(topic, scene_role="mechanism", level=level, dimension="auto")
    if not route.get("scientific_animation"):
        return None
    profile = get_scientific_profile(route["engine"], route["model"])
    from .topic_normalization import concept_query
    query = concept_query(topic)
    aliases = {norm(profile["title"]), norm(route.get("model", ""))}
    for item in (route, route.get("routing_2d") or {}):
        if item.get("matched_phrase"):
            aliases.add(norm(item["matched_phrase"]))
    if route.get("model") == "free_fall":
        aliases.update({"free fall under gravity", "free fall"})
    if query not in aliases:
        return None
    subjects = {"physics":"Physics", "machine_learning":"Machine Learning", "chemical_interaction":"Chemistry", "molecular_structure":"Chemistry", "biology":"Biology"}
    engine, model = route["engine"], route["model"]
    subject = subjects.get(engine)
    if engine == "stem_3d":
        subject = "Machine Learning" if model == "gradient_descent" else "Physics" if model == "projectile" else "Chemistry"
    if engine == "engineering":
        subject = {"client_server":"Computer Science", "electrical_circuit":"Electrical Engineering", "gear_transmission":"Mechanical Engineering"}.get(model)
    if not subject:
        return None
    objectives = [f"Identify the core components of {profile['title']}.", f"Explain the working mechanism of {profile['title']}.", f"Describe the scientific model of {profile['title']}.", f"Interpret the worked example of {profile['title']}."]
    objectives = ["Identify: " + ", ".join(sentences(profile["components"])),
                  "Explain: " + " ".join(sentences(profile["mechanism"])),
                  "Interpret: " + "; ".join(sentences(profile["model"])),
                  "Apply: " + "; ".join(sentences(profile["example"]))]
    # OBJECTIVE_LENGTH_GUARD_V1
    bounded_objectives = []

    for objective, fallback in zip(objectives, [
        f"Identify the core components of {profile['title']}.",
        f"Explain the working mechanism of {profile['title']}.",
        f"Describe the scientific model of {profile['title']}.",
        f"Interpret the worked example of {profile['title']}."
    ]):
        objective = " ".join(objective.split())

        if len(objective) > 150:
            parts = sentences(objective)
            selected = []

            for part in parts:
                proposed = " ".join(selected + [part])

                if len(proposed) > 150:
                    break

                selected.append(part)

            objective = " ".join(selected) or fallback

        if not 5 <= len(objective) <= 150:
            objective = fallback

        if not 5 <= len(objective) <= 150:
            raise ValueError("Invalid learning objective length")

        bounded_objectives.append(objective)

    if level == "advanced":
        for index in (1, 3, 4):
            item = extension(profile["title"], index)
            if item:
                bounded_objectives[index-1] = item[0] + ": " + item[2][0]
    return profile, subject, bounded_objectives

def classify(topic, level):
    matched = match_profile(topic, level)
    if not matched:
        return None
    profile, subject, objectives = matched
    return {"subject":subject,"scope":"specific_concept","learning_objectives":objectives}

def sentences(value):
    if isinstance(value, str):
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", value) if s.strip()]
    return [str(s).strip() for s in value if str(s).strip()]

def punct(value):
    return value.rstrip(".!?") + "."

def candidate(scene, package):
    matched = match_profile(package["topic"], package["level"])
    if not matched or package.get("scene_count") != 6:
        return None
    i = scene["scene_number"] - 1
    if scene["role"] != ROLES[i]:
        return None
    from .engineering_profiles import lookup
    entry = engineering_entry(package["topic"], package["level"])
    if entry:
        p = entry["profile"]
        lines = sentences(p[KEYS[i]])
        lines = [x for x in lines if len(x) <= 90][:4]
        lines = list(dict.fromkeys(lines + [p["title"], LABELS[i]]))[:4]
        return {"title": (p["title"] + " - " + LABELS[i])[:80], "narration": entry["spoken"][i], "display_content": lines}
    context = scene.get("scientific_context") or {}
    if not context.get("supported"):
        return None
    p = context["reference_profile"]
    facts = sentences(p[KEYS[i]])
    title = p["title"]
    if i == 0:
        narration = punct(p["introduction"]) + " We will explore its main components, working principles and a concrete example."
        lines = [title, p["introduction"]]
    elif i == 1:
        narration = "The core components in this example are " + ", ".join(facts) + ". Together, these are the elements shown in the scientific model."
        lines = facts
    elif i == 2:
        narration = " ".join(map(punct, facts))
        lines = facts
    elif i == 3:
        narration = "The scientific model uses these relationships: " + "; ".join(facts) + ". These describe the rules used in the demonstration."
        lines = facts
    elif i == 4:
        narration = "Consider the following worked example of " + title + ": " + "; ".join(facts) + ". These are the values and elements used in this example."
        lines = facts
    else:
        narration = "To summarize the key ideas of " + title + ": " + "; ".join(facts) + "."
        lines = facts
    # Spoken explanations for the verified neural-network demonstration.
    if title == "Artificial Neural Network":
        spoken = {
            0: "A neural network transforms input data into predictions through connected layers. Each neuron combines information from earlier neurons to produce an output.",
            1: "This example has two input neurons, three hidden neurons and one output neuron. Weights control the influence of connections, while biases shift each neuron’s weighted sum.",
            3: "Each neuron multiplies its inputs by their weights, adds a bias, and applies the sigmoid activation function. Sigmoid maps the weighted sum to a value between zero and one.",
            4: "With inputs of zero point eight and zero point four, the three hidden weighted sums are zero point six six, zero point two one and zero point two zero. The final prediction is approximately zero point six six two.",
            5: "Forward propagation combines weighted inputs and biases. Nonlinear activation allows neural networks to represent more complex relationships than a single linear transformation.",
        }
        narration = spoken.get(i, narration)

    # BATCH5C_SPOKEN_NARRATION_V1
    spoken_profiles = {
        "Free Fall": {
            0: "Free fall occurs when gravity is the only force acting on an object. Without air resistance, falling objects accelerate at the same rate.",
            3: "Height depends on initial position, initial velocity and gravitational acceleration. Near Earth's surface, gravity produces an acceleration of nine point eight one metres per second squared.",
            4: "An object released from ten metres above the ground takes approximately one point four three seconds to land. Its impact speed is about fourteen metres per second.",
        },
        "Gradient Descent": {
            0: "Gradient descent is an optimization algorithm that reduces a loss function by repeatedly adjusting model parameters.",
            3: "The loss is the sum of the squares of two parameters. Each update subtracts the learning rate multiplied by the corresponding gradient.",
            4: "Starting with parameters one point four and one point one, a learning rate of zero point one five reduces the loss from three point one seven to approximately zero point zero zero zero six after twelve updates.",
        },
        "Electrical Circuit and Ohm's Law": {
            3: "Ohm's law states that voltage equals current multiplied by resistance. We can calculate current by dividing the voltage by the resistance.",
            4: "A six volt supply connected to a three ohm resistor produces two amperes of current when the switch is closed. Opening the switch interrupts the current.",
        },
        "Gear Transmission": {
            3: "The driven gear speed equals the driver speed multiplied by the ratio of their tooth counts. External gears rotate in opposite directions.",
            4: "A twelve tooth driver rotating at sixty revolutions per minute drives a twenty four tooth gear at thirty revolutions per minute.",
        },
        "Water Molecular Structure": {
            0: "Water molecules contain two hydrogen atoms and one oxygen atom. Their arrangement produces a bent molecular structure.",
            3: "Two single covalent bonds connect the hydrogen atoms to oxygen. The molecule has a bent geometry with a bond angle of approximately one hundred and four point five degrees.",
        },
        "DNA Replication": {
            3: "Adenine pairs with thymine, while cytosine pairs with guanine. Each daughter DNA molecule retains one original strand and contains one newly synthesized strand.",
            4: "Consider the original sequence A, T, C, G, A, T. Its complementary sequence is T, A, G, C, T, A. Complementary pairing helps reproduce the genetic information.",
        },
        "K-Means Clustering": {
            3: "The algorithm assigns each point to its nearest centroid. Each centroid is then recalculated as the mean position of the points assigned to its cluster.",
        },
    }

    proposed = spoken_profiles.get(title, {}).get(i)

    if proposed and i != 2:
        target = scene["target_word_count"]
        minimum = max(5, int(target * 0.6))
        maximum = max(minimum, int(target * 1.5))

        if minimum <= len(proposed.split()) <= maximum:
            narration = proposed


    # BATCH5D_EDUCATIONAL_ADAPTATION_V1
    level = str(package.get("level", "")).casefold()
    audience = str(package.get("audience", "")).casefold()
    style = str(package.get("explanation_style", "")).casefold()

    # Natural explanations for remaining repetitive scenes.
    refinements = {
        "K-Means Clustering": {
            0: "K-means discovers groups in unlabeled data by placing similar observations into clusters. Each cluster is represented by a central point.",
            1: "Our example contains eight data points and two clusters. Each cluster has a centroid, and distance determines which centroid a point belongs to.",
            4: "The example starts with two centroids at coordinates zero, zero and eight, eight. After updating, their coordinates become zero point five, zero point five and eight point five, eight point five. Each cluster contains four points.",
        },
        "Free Fall": {
            1: "The model tracks a falling object, its initial height and the ground below it. Gravitational acceleration determines how its velocity changes.",
        },
        "Water Molecular Structure": {
            1: "Oxygen forms the central atom of the molecule. Two hydrogen atoms connect to it through covalent bonds, producing a three atom structure.",
            4: "Count the atoms in the displayed molecule. There are three atoms in total, connected by two single covalent bonds.",
            5: "Water has the chemical formula H two O. Its bent geometry and polar bonds are important features of its molecular structure.",
        },
        "DNA Replication": {
            1: "The original DNA strands provide templates. New strands are assembled from complementary nucleotides containing adenine, thymine, cytosine and guanine.",
        },
    }

    proposed = refinements.get(title, {}).get(i, narration)

    beginner_intro = {
        "Artificial Neural Network": "A neural network uses connected layers to turn input information into a prediction. Each layer processes information before passing it onward.",
        "K-Means Clustering": "Imagine sorting similar objects into groups. K-means performs a similar task with data, using central points to organize observations.",
        "Gradient Descent": "Imagine walking downhill toward the lowest point. Gradient descent follows a similar idea to reduce the error of a mathematical model.",
    }

    intermediate_intro = {
        "Artificial Neural Network": "An artificial neural network computes predictions through layers of weighted connections. Forward propagation combines linear transformations with activation functions.",
        "K-Means Clustering": "K-means is an unsupervised learning algorithm that partitions observations into clusters by minimizing their squared distances from assigned centroids.",
        "Gradient Descent": "Gradient descent iteratively updates model parameters in the direction opposite to the gradient to minimize a differentiable objective function.",
    }

    if i == 0:
        if level == "beginner" or "school" in audience:
            proposed = beginner_intro.get(title, proposed)
        elif level == "intermediate":
            proposed = intermediate_intro.get(title, proposed)

    if i == 4 and "step" in style:
        proposed = "Start with the given values. " + proposed

    if i != 2:
        target = scene["target_word_count"]
        minimum = max(5, int(target * 0.6))
        maximum = max(minimum, int(target * 1.5))

        if minimum <= len(proposed.split()) <= maximum:
            narration = proposed

    # BATCH6C_ROLE_NARRATION_V1
    from .role_narration import revise_narration
    narration = revise_narration(title, i, narration, scene["target_word_count"])

    if title == "K-Means Clustering" and i == 3 and narration.startswith("The objective is"):
        lines = ["Minimize sum of squared distances", "d² = (x − cx)² + (y − cy)²", "Centroid = mean of assigned points"]
    from .advanced_profiles import extension
    advanced = extension(title, i) if level == "advanced" else None
    if advanced:
        label, spoken, visual = advanced
        target = scene["target_word_count"]
        if max(5, int(target*.6)) <= len(spoken.split()) <= int(target*1.5):
            return {"title": label, "narration": spoken, "display_content": visual}
    # Keep whole facts, never truncate a scientific expression.
    lines = list(dict.fromkeys(x for x in lines if 0 < len(x) <= 90))[:4]
    if len(lines) < 2:
        lines = list(dict.fromkeys(lines + [title, LABELS[i]]))[:4]
    return {"title": (title + " - " + LABELS[i])[:80], "narration": narration, "display_content": lines}


# PHASE8F3C_ADVANCED_ENGINEERING
ADVANCED_ENGINEERING = {'Convolutional Neural Networks': ['Convolutional networks exploit spatial locality and parameter sharing, reducing the number of trainable weights compared with fully connected transformations of image data.', 'Kernel size, channel count, stride and padding determine the receptive field and output dimensions. Each output channel uses its own learned filter weights.', 'A sliding filter computes local weighted sums across the input. Reusing the same kernel at different positions produces a feature map with shared parameters.', 'For unit dilation, output width equals the floor of input width plus twice the padding minus kernel width, divided by stride, plus one.', 'A two by two filter of ones applied to values one, two, three and four produces ten. Learned filters replace these fixed coefficients during training.', 'Weight sharing supports translation equivariance under suitable conditions. Pooling and strided operations reduce spatial resolution, but can also discard useful information.'], 'Backpropagation': ['Backpropagation efficiently evaluates parameter gradients by applying reverse mode differentiation to the computational graph of a neural network and its scalar loss.', 'The computational graph contains activations, weights, biases and local derivatives. Intermediate forward values are retained because gradient calculations depend on these quantities.', 'Starting at the output loss, the backward pass propagates derivatives toward earlier layers. Contributions from multiple computational paths are accumulated at shared variables.', 'Each layer gradient combines its input activations with its error signal. The chain rule transfers that signal through the weight matrix and activation derivatives.', 'For prediction equal to twice a weight and loss equal to prediction squared, the derivative at weight one is eight by the chain rule.', 'Backpropagation computes gradients, while optimizers update parameters. Repeated multiplication of derivatives can cause vanishing or exploding gradients in sufficiently deep computational graphs.'], 'Transformer Architecture': ['Transformers model relationships between tokens using attention rather than requiring sequential recurrent processing. Their representations depend on contextual interactions and positional information.', 'Learned projections create query, key and value vectors. Attention heads capture different relationships, while positional information distinguishes otherwise unordered token representations.', 'Attention compares queries with keys, scales their dot products and normalizes the scores using softmax. The resulting weights combine the corresponding value vectors.', 'Scaling dot products by the square root of key dimension helps control score magnitude. Attention masks restrict interactions when future or padded tokens must be excluded.', 'For two attention scores, softmax produces positive weights that sum to one. Their weighted combination of value vectors forms the attention output.', 'Multihead attention combines several learned projections. Standard full attention has quadratic sequence length complexity, motivating efficient attention methods for longer input sequences.'], 'Principal Component Analysis': ['Principal component analysis constructs orthogonal directions that maximize projected variance, producing a lower dimensional linear representation of centered numerical observations.', 'The main quantities are centered observations, covariance matrices, eigenvectors and eigenvalues. Eigenvalues describe variance captured along their corresponding principal component directions.', 'The dominant covariance eigenvector defines the first principal component. Projecting centered observations onto this direction retains the greatest variance among unit length linear directions.', 'The covariance matrix is symmetric and positive semidefinite. Ordering its eigenvectors by decreasing eigenvalue provides successive orthogonal principal directions for dimensionality reduction.', 'For observations along the diagonal direction, the first principal component follows that diagonal. Projection onto this direction preserves their variation without requiring both original coordinates.', 'PCA minimizes squared linear reconstruction error for a fixed component count. Feature scaling matters, and high variance does not necessarily imply predictive importance.'], 'Series and Parallel Circuits': ['Equivalent resistance simplifies resistive networks by preserving their terminal voltage and current relationship. Kirchhoff laws provide the underlying conservation principles for circuit analysis.', 'Series connections share current, while parallel branches share voltage. Resistance determines current distribution, and electrical power describes energy transfer within individual circuit elements.', 'Series voltage drops add along a closed path. At parallel junctions, branch currents sum to the total current supplied by the source.', 'Series equivalent resistance is the sum of individual resistances. Parallel equivalent conductance is the sum of branch conductances, following Kirchhoff laws and Ohm law.', 'Two three ohm resistors connected to six volts draw one ampere in series. Their parallel combination draws four amperes from the same ideal source.', 'Equivalent resistance preserves terminal behavior for linear resistors. More complex networks require systematic node or mesh analysis, especially when simple reductions are unavailable.'], 'Photosynthesis': ['Photosynthesis couples light driven electron transport with carbon fixation, converting electromagnetic energy into chemical energy stored within organic compounds produced by photosynthetic organisms.', 'Thylakoid membranes contain photosystems and electron transport proteins. The chloroplast stroma contains enzymes responsible for carbon fixation through the Calvin cycle.', 'During the light reactions, photosystems absorb photons and drive electron transport. Water oxidation releases oxygen, while ATP and NADPH provide the energy and reducing power required for carbon fixation and carbohydrate synthesis.', 'Electron transport establishes a proton gradient across the thylakoid membrane. ATP synthase uses this electrochemical gradient to drive ATP production through chemiosmosis.', 'The Calvin cycle fixes carbon dioxide through Rubisco, reduces carbon intermediates using ATP and NADPH, and regenerates its carbon dioxide acceptor molecule.', 'Photosynthetic efficiency depends on environmental conditions and biochemical limitations. Photorespiration can reduce net carbon fixation, particularly under conditions favoring Rubisco oxygenation activity.'], 'Matrix Multiplication': ['Matrix multiplication represents composition of linear transformations, combining compatible input and output dimensions while preserving the order in which those transformations are applied.', 'An input matrix has rows and columns. Multiplication requires matching inner dimensions, while the outer dimensions determine the shape of the resulting matrix.', 'Each output entry is computed as the dot product of a row from the first matrix and a column from the second matrix. Corresponding elements are multiplied and their products are summed.', 'Matrix multiplication is associative and distributive but generally not commutative. The standard algorithm requires a number of operations proportional to the product of three dimensions.', 'Computing a matrix product requires multiplying corresponding row and column entries and summing those products. Repeating this operation constructs every entry of the result.', 'Matrix products underpin neural networks, coordinate transformations and numerical methods. Sparse structure and optimized algorithms can substantially reduce computational cost for suitable matrices.']}

def engineering_entry(topic, level):
    from .engineering_profiles import lookup
    entry = lookup(topic)

    if not entry or level != "advanced":
        return entry

    title = entry["profile"]["title"]
    spoken = ADVANCED_ENGINEERING.get(title)

    if not spoken:
        return None

    entry["spoken"] = list(spoken)
    return entry
