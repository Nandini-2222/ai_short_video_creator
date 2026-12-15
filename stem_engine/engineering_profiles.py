"""Registered engineering content, independent of specialized renderers."""
from copy import deepcopy
from .topic_normalization import concept_query
PROFILES = {'Convolutional Neural Networks': {'subject': 'Machine Learning',
                                   'aliases': ['cnn',
                                               'convolutional neural network',
                                               'convolutional neural networks',
                                               'convolutional neural networks cnn'],
                                   'profile': {'title': 'Convolutional Neural Networks',
                                               'introduction': 'Convolutional networks learn spatial '
                                                               'features by applying shared filters to local '
                                                               'regions of an input, such as an image.',
                                               'components': ['Input grid',
                                                              'Filter weights',
                                                              'Feature map',
                                                              'Activation'],
                                               'mechanism': 'A filter slides across the input grid. At each '
                                                            'position, corresponding values are multiplied '
                                                            'and summed to produce a feature map entry.',
                                               'model': ['Shared weights',
                                                         'Stride controls movement',
                                                         'Padding controls boundaries'],
                                               'example': ['For a two by two patch containing one, two, '
                                                           'three and four, a filter of ones produces ten by '
                                                           'summing the four products.'],
                                               'summary': ['Convolution extracts local features. Shared '
                                                           'filters reduce parameter count, while deeper '
                                                           'layers can combine simple patterns into more '
                                                           'complex representations.']},
                                   'spoken': ['Convolutional networks learn spatial features by applying '
                                              'shared filters to local regions of an input, such as an '
                                              'image.',
                                              'The main elements are Input grid, Filter weights, Feature map '
                                              'and Activation. These elements define the relationships used '
                                              'in this demonstration.',
                                              'A filter slides across the input grid. At each position, '
                                              'corresponding values are multiplied and summed to produce a '
                                              'feature map entry.',
                                              'A convolution computes a sum of elementwise products between '
                                              'a filter and an input patch. Stride sets the step size, while '
                                              'padding affects output dimensions.',
                                              'For a two by two patch containing one, two, three and four, a '
                                              'filter of ones produces ten by summing the four products.',
                                              'Convolution extracts local features. Shared filters reduce '
                                              'parameter count, while deeper layers can combine simple '
                                              'patterns into more complex representations.']},
 'Forward Propagation': {'subject': 'Machine Learning',
                         'aliases': ['forward propagation',
                                     'forward propagation in neural networks',
                                     'forward pass'],
                         'profile': {'title': 'Forward Propagation',
                                     'introduction': 'Forward propagation computes a prediction by passing '
                                                     'input values through successive neural network layers '
                                                     'using the current weights and biases.',
                                     'components': ['Inputs', 'Weights', 'Biases', 'Activations'],
                                     'mechanism': 'Each layer computes weighted sums and applies an '
                                                  'activation function. Its outputs become inputs to the '
                                                  'next layer until a prediction is produced.',
                                     'model': ['z = Wx + b', 'a = f(z)'],
                                     'example': ['With input two, weight three and bias one, the weighted '
                                                 'sum is seven. A rectified linear activation keeps this '
                                                 'positive value unchanged.'],
                                     'summary': ['Forward propagation produces predictions without updating '
                                                 'parameters. Training uses a loss and a separate backward '
                                                 'pass to calculate gradients.']},
                         'spoken': ['Forward propagation computes a prediction by passing input values '
                                    'through successive neural network layers using the current weights and '
                                    'biases.',
                                    'The main elements are Inputs, Weights, Biases and Activations. These '
                                    'elements define the relationships used in this demonstration.',
                                    'Each layer computes weighted sums and applies an activation function. '
                                    'Its outputs become inputs to the next layer until a prediction is '
                                    'produced.',
                                    'A layer multiplies its input vector by a weight matrix, adds a bias '
                                    'vector, and applies an activation function to the resulting values.',
                                    'With input two, weight three and bias one, the weighted sum is seven. A '
                                    'rectified linear activation keeps this positive value unchanged.',
                                    'Forward propagation produces predictions without updating parameters. '
                                    'Training uses a loss and a separate backward pass to calculate '
                                    'gradients.']},
 'Backpropagation': {'subject': 'Machine Learning',
                     'aliases': ['backpropagation', 'back propagation', 'backpropagation algorithm'],
                     'profile': {'title': 'Backpropagation',
                                 'introduction': 'Backpropagation calculates how a neural network loss '
                                                 'changes with its parameters by applying the chain rule '
                                                 'from output toward input layers.',
                                 'components': ['Loss', 'Local derivatives', 'Chain rule', 'Gradients'],
                                 'mechanism': 'The backward pass combines local derivatives along '
                                              'computational paths. Gradients from multiple paths are added '
                                              'when a parameter influences the loss in several ways.',
                                 'model': ['Chain rule', 'Gradient accumulation', 'Optimizer update'],
                                 'example': ['If a prediction equals twice a weight and loss equals '
                                             'prediction squared, at weight one the loss gradient is eight '
                                             'by the chain rule.'],
                                 'summary': ['Backpropagation computes gradients rather than updating '
                                             'weights itself. An optimizer uses those gradients to adjust '
                                             'parameters and reduce the training objective.']},
                     'spoken': ['Backpropagation calculates how a neural network loss changes with its '
                                'parameters by applying the chain rule from output toward input layers.',
                                'The main elements are Loss, Local derivatives, Chain rule and Gradients. '
                                'These elements define the relationships used in this demonstration.',
                                'The backward pass combines local derivatives along computational paths. '
                                'Gradients from multiple paths are added when a parameter influences the '
                                'loss in several ways.',
                                'The chain rule multiplies derivatives along a computational path. When '
                                'paths meet, their gradient contributions are summed before the optimizer '
                                'uses them.',
                                'If a prediction equals twice a weight and loss equals prediction squared, '
                                'at weight one the loss gradient is eight by the chain rule.',
                                'Backpropagation computes gradients rather than updating weights itself. An '
                                'optimizer uses those gradients to adjust parameters and reduce the training '
                                'objective.']},
 'Logistic Regression': {'subject': 'Machine Learning',
                         'aliases': ['logistic regression', 'logistic regression algorithm'],
                         'profile': {'title': 'Logistic Regression',
                                     'introduction': 'Logistic regression models the probability of a binary '
                                                     'outcome using a sigmoid applied to a linear '
                                                     'combination of input features.',
                                     'components': ['Features', 'Weights', 'Bias', 'Probability'],
                                     'mechanism': 'The model calculates a weighted sum and maps it through '
                                                  'sigmoid. A chosen threshold converts the resulting '
                                                  'probability into a class prediction.',
                                     'model': ['z = w·x + b', 'p = 1/(1 + exp(-z))'],
                                     'example': ['When the weighted sum is zero, sigmoid returns probability '
                                                 'zero point five. A positive weighted sum produces a '
                                                 'probability above one half.'],
                                     'summary': ['Logistic regression estimates class probabilities. Its '
                                                 'decision boundary is linear in the supplied features, and '
                                                 'classification depends on the selected threshold.']},
                         'spoken': ['Logistic regression models the probability of a binary outcome using a '
                                    'sigmoid applied to a linear combination of input features.',
                                    'The main elements are Features, Weights, Bias and Probability. These '
                                    'elements define the relationships used in this demonstration.',
                                    'The model calculates a weighted sum and maps it through sigmoid. A '
                                    'chosen threshold converts the resulting probability into a class '
                                    'prediction.',
                                    'The sigmoid function maps a real valued weighted sum into a probability '
                                    'between zero and one. The bias shifts the decision boundary.',
                                    'When the weighted sum is zero, sigmoid returns probability zero point '
                                    'five. A positive weighted sum produces a probability above one half.',
                                    'Logistic regression estimates class probabilities. Its decision '
                                    'boundary is linear in the supplied features, and classification depends '
                                    'on the selected threshold.']},
 'K Nearest Neighbors': {'subject': 'Machine Learning',
                         'aliases': ['knn',
                                     'k nearest neighbors',
                                     'k nearest neighbours',
                                     'k nearest neighbors algorithm'],
                         'profile': {'title': 'K Nearest Neighbors',
                                     'introduction': 'K nearest neighbors predicts a label by comparing a '
                                                     'new observation with nearby labeled examples using a '
                                                     'selected distance measure.',
                                     'components': ['Labeled points', 'Query point', 'Distance', 'K'],
                                     'mechanism': 'Calculate distances from the query to training examples, '
                                                  'select the nearest K points, and use their labels to vote '
                                                  'for the predicted class.',
                                     'model': ['Euclidean distance', 'Majority vote', 'Feature scaling'],
                                     'example': ['With three nearest neighbors labeled red, red and blue, '
                                                 'majority voting predicts red. The result depends on the '
                                                 'distance metric and selected neighbors.'],
                                     'summary': ['K nearest neighbors stores training examples rather than '
                                                 'fitting a fixed decision equation. Scaling features and '
                                                 'selecting K can substantially affect predictions.']},
                         'spoken': ['K nearest neighbors predicts a label by comparing a new observation '
                                    'with nearby labeled examples using a selected distance measure.',
                                    'The main elements are Labeled points, Query point, Distance and K. '
                                    'These elements define the relationships used in this demonstration.',
                                    'Calculate distances from the query to training examples, select the '
                                    'nearest K points, and use their labels to vote for the predicted class.',
                                    'Euclidean distance measures straight line separation between feature '
                                    'vectors. Majority voting among the nearest examples determines a class, '
                                    'with ties requiring a rule.',
                                    'With three nearest neighbors labeled red, red and blue, majority voting '
                                    'predicts red. The result depends on the distance metric and selected '
                                    'neighbors.',
                                    'K nearest neighbors stores training examples rather than fitting a '
                                    'fixed decision equation. Scaling features and selecting K can '
                                    'substantially affect predictions.']},
 'Decision Tree': {'subject': 'Machine Learning',
                   'aliases': ['decision tree', 'decision trees', 'decision tree algorithm'],
                   'profile': {'title': 'Decision Tree',
                               'introduction': 'A decision tree predicts an outcome by following a sequence '
                                               'of feature based tests from a root node to a leaf.',
                               'components': ['Root', 'Feature test', 'Branches', 'Leaf'],
                               'mechanism': 'Training selects splits that improve a chosen impurity or error '
                                            'criterion. Prediction follows the appropriate branch at each '
                                            'test until reaching a leaf.',
                               'model': ['Gini = 1 − sum(p²)', 'Recursive splitting'],
                               'example': ['A node containing two examples of each of two classes has Gini '
                                           'impurity one half. A pure child node has zero impurity.'],
                               'summary': ['Decision trees provide interpretable rules, but unrestricted '
                                           'growth can overfit training data. Depth limits or pruning can '
                                           'improve generalization.']},
                   'spoken': ['A decision tree predicts an outcome by following a sequence of feature based '
                              'tests from a root node to a leaf.',
                              'The main elements are Root, Feature test, Branches and Leaf. These elements '
                              'define the relationships used in this demonstration.',
                              'Training selects splits that improve a chosen impurity or error criterion. '
                              'Prediction follows the appropriate branch at each test until reaching a leaf.',
                              'Gini impurity equals one minus the sum of squared class proportions. A split '
                              'can be evaluated by the weighted impurity of its children.',
                              'A node containing two examples of each of two classes has Gini impurity one '
                              'half. A pure child node has zero impurity.',
                              'Decision trees provide interpretable rules, but unrestricted growth can '
                              'overfit training data. Depth limits or pruning can improve generalization.']},
 'Support Vector Machine': {'subject': 'Machine Learning',
                            'aliases': ['svm', 'support vector machine', 'support vector machines'],
                            'profile': {'title': 'Support Vector Machine',
                                        'introduction': 'A support vector machine seeks a separating '
                                                        'decision boundary with a large margin between '
                                                        'classes, allowing controlled violations in the soft '
                                                        'margin formulation.',
                                        'components': ['Feature vectors',
                                                       'Hyperplane',
                                                       'Margin',
                                                       'Support vectors'],
                                        'mechanism': 'Training optimizes the boundary and margin subject to '
                                                     'classification constraints. Support vectors are the '
                                                     'influential examples that determine the fitted '
                                                     'decision function.',
                                        'model': ['w·x + b = 0', 'Margin width = 2/||w||'],
                                        'example': ['For points at negative two and positive two on a line, '
                                                    'a boundary at zero separates the classes with equal '
                                                    'distance to both points.'],
                                        'summary': ['Support vector machines can use kernels for nonlinear '
                                                    'boundaries. Regularization controls the tradeoff '
                                                    'between margin size and violations of training '
                                                    'constraints.']},
                            'spoken': ['A support vector machine seeks a separating decision boundary with a '
                                       'large margin between classes, allowing controlled violations in the '
                                       'soft margin formulation.',
                                       'The main elements are Feature vectors, Hyperplane, Margin and '
                                       'Support vectors. These elements define the relationships used in '
                                       'this demonstration.',
                                       'Training optimizes the boundary and margin subject to classification '
                                       'constraints. Support vectors are the influential examples that '
                                       'determine the fitted decision function.',
                                       'The separating hyperplane is defined by a weight vector and bias. '
                                       'Under canonical scaling, margin width equals two divided by the '
                                       'weight vector norm.',
                                       'For points at negative two and positive two on a line, a boundary at '
                                       'zero separates the classes with equal distance to both points.',
                                       'Support vector machines can use kernels for nonlinear boundaries. '
                                       'Regularization controls the tradeoff between margin size and '
                                       'violations of training constraints.']},
 'Recurrent Neural Networks': {'subject': 'Machine Learning',
                               'aliases': ['rnn', 'recurrent neural network', 'recurrent neural networks'],
                               'profile': {'title': 'Recurrent Neural Networks',
                                           'introduction': 'A recurrent neural network processes sequences '
                                                           'by combining the current input with a hidden '
                                                           'state that carries information from earlier time '
                                                           'steps.',
                                           'components': ['Sequence input',
                                                          'Hidden state',
                                                          'Shared weights',
                                                          'Output'],
                                           'mechanism': 'At each time step, the recurrent cell updates its '
                                                        'hidden state using the previous state and current '
                                                        'input. The same parameters are reused across time.',
                                           'model': ['h_t = f(Wx_t + Uh_(t-1) + b)', 'Shared parameters'],
                                           'example': ['In a simplified linear recurrence with initial state '
                                                       'zero, adding inputs two and three gives successive '
                                                       'states two and five. Real recurrent cells can use '
                                                       'nonlinear activation.'],
                                           'summary': ['Recurrent networks represent sequential '
                                                       'dependencies. Basic recurrent models can struggle '
                                                       'with long range dependencies because gradients may '
                                                       'vanish or explode during training.']},
                               'spoken': ['A recurrent neural network processes sequences by combining the '
                                          'current input with a hidden state that carries information from '
                                          'earlier time steps.',
                                          'The main elements are Sequence input, Hidden state, Shared '
                                          'weights and Output. These elements define the relationships used '
                                          'in this demonstration.',
                                          'At each time step, the recurrent cell updates its hidden state '
                                          'using the previous state and current input. The same parameters '
                                          'are reused across time.',
                                          'A recurrent cell combines the current input and previous hidden '
                                          'state using learned matrices and a bias, then applies an '
                                          'activation function.',
                                          'In a simplified linear recurrence with initial state zero, adding '
                                          'inputs two and three gives successive states two and five. Real '
                                          'recurrent cells can use nonlinear activation.',
                                          'Recurrent networks represent sequential dependencies. Basic '
                                          'recurrent models can struggle with long range dependencies '
                                          'because gradients may vanish or explode during training.']},
 'Transformer Architecture': {'subject': 'Machine Learning',
                              'aliases': ['transformer', 'transformer architecture', 'transformer model'],
                              'profile': {'title': 'Transformer Architecture',
                                          'introduction': 'Transformers process token representations using '
                                                          'attention and feedforward layers, enabling each '
                                                          'token to combine information from other relevant '
                                                          'positions in a sequence.',
                                          'components': ['Tokens',
                                                         'Queries and keys',
                                                         'Values',
                                                         'Attention weights'],
                                          'mechanism': 'Attention compares queries with keys to produce '
                                                       'scores, normalizes permitted scores, and combines '
                                                       'value vectors using the resulting weights. '
                                                       'Feedforward layers transform token representations.',
                                          'model': ['Attention = softmax(QKᵀ/√d_k)V', 'Position information'],
                                          'example': ['For two allowed tokens with equal attention scores, '
                                                      'softmax assigns each weight one half. Their value '
                                                      'vectors are then averaged for that query.'],
                                          'summary': ['Transformers use attention to model relationships '
                                                      'between tokens. Position information and attention '
                                                      'masks determine which sequence relationships the '
                                                      'model can represent.']},
                              'spoken': ['Transformers process token representations using attention and '
                                         'feedforward layers, enabling each token to combine information '
                                         'from other relevant positions in a sequence.',
                                         'The main elements are Tokens, Queries and keys, Values and '
                                         'Attention weights. These elements define the relationships used in '
                                         'this demonstration.',
                                         'Attention compares queries with keys to produce scores, normalizes '
                                         'permitted scores, and combines value vectors using the resulting '
                                         'weights. Feedforward layers transform token representations.',
                                         'Scaled dot product attention divides query key scores by the '
                                         'square root of key dimension before softmax normalization and '
                                         'weighted value aggregation.',
                                         'For two allowed tokens with equal attention scores, softmax '
                                         'assigns each weight one half. Their value vectors are then '
                                         'averaged for that query.',
                                         'Transformers use attention to model relationships between tokens. '
                                         'Position information and attention masks determine which sequence '
                                         'relationships the model can represent.']},
 'Binary Search': {'subject': 'Computer Science',
                   'aliases': ['binary search', 'binary search algorithm'],
                   'profile': {'title': 'Binary Search',
                               'introduction': 'Binary search finds a target in a sorted collection by '
                                               'repeatedly reducing the remaining search interval to '
                                               'approximately half its previous size.',
                               'components': ['Sorted array', 'Lower bound', 'Upper bound', 'Middle index'],
                               'mechanism': 'Compare the target with the middle element. Discard the half '
                                            'that cannot contain the target, then repeat until a match or '
                                            'empty interval.',
                               'model': ['Sorted input required', 'O(log n) comparisons'],
                               'example': ['In the sorted list one, three, five, seven, nine, search for '
                                           'seven. Compare five first, discard the lower half, then find '
                                           'seven.'],
                               'summary': ['Binary search requires ordered data and efficient access to '
                                           'middle elements. Its logarithmic comparison count makes it '
                                           'useful for large sorted arrays.']},
                   'spoken': ['Binary search finds a target in a sorted collection by repeatedly reducing '
                              'the remaining search interval to approximately half its previous size.',
                              'The main elements are Sorted array, Lower bound, Upper bound and Middle '
                              'index. These elements define the relationships used in this demonstration.',
                              'Compare the target with the middle element. Discard the half that cannot '
                              'contain the target, then repeat until a match or empty interval.',
                              'The middle index divides the remaining interval into two parts. Repeated '
                              'halving gives logarithmic comparison complexity when the input is sorted.',
                              'In the sorted list one, three, five, seven, nine, search for seven. Compare '
                              'five first, discard the lower half, then find seven.',
                              'Binary search requires ordered data and efficient access to middle elements. '
                              'Its logarithmic comparison count makes it useful for large sorted arrays.']},
 'Series and Parallel Circuits': {'subject': 'Electrical Engineering',
                                  'aliases': ['series and parallel circuits',
                                              'series parallel circuits',
                                              'series and parallel circuit'],
                                  'profile': {'title': 'Series and Parallel Circuits',
                                              'introduction': 'Series and parallel circuits connect '
                                                              'electrical components in different '
                                                              'arrangements, changing equivalent resistance '
                                                              'and how current and voltage are distributed.',
                                              'components': ['Voltage source',
                                                             'Resistors',
                                                             'Series path',
                                                             'Parallel branches'],
                                              'mechanism': 'Series resistors carry the same current. '
                                                           'Parallel resistors share the same voltage across '
                                                           'their terminals, while current divides between '
                                                           'the available branches.',
                                              'model': ['Series: R = R1 + R2', 'Parallel: 1/R = 1/R1 + 1/R2'],
                                              'example': ['Two identical three ohm resistors have a combined resistance of six ohms in series. When connected in parallel, their equivalent resistance becomes one point five ohms.'],
                                              'summary': ['Series resistance adds directly, while parallel '
                                                          'conductances add. These relationships apply to '
                                                          'ideal resistors and help calculate current using '
                                                          'Ohm’s law.']},
                                  'spoken': ['Series and parallel circuits connect electrical components in '
                                             'different arrangements, changing equivalent resistance and how '
                                             'current and voltage are distributed.',
                                             'The main elements are Voltage source, Resistors, Series path '
                                             'and Parallel branches. These elements define the relationships '
                                             'used in this demonstration.',
                                             'Series resistors carry the same current. Parallel resistors '
                                             'share the same voltage across their terminals, while current '
                                             'divides between the available branches.',
                                             'Equivalent series resistance is the sum of resistances. For '
                                             'parallel resistors, the reciprocal of equivalent resistance '
                                             'equals the sum of individual reciprocals.',
                                             'Two identical three ohm resistors have a combined resistance of six ohms in series. When connected in parallel, their equivalent resistance becomes one point five ohms.',
                                             'Series resistance adds directly, while parallel conductances '
                                             'add. These relationships apply to ideal resistors and help '
                                             'calculate current using Ohm’s law.']}}

def lookup(topic):
    q = concept_query(topic)
    # Bare transformer is ambiguous across engineering domains.
    if q == 'transformer':
        return None
    for title, entry in PROFILES.items():
        if q in entry['aliases']:
            return deepcopy(entry)
    return None

# PHASE8E1B
PROFILES.update({'Activation Functions': {'aliases': ['activation functions',
                                      'activation function',
                                      'neural network activation functions'],
                          'profile': {'components': ['Weighted input', 'Sigmoid', 'ReLU', 'Tanh'],
                                      'example': ['For an input of negative two, rectified linear '
                                                  'activation returns zero. For positive two, it '
                                                  'returns two, while sigmoid returns '
                                                  'approximately zero point eight eight.'],
                                      'introduction': 'Activation functions transform weighted '
                                                      'inputs into neuron outputs. Nonlinear '
                                                      'activations allow networks to represent '
                                                      'relationships that a sequence of linear '
                                                      'transformations cannot express.',
                                      'mechanism': 'Apply the selected function to each weighted '
                                                   'input. Sigmoid compresses values into a '
                                                   'bounded range, while rectified linear '
                                                   'activation removes negative values and '
                                                   'preserves positive values.',
                                      'model': ['ReLU = max(0,z)',
                                                'Sigmoid = 1/(1+exp(-z))',
                                                'Tanh ranges from -1 to 1'],
                                      'summary': ['Activation selection affects representation and '
                                                  'gradient flow. Sigmoid and hyperbolic tangent '
                                                  'can saturate, while rectified linear units can '
                                                  'become inactive for persistently negative '
                                                  'inputs.'],
                                      'title': 'Activation Functions'},
                          'spoken': ['Activation functions transform weighted inputs into neuron '
                                     'outputs. Nonlinear activations allow networks to represent '
                                     'relationships that a sequence of linear transformations '
                                     'cannot express.',
                                     'The main elements are Weighted input, Sigmoid, ReLU and '
                                     'Tanh. Together these elements determine how the process '
                                     'operates in this demonstration.',
                                     'Apply the selected function to each weighted input. Sigmoid '
                                     'compresses values into a bounded range, while rectified '
                                     'linear activation removes negative values and preserves '
                                     'positive values.',
                                     'Rectified linear activation is the maximum of zero and the '
                                     'input. Sigmoid uses an exponential expression, while '
                                     'hyperbolic tangent produces values between negative one and '
                                     'one.',
                                     'For an input of negative two, rectified linear activation '
                                     'returns zero. For positive two, it returns two, while '
                                     'sigmoid returns approximately zero point eight eight.',
                                     'Activation selection affects representation and gradient '
                                     'flow. Sigmoid and hyperbolic tangent can saturate, while '
                                     'rectified linear units can become inactive for persistently '
                                     'negative inputs.'],
                          'subject': 'Machine Learning'},
 'Breadth First Search': {'aliases': ['bfs', 'breadth first search', 'breadth first traversal'],
                          'profile': {'components': ['Graph', 'Queue', 'Visited set', 'Neighbors'],
                                      'example': ['If A connects to B and C, and B connects to D, '
                                                  'breadth first search visits A, B, C and D with '
                                                  'that neighbor order.'],
                                      'introduction': 'Breadth first search explores a graph in '
                                                      'layers of increasing distance from a '
                                                      'starting vertex, using a queue to manage '
                                                      'the order of exploration.',
                                      'mechanism': 'Mark the starting vertex visited and enqueue '
                                                   'it. Repeatedly remove the front vertex and '
                                                   'enqueue its unvisited neighbors, marking each '
                                                   'neighbor when it enters the queue.',
                                      'model': ['FIFO queue',
                                                'Mark visited on discovery',
                                                'O(V+E) with adjacency lists'],
                                      'summary': ['Breadth first search finds shortest paths by '
                                                  'edge count in unweighted graphs. The order '
                                                  'among vertices at the same distance depends on '
                                                  'the chosen neighbor ordering.'],
                                      'title': 'Breadth First Search'},
                          'spoken': ['Breadth first search explores a graph in layers of '
                                     'increasing distance from a starting vertex, using a queue to '
                                     'manage the order of exploration.',
                                     'The main elements are Graph, Queue, Visited set and '
                                     'Neighbors. Together these elements determine how the process '
                                     'operates in this demonstration.',
                                     'Mark the starting vertex visited and enqueue it. Repeatedly '
                                     'remove the front vertex and enqueue its unvisited neighbors, '
                                     'marking each neighbor when it enters the queue.',
                                     'A queue maintains discovery order while the visited set '
                                     'prevents repeated exploration. With adjacency lists, the '
                                     'running time is proportional to the vertices and edges '
                                     'examined.',
                                     'If A connects to B and C, and B connects to D, breadth first '
                                     'search visits A, B, C and D with that neighbor order.',
                                     'Breadth first search finds shortest paths by edge count in '
                                     'unweighted graphs. The order among vertices at the same '
                                     'distance depends on the chosen neighbor ordering.'],
                          'subject': 'Computer Science'},
 'Bubble Sort': {'aliases': ['bubble sort', 'bubble sorting'],
                 'profile': {'components': ['Array', 'Adjacent pair', 'Swap', 'Pass'],
                             'example': ['Starting with three, one and two, compare three with one '
                                         'and swap them. Then swap three with two to obtain one, '
                                         'two and three.'],
                             'introduction': 'Bubble sort orders a list by repeatedly comparing '
                                             'adjacent elements and exchanging those that are in '
                                             'the wrong order until the list is sorted.',
                             'mechanism': 'Scan neighboring pairs from left to right and swap '
                                          'inverted pairs. Each complete pass moves a largest '
                                          'remaining element toward its final position in the '
                                          'list.',
                             'model': ['Adjacent comparisons',
                                       'Swap if left > right',
                                       'Worst case O(n²)'],
                             'summary': ['Bubble sort is simple and can be stable when equal '
                                         'elements are not swapped. Its quadratic worst case '
                                         'running time makes it inefficient for large lists.'],
                             'title': 'Bubble Sort'},
                 'spoken': ['Bubble sort orders a list by repeatedly comparing adjacent elements '
                            'and exchanging those that are in the wrong order until the list is '
                            'sorted.',
                            'The main elements are Array, Adjacent pair, Swap and Pass. Together '
                            'these elements determine how the process operates in this '
                            'demonstration.',
                            'Scan neighboring pairs from left to right and swap inverted pairs. '
                            'Each complete pass moves a largest remaining element toward its final '
                            'position in the list.',
                            'The algorithm compares adjacent elements and swaps only inverted '
                            'pairs. Repeated passes require a quadratic number of comparisons in '
                            'the worst case for an array.',
                            'Starting with three, one and two, compare three with one and swap '
                            'them. Then swap three with two to obtain one, two and three.',
                            'Bubble sort is simple and can be stable when equal elements are not '
                            'swapped. Its quadratic worst case running time makes it inefficient '
                            'for large lists.'],
                 'subject': 'Computer Science'},
 'Confusion Matrix': {'aliases': ['confusion matrix', 'classification confusion matrix'],
                      'profile': {'components': ['True positive',
                                                 'False positive',
                                                 'True negative',
                                                 'False negative'],
                                  'example': ['Suppose eight positive predictions are correct and '
                                              'two are incorrect. Precision is eight divided by '
                                              'ten, or eighty percent, for this set of positive '
                                              'predictions.'],
                                  'introduction': 'A confusion matrix compares predicted classes '
                                                  'with actual classes. Its counts reveal '
                                                  'different types of classification errors that '
                                                  'overall accuracy alone may conceal.',
                                  'mechanism': 'Compare each prediction with its actual label and '
                                               'increment the corresponding cell. Use the '
                                               'resulting counts to calculate metrics that reflect '
                                               'different aspects of classification performance.',
                                  'model': ['Precision = TP/(TP+FP)',
                                            'Recall = TP/(TP+FN)',
                                            'Accuracy = (TP+TN)/total'],
                                  'summary': ['Precision measures correctness among positive '
                                              'predictions, while recall measures coverage of '
                                              'actual positives. Choose metrics according to the '
                                              'consequences of different errors and class '
                                              'imbalance.'],
                                  'title': 'Confusion Matrix'},
                      'spoken': ['A confusion matrix compares predicted classes with actual '
                                 'classes. Its counts reveal different types of classification '
                                 'errors that overall accuracy alone may conceal.',
                                 'The main elements are True positive, False positive, True '
                                 'negative and False negative. Together these elements determine '
                                 'how the process operates in this demonstration.',
                                 'Compare each prediction with its actual label and increment the '
                                 'corresponding cell. Use the resulting counts to calculate '
                                 'metrics that reflect different aspects of classification '
                                 'performance.',
                                 'Precision divides true positives by all predicted positives. '
                                 'Recall divides true positives by all actual positives, and '
                                 'accuracy divides correct predictions by the total number of '
                                 'observations.',
                                 'Suppose eight positive predictions are correct and two are '
                                 'incorrect. Precision is eight divided by ten, or eighty percent, '
                                 'for this set of positive predictions.',
                                 'Precision measures correctness among positive predictions, while '
                                 'recall measures coverage of actual positives. Choose metrics '
                                 'according to the consequences of different errors and class '
                                 'imbalance.'],
                      'subject': 'Machine Learning'},
 'Depth First Search': {'aliases': ['dfs', 'depth first search', 'depth first traversal'],
                        'profile': {'components': ['Graph', 'Stack', 'Visited set', 'Neighbors'],
                                    'example': ['If A connects to B and C, and B connects to D, '
                                                'depth first search can visit A, B, D and C in '
                                                'that order.'],
                                    'introduction': 'Depth first search explores a graph by '
                                                    'following an unvisited branch as far as '
                                                    'possible before returning to investigate '
                                                    'other branches from earlier vertices.',
                                    'mechanism': 'Mark a vertex visited and explore an unvisited '
                                                 'neighbor recursively, or use an explicit stack. '
                                                 'Backtrack when no unvisited neighbors remain and '
                                                 'continue until exploration finishes.',
                                    'model': ['Stack or recursion',
                                              'Visited set',
                                              'O(V+E) with adjacency lists'],
                                    'summary': ['Depth first search supports connectivity and '
                                                'cycle detection algorithms. Its traversal order '
                                                'depends on neighbor ordering, and it does not '
                                                'generally guarantee shortest paths in graphs.'],
                                    'title': 'Depth First Search'},
                        'spoken': ['Depth first search explores a graph by following an unvisited '
                                   'branch as far as possible before returning to investigate '
                                   'other branches from earlier vertices.',
                                   'The main elements are Graph, Stack, Visited set and Neighbors. '
                                   'Together these elements determine how the process operates in '
                                   'this demonstration.',
                                   'Mark a vertex visited and explore an unvisited neighbor '
                                   'recursively, or use an explicit stack. Backtrack when no '
                                   'unvisited neighbors remain and continue until exploration '
                                   'finishes.',
                                   'A stack records unfinished exploration paths. The visited set '
                                   'prevents revisiting vertices, and adjacency lists allow '
                                   'traversal time proportional to the vertices and edges '
                                   'examined.',
                                   'If A connects to B and C, and B connects to D, depth first '
                                   'search can visit A, B, D and C in that order.',
                                   'Depth first search supports connectivity and cycle detection '
                                   'algorithms. Its traversal order depends on neighbor ordering, '
                                   'and it does not generally guarantee shortest paths in graphs.'],
                        'subject': 'Computer Science'},
 'Logic Gates': {'aliases': ['logic gates', 'digital logic gates', 'boolean logic gates'],
                 'profile': {'components': ['Binary inputs',
                                            'Boolean operation',
                                            'Output',
                                            'Truth table'],
                             'example': ['With inputs one and zero, AND produces zero, OR produces '
                                         'one, and exclusive OR produces one because exactly one '
                                         'of the two inputs is true.'],
                             'introduction': 'Logic gates implement Boolean operations on binary '
                                             'inputs to produce binary outputs. They are basic '
                                             'building blocks of digital circuits and many '
                                             'computing systems.',
                             'mechanism': 'Evaluate the Boolean rule for each possible input '
                                          'combination. An AND gate requires both inputs to be '
                                          'one, whereas an OR gate requires at least one.',
                             'model': ['AND: both inputs true',
                                       'OR: at least one true',
                                       'NOT: invert input'],
                             'summary': ['Truth tables specify gate behavior for every input '
                                         'combination. Connecting gates creates larger '
                                         'combinational circuits, while storage elements are '
                                         'needed to represent state in sequential circuits.'],
                             'title': 'Logic Gates'},
                 'spoken': ['Logic gates implement Boolean operations on binary inputs to produce '
                            'binary outputs. They are basic building blocks of digital circuits '
                            'and many computing systems.',
                            'The main elements are Binary inputs, Boolean operation, Output and '
                            'Truth table. Together these elements determine how the process '
                            'operates in this demonstration.',
                            'Evaluate the Boolean rule for each possible input combination. An AND '
                            'gate requires both inputs to be one, whereas an OR gate requires at '
                            'least one.',
                            'A truth table lists every possible input combination and its output. '
                            'Exclusive OR returns one when two inputs differ, while NOT reverses a '
                            'single binary input.',
                            'With inputs one and zero, AND produces zero, OR produces one, and '
                            'exclusive OR produces one because exactly one of the two inputs is '
                            'true.',
                            'Truth tables specify gate behavior for every input combination. '
                            'Connecting gates creates larger combinational circuits, while storage '
                            'elements are needed to represent state in sequential circuits.'],
                 'subject': 'Electrical Engineering'},
 'Long Short Term Memory': {'aliases': ['lstm', 'long short term memory', 'lstm networks'],
                            'profile': {'components': ['Forget gate',
                                                       'Input gate',
                                                       'Cell state',
                                                       'Output gate'],
                                        'example': ['If the previous cell state is two, the forget '
                                                    'gate is one half and the candidate '
                                                    'contribution is zero, the updated cell state '
                                                    'becomes one.'],
                                        'introduction': 'Long short term memory is a recurrent '
                                                        'neural architecture that uses gates and a '
                                                        'cell state to control information '
                                                        'retention across successive sequence '
                                                        'positions.',
                                        'mechanism': 'The forget gate scales the previous cell '
                                                     'state, the input gate controls new candidate '
                                                     'information, and the output gate controls '
                                                     'exposure of the updated cell state.',
                                        'model': ['Cell = forget × previous + input × candidate',
                                                  'Hidden = output × tanh(cell)'],
                                        'summary': ['Gated cell updates help preserve information '
                                                    'over longer sequences. The gates are learned '
                                                    'during training, and their values depend on '
                                                    'the current input and previous hidden state.'],
                                        'title': 'Long Short Term Memory'},
                            'spoken': ['Long short term memory is a recurrent neural architecture '
                                       'that uses gates and a cell state to control information '
                                       'retention across successive sequence positions.',
                                       'The main elements are Forget gate, Input gate, Cell state '
                                       'and Output gate. Together these elements determine how the '
                                       'process operates in this demonstration.',
                                       'The forget gate scales the previous cell state, the input '
                                       'gate controls new candidate information, and the output '
                                       'gate controls exposure of the updated cell state.',
                                       'The updated cell combines retained memory with gated '
                                       'candidate information. The hidden state is the output gate '
                                       'multiplied by the hyperbolic tangent of the cell state.',
                                       'If the previous cell state is two, the forget gate is one '
                                       'half and the candidate contribution is zero, the updated '
                                       'cell state becomes one.',
                                       'Gated cell updates help preserve information over longer '
                                       'sequences. The gates are learned during training, and '
                                       'their values depend on the current input and previous '
                                       'hidden state.'],
                            'subject': 'Machine Learning'},
 'Pooling': {'aliases': ['pooling', 'pooling in cnn', 'max pooling', 'pooling layers'],
             'profile': {'components': ['Feature map', 'Window', 'Stride', 'Output map'],
                         'example': ['For a window containing one, two, three and four, max '
                                     'pooling returns four. Average pooling returns two point five '
                                     'from the same four entries.'],
                         'introduction': 'Pooling summarizes local regions of a feature map, often '
                                         'reducing its spatial dimensions while retaining selected '
                                         'information for later layers of a convolutional network.',
                         'mechanism': 'Move a pooling window across the feature map. Max pooling '
                                      'selects the largest value in each window, whereas average '
                                      'pooling calculates the mean of its entries.',
                         'model': ['Maximum or mean', 'Window size', 'Stride'],
                         'summary': ['Pooling can reduce computation and spatial resolution. The '
                                     'choice of window and stride affects which details remain '
                                     'available to later layers in the network.'],
                         'title': 'Pooling'},
             'spoken': ['Pooling summarizes local regions of a feature map, often reducing its '
                        'spatial dimensions while retaining selected information for later layers '
                        'of a convolutional network.',
                        'The main elements are Feature map, Window, Stride and Output map. '
                        'Together these elements determine how the process operates in this '
                        'demonstration.',
                        'Move a pooling window across the feature map. Max pooling selects the '
                        'largest value in each window, whereas average pooling calculates the mean '
                        'of its entries.',
                        'The window size determines how many entries are summarized. Stride '
                        'determines the distance between successive windows and therefore '
                        'influences the spatial dimensions of the output.',
                        'For a window containing one, two, three and four, max pooling returns '
                        'four. Average pooling returns two point five from the same four entries.',
                        'Pooling can reduce computation and spatial resolution. The choice of '
                        'window and stride affects which details remain available to later layers '
                        'in the network.'],
             'subject': 'Machine Learning'},
 'Principal Component Analysis': {'aliases': ['pca', 'principal component analysis'],
                                  'profile': {'components': ['Centered data',
                                                             'Covariance matrix',
                                                             'Eigenvectors',
                                                             'Projection'],
                                              'example': ['For observations one comma one, two '
                                                          'comma two, and three comma three, the '
                                                          'first principal direction follows the '
                                                          'diagonal and captures all nonzero '
                                                          'variance.'],
                                              'introduction': 'Principal component analysis '
                                                              'reduces the number of features by '
                                                              'projecting centered observations '
                                                              'onto orthogonal directions that '
                                                              'capture the greatest variance in '
                                                              'the data.',
                                              'mechanism': 'Center the observations, calculate '
                                                           'their covariance matrix, and find its '
                                                           'eigenvectors. Rank the directions by '
                                                           'eigenvalue and project the data onto '
                                                           'the selected directions.',
                                              'model': ['Center each feature',
                                                        'Covariance eigenvectors',
                                                        'Largest eigenvalues first'],
                                              'summary': ['Principal component analysis preserves '
                                                          'directions of high variance, not '
                                                          'necessarily predictive information. '
                                                          'Feature scaling matters when variables '
                                                          'have different units or substantially '
                                                          'different ranges.'],
                                              'title': 'Principal Component Analysis'},
                                  'spoken': ['Principal component analysis reduces the number of '
                                             'features by projecting centered observations onto '
                                             'orthogonal directions that capture the greatest '
                                             'variance in the data.',
                                             'The main elements are Centered data, Covariance '
                                             'matrix, Eigenvectors and Projection. Together these '
                                             'elements determine how the process operates in this '
                                             'demonstration.',
                                             'Center the observations, calculate their covariance '
                                             'matrix, and find its eigenvectors. Rank the '
                                             'directions by eigenvalue and project the data onto '
                                             'the selected directions.',
                                             'The covariance matrix describes how features vary '
                                             'together. Its orthogonal eigenvectors define '
                                             'projection directions, and their eigenvalues '
                                             'quantify variance along each corresponding '
                                             'direction.',
                                             'For observations one comma one, two comma two, and '
                                             'three comma three, the first principal direction '
                                             'follows the diagonal and captures all nonzero '
                                             'variance.',
                                             'Principal component analysis preserves directions of '
                                             'high variance, not necessarily predictive '
                                             'information. Feature scaling matters when variables '
                                             'have different units or substantially different '
                                             'ranges.'],
                                  'subject': 'Machine Learning'},
 'Queue': {'aliases': ['queue', 'queue data structure'],
           'profile': {'components': ['Front', 'Rear', 'Enqueue', 'Dequeue'],
                       'example': ['Enqueue ten, twenty and thirty in that order. The first '
                                   'dequeue returns ten, leaving twenty at the front and thirty at '
                                   'the rear of the queue.'],
                       'introduction': 'A queue stores elements in arrival order so that the '
                                       'earliest inserted element is removed first, a rule called '
                                       'first in first out ordering.',
                       'mechanism': 'Enqueue adds an element at the rear of the queue. Dequeue '
                                    'removes an element from the front, and an empty queue '
                                    'requires explicit underflow handling.',
                       'model': ['Enqueue at rear', 'Dequeue at front', 'FIFO'],
                       'summary': ['Queues model waiting tasks and support breadth first '
                                   'traversal. Efficient implementations avoid shifting every '
                                   'remaining element whenever the front element is removed from '
                                   'the queue.'],
                       'title': 'Queue'},
           'spoken': ['A queue stores elements in arrival order so that the earliest inserted '
                      'element is removed first, a rule called first in first out ordering.',
                      'The main elements are Front, Rear, Enqueue and Dequeue. Together these '
                      'elements determine how the process operates in this demonstration.',
                      'Enqueue adds an element at the rear of the queue. Dequeue removes an '
                      'element from the front, and an empty queue requires explicit underflow '
                      'handling.',
                      'First in first out means the oldest element leaves first. Insertion and '
                      'removal occur at opposite ends, called the rear and front of the queue.',
                      'Enqueue ten, twenty and thirty in that order. The first dequeue returns '
                      'ten, leaving twenty at the front and thirty at the rear of the queue.',
                      'Queues model waiting tasks and support breadth first traversal. Efficient '
                      'implementations avoid shifting every remaining element whenever the front '
                      'element is removed from the queue.'],
           'subject': 'Computer Science'},
 'Stack': {'aliases': ['stack', 'stack data structure'],
           'profile': {'components': ['Top', 'Push', 'Pop', 'Last in first out'],
                       'example': ['Push ten, then twenty, then thirty onto an empty stack. The '
                                   'first pop returns thirty, leaving twenty at the top and ten '
                                   'below it.'],
                       'introduction': 'A stack stores elements so that the most recently inserted '
                                       'element is the first one removed, a rule called last in '
                                       'first out ordering.',
                       'mechanism': 'Push adds an element at the top of the stack. Pop removes the '
                                    'current top element, and attempting to pop an empty stack '
                                    'requires underflow handling.',
                       'model': ['Push at top', 'Pop at top', 'LIFO'],
                       'summary': ['Stacks support nested operations such as function calls and '
                                   'undo histories. Their restricted access order makes insertion '
                                   'and removal straightforward when implemented with suitable '
                                   'storage.'],
                       'title': 'Stack'},
           'spoken': ['A stack stores elements so that the most recently inserted element is the '
                      'first one removed, a rule called last in first out ordering.',
                      'The main elements are Top, Push, Pop and Last in first out. Together these '
                      'elements determine how the process operates in this demonstration.',
                      'Push adds an element at the top of the stack. Pop removes the current top '
                      'element, and attempting to pop an empty stack requires underflow handling.',
                      'Last in first out means the newest element leaves first. Both insertion and '
                      'removal operate at the same end, called the top of the stack.',
                      'Push ten, then twenty, then thirty onto an empty stack. The first pop '
                      'returns thirty, leaving twenty at the top and ten below it.',
                      'Stacks support nested operations such as function calls and undo histories. '
                      'Their restricted access order makes insertion and removal straightforward '
                      'when implemented with suitable storage.'],
           'subject': 'Computer Science'}})

# PHASE8E2
PROFILES.update({'Capacitor Charging': {'aliases': ['capacitor charging', 'rc charging'],
                        'profile': {'components': ['Voltage source',
                                                   'Resistor',
                                                   'Capacitor',
                                                   'Time constant'],
                                    'example': ['For a ten volt supply, a '
                                                'capacitor initially at zero '
                                                'volts reaches approximately '
                                                'six point three two volts '
                                                'after one time constant in an '
                                                'ideal resistor capacitor '
                                                'circuit.'],
                                    'introduction': 'A capacitor charges '
                                                    'through a resistor as '
                                                    'electric charge '
                                                    'accumulates on its '
                                                    'plates. The voltage rises '
                                                    'gradually toward the '
                                                    'supply voltage rather '
                                                    'than changing instantly.',
                                    'mechanism': 'Current initially flows '
                                                 'through the resistor and '
                                                 'charges the capacitor. As '
                                                 'capacitor voltage increases, '
                                                 'the voltage across the '
                                                 'resistor decreases, reducing '
                                                 'the charging current over '
                                                 'time.',
                                    'model': ['V = Vs(1-exp(-t/RC))',
                                              'Time constant = RC'],
                                    'summary': ['Charging follows an '
                                                'exponential curve in an ideal '
                                                'resistor capacitor circuit. '
                                                'Larger resistance or '
                                                'capacitance increases the '
                                                'time constant and slows the '
                                                'approach toward the supply '
                                                'voltage.'],
                                    'title': 'Capacitor Charging'},
                        'spoken': ['A capacitor charges through a resistor as '
                                   'electric charge accumulates on its plates. '
                                   'The voltage rises gradually toward the '
                                   'supply voltage rather than changing '
                                   'instantly.',
                                   'The main elements are Voltage source, '
                                   'Resistor, Capacitor and Time constant. '
                                   'Together these quantities describe the '
                                   'behavior of the ideal physical system.',
                                   'Current initially flows through the '
                                   'resistor and charges the capacitor. As '
                                   'capacitor voltage increases, the voltage '
                                   'across the resistor decreases, reducing '
                                   'the charging current over time.',
                                   'The product of resistance and capacitance '
                                   'defines the time constant. After one time '
                                   'constant the voltage has reached about '
                                   'sixty three percent of its final value.',
                                   'For a ten volt supply, a capacitor '
                                   'initially at zero volts reaches '
                                   'approximately six point three two volts '
                                   'after one time constant in an ideal '
                                   'resistor capacitor circuit.',
                                   'Charging follows an exponential curve in '
                                   'an ideal resistor capacitor circuit. '
                                   'Larger resistance or capacitance increases '
                                   'the time constant and slows the approach '
                                   'toward the supply voltage.'],
                        'subject': 'Electrical Engineering'},
 'Capacitor Discharging': {'aliases': ['capacitor discharging',
                                       'rc discharging'],
                           'profile': {'components': ['Charged capacitor',
                                                      'Resistor',
                                                      'Voltage',
                                                      'Time constant'],
                                       'example': ['A capacitor initially '
                                                   'charged to ten volts falls '
                                                   'to approximately three '
                                                   'point six eight volts '
                                                   'after one time constant '
                                                   'when discharged through a '
                                                   'resistor.'],
                                       'introduction': 'A charged capacitor '
                                                       'releases stored '
                                                       'electrical energy when '
                                                       'connected across a '
                                                       'resistor. Its voltage '
                                                       'decreases gradually as '
                                                       'current flows through '
                                                       'the discharge path.',
                                       'mechanism': 'The capacitor drives '
                                                    'current through the '
                                                    'resistor. As stored '
                                                    'charge decreases, the '
                                                    'capacitor voltage and '
                                                    'current magnitude '
                                                    'decrease together, '
                                                    'producing an exponential '
                                                    'decay in the ideal '
                                                    'circuit.',
                                       'model': ['V = V0 exp(-t/RC)',
                                                 'Time constant = RC'],
                                       'summary': ['The resistance and '
                                                   'capacitance determine how '
                                                   'quickly stored charge '
                                                   'decreases. The ideal '
                                                   'exponential model assumes '
                                                   'constant component values '
                                                   'and no additional external '
                                                   'voltage source.'],
                                       'title': 'Capacitor Discharging'},
                           'spoken': ['A charged capacitor releases stored '
                                      'electrical energy when connected across '
                                      'a resistor. Its voltage decreases '
                                      'gradually as current flows through the '
                                      'discharge path.',
                                      'The main elements are Charged '
                                      'capacitor, Resistor, Voltage and Time '
                                      'constant. Together these quantities '
                                      'describe the behavior of the ideal '
                                      'physical system.',
                                      'The capacitor drives current through '
                                      'the resistor. As stored charge '
                                      'decreases, the capacitor voltage and '
                                      'current magnitude decrease together, '
                                      'producing an exponential decay in the '
                                      'ideal circuit.',
                                      'The time constant equals resistance '
                                      'multiplied by capacitance. After each '
                                      'time constant the remaining voltage is '
                                      'multiplied by approximately zero point '
                                      'three seven.',
                                      'A capacitor initially charged to ten '
                                      'volts falls to approximately three '
                                      'point six eight volts after one time '
                                      'constant when discharged through a '
                                      'resistor.',
                                      'The resistance and capacitance '
                                      'determine how quickly stored charge '
                                      'decreases. The ideal exponential model '
                                      'assumes constant component values and '
                                      'no additional external voltage source.'],
                           'subject': 'Electrical Engineering'},
 'Levers': {'aliases': ['lever', 'levers', 'lever mechanism'],
            'profile': {'components': ['Fulcrum',
                                       'Effort',
                                       'Load',
                                       'Moment arms'],
                        'example': ['A load of twenty newtons one metre from '
                                    'the fulcrum balances an effort of ten '
                                    'newtons two metres from the fulcrum when '
                                    'their moments oppose.'],
                        'introduction': 'A lever is a rigid member that '
                                        'rotates about a fulcrum. Its geometry '
                                        'allows an applied effort to balance '
                                        'or move a load through rotational '
                                        'moments.',
                        'mechanism': 'Compare the moments of the effort and '
                                     'load about the fulcrum. Moving the '
                                     'effort farther from the pivot reduces '
                                     'the force needed to balance a given '
                                     'load.',
                        'model': ['Effort × effort arm = load × load arm'],
                        'summary': ['Ideal levers trade force against '
                                    'displacement without creating energy. '
                                    'Real mechanisms also experience friction, '
                                    'deformation and the weight of the lever '
                                    'itself.'],
                        'title': 'Levers'},
            'spoken': ['A lever is a rigid member that rotates about a '
                       'fulcrum. Its geometry allows an applied effort to '
                       'balance or move a load through rotational moments.',
                       'The main elements are Fulcrum, Effort, Load and Moment '
                       'arms. Together these quantities describe the behavior '
                       'of the ideal physical system.',
                       'Compare the moments of the effort and load about the '
                       'fulcrum. Moving the effort farther from the pivot '
                       'reduces the force needed to balance a given load.',
                       'For static equilibrium the clockwise and anticlockwise '
                       'moments must balance. The ideal force advantage is the '
                       'effort arm divided by the load arm.',
                       'A load of twenty newtons one metre from the fulcrum '
                       'balances an effort of ten newtons two metres from the '
                       'fulcrum when their moments oppose.',
                       'Ideal levers trade force against displacement without '
                       'creating energy. Real mechanisms also experience '
                       'friction, deformation and the weight of the lever '
                       'itself.'],
            'subject': 'Mechanical Engineering'},
 'Mechanical Power': {'aliases': ['mechanical power', 'power in mechanics'],
                      'profile': {'components': ['Force',
                                                 'Displacement',
                                                 'Work',
                                                 'Time'],
                                  'example': ['A constant force of ten newtons '
                                              'moves an object four metres '
                                              'along the force direction in '
                                              'two seconds, producing forty '
                                              'joules of work and twenty watts '
                                              'of average power.'],
                                  'introduction': 'Mechanical power measures '
                                                  'the rate at which '
                                                  'mechanical work is '
                                                  'performed. The same amount '
                                                  'of work requires greater '
                                                  'average power when '
                                                  'completed in less time.',
                                  'mechanism': 'A force acting along a '
                                               'displacement performs work. '
                                               'Divide the work by elapsed '
                                               'time to obtain average power, '
                                               'or use force and velocity for '
                                               'instantaneous power.',
                                  'model': ['Work = F × distance for parallel '
                                            'force',
                                            'Average power = work / time'],
                                  'summary': ['Power describes how quickly '
                                              'energy is transferred rather '
                                              'than the total energy '
                                              'transferred. The direction of '
                                              'force relative to motion '
                                              'determines the work performed.'],
                                  'title': 'Mechanical Power'},
                      'spoken': ['Mechanical power measures the rate at which '
                                 'mechanical work is performed. The same '
                                 'amount of work requires greater average '
                                 'power when completed in less time.',
                                 'The main elements are Force, Displacement, '
                                 'Work and Time. Together these quantities '
                                 'describe the behavior of the ideal physical '
                                 'system.',
                                 'A force acting along a displacement performs '
                                 'work. Divide the work by elapsed time to '
                                 'obtain average power, or use force and '
                                 'velocity for instantaneous power.',
                                 'For constant parallel force, work equals '
                                 'force times displacement. Average power '
                                 'divides that work by elapsed time and is '
                                 'measured in watts.',
                                 'A constant force of ten newtons moves an '
                                 'object four metres along the force direction '
                                 'in two seconds, producing forty joules of '
                                 'work and twenty watts of average power.',
                                 'Power describes how quickly energy is '
                                 'transferred rather than the total energy '
                                 'transferred. The direction of force relative '
                                 'to motion determines the work performed.'],
                      'subject': 'Mechanical Engineering'},
 'Pulleys': {'aliases': ['pulley', 'pulleys', 'pulley system'],
             'profile': {'components': ['Rope',
                                        'Pulley',
                                        'Load',
                                        'Supporting segments'],
                         'example': ['An ideal movable pulley supported by two '
                                     'vertical rope segments requires fifty '
                                     'newtons of effort to lift a one hundred '
                                     'newton load at constant speed.'],
                         'introduction': 'A pulley system redirects an applied '
                                         'force and can reduce the effort '
                                         'needed to lift a load. Mechanical '
                                         'advantage depends on the rope '
                                         'segments supporting the moving load.',
                         'mechanism': 'In an ideal system, tension is equal '
                                      'along a continuous massless rope. '
                                      'Supporting segments share the load, so '
                                      'increasing their number reduces the '
                                      'required pulling force.',
                         'model': ['Effort = load / supporting segments'],
                         'summary': ['A pulley trades reduced effort for '
                                     'increased rope travel. Friction and '
                                     'pulley weight reduce the practical '
                                     'advantage compared with the ideal '
                                     'model.'],
                         'title': 'Pulleys'},
             'spoken': ['A pulley system redirects an applied force and can '
                        'reduce the effort needed to lift a load. Mechanical '
                        'advantage depends on the rope segments supporting the '
                        'moving load.',
                        'The main elements are Rope, Pulley, Load and '
                        'Supporting segments. Together these quantities '
                        'describe the behavior of the ideal physical system.',
                        'In an ideal system, tension is equal along a '
                        'continuous massless rope. Supporting segments share '
                        'the load, so increasing their number reduces the '
                        'required pulling force.',
                        'For vertical supporting segments the ideal effort '
                        'equals load divided by their number. Rope travel '
                        'increases by the same factor as the ideal force '
                        'advantage.',
                        'An ideal movable pulley supported by two vertical '
                        'rope segments requires fifty newtons of effort to '
                        'lift a one hundred newton load at constant speed.',
                        'A pulley trades reduced effort for increased rope '
                        'travel. Friction and pulley weight reduce the '
                        'practical advantage compared with the ideal model.'],
             'subject': 'Mechanical Engineering'},
 'Torque': {'aliases': ['torque', 'moment of force'],
            'profile': {'components': ['Pivot',
                                       'Force',
                                       'Moment arm',
                                       'Rotation'],
                        'example': ['A perpendicular force of ten newtons '
                                    'applied two metres from a pivot produces '
                                    'a torque of twenty newton metres about '
                                    'that pivot in the ideal model.'],
                        'introduction': 'Torque describes the turning effect '
                                        'of a force about a pivot. It depends '
                                        'on the force magnitude and the '
                                        'perpendicular distance from its line '
                                        'of action.',
                        'mechanism': 'Apply a force at a distance from the '
                                     'pivot. The perpendicular component '
                                     'produces a turning effect, while a force '
                                     'directed through the pivot produces no '
                                     'torque.',
                        'model': ['Torque = F × r × sin(theta)'],
                        'summary': ['Torque is a rotational quantity with '
                                    'direction determined by the force and '
                                    'moment arm. Increasing the perpendicular '
                                    'distance increases torque for the same '
                                    'applied force.'],
                        'title': 'Torque'},
            'spoken': ['Torque describes the turning effect of a force about a '
                       'pivot. It depends on the force magnitude and the '
                       'perpendicular distance from its line of action.',
                       'The main elements are Pivot, Force, Moment arm and '
                       'Rotation. Together these quantities describe the '
                       'behavior of the ideal physical system.',
                       'Apply a force at a distance from the pivot. The '
                       'perpendicular component produces a turning effect, '
                       'while a force directed through the pivot produces no '
                       'torque.',
                       'The moment equals force multiplied by distance and the '
                       'sine of the angle between them. A perpendicular force '
                       'produces the maximum moment for fixed magnitudes.',
                       'A perpendicular force of ten newtons applied two '
                       'metres from a pivot produces a torque of twenty newton '
                       'metres about that pivot in the ideal model.',
                       'Torque is a rotational quantity with direction '
                       'determined by the force and moment arm. Increasing the '
                       'perpendicular distance increases torque for the same '
                       'applied force.'],
            'subject': 'Mechanical Engineering'}})

# PHASE8E3
PROFILES.update({'Conservation of Energy': {'aliases': ['conservation of energy',
                                        'mechanical energy conservation'],
                            'profile': {'components': ['Mass',
                                                       'Height',
                                                       'Speed',
                                                       'Energy'],
                                        'example': ['A one kilogram object '
                                                    'released from a height of '
                                                    'ten metres has ninety '
                                                    'eight point one joules of '
                                                    'initial gravitational '
                                                    'potential energy using '
                                                    'standard approximate '
                                                    'gravity.'],
                                        'introduction': 'Mechanical energy '
                                                        'combines kinetic and '
                                                        'gravitational '
                                                        'potential energy. In '
                                                        'an ideal system '
                                                        'without dissipative '
                                                        'forces, their sum '
                                                        'stays constant as the '
                                                        'object changes '
                                                        'position.',
                                        'mechanism': 'As an object falls from '
                                                     'rest, its gravitational '
                                                     'potential energy '
                                                     'decreases while its '
                                                     'kinetic energy '
                                                     'increases. Their sum '
                                                     'remains constant when '
                                                     'air resistance is '
                                                     'neglected.',
                                        'model': ['PE = mgh', 'KE = mv²/2'],
                                        'summary': ['Energy changes form '
                                                    'during motion. Mechanical '
                                                    'energy remains constant '
                                                    'only when nonconservative '
                                                    'work is absent, while '
                                                    'total energy is conserved '
                                                    'in an isolated system.'],
                                        'title': 'Conservation of Energy'},
                            'spoken': ['Mechanical energy combines kinetic and '
                                       'gravitational potential energy. In an '
                                       'ideal system without dissipative '
                                       'forces, their sum stays constant as '
                                       'the object changes position.',
                                       'The main elements are Mass, Height, '
                                       'Speed and Energy. These quantities '
                                       'help describe the mathematical '
                                       'relationships and interpret the '
                                       'results of the model.',
                                       'As an object falls from rest, its '
                                       'gravitational potential energy '
                                       'decreases while its kinetic energy '
                                       'increases. Their sum remains constant '
                                       'when air resistance is neglected.',
                                       'Gravitational potential energy equals '
                                       'mass times gravity times height. '
                                       'Kinetic energy equals half the mass '
                                       'times speed squared, and their sum '
                                       'stays fixed in ideal free fall.',
                                       'A one kilogram object released from a '
                                       'height of ten metres has ninety eight '
                                       'point one joules of initial '
                                       'gravitational potential energy using '
                                       'standard approximate gravity.',
                                       'Energy changes form during motion. '
                                       'Mechanical energy remains constant '
                                       'only when nonconservative work is '
                                       'absent, while total energy is '
                                       'conserved in an isolated system.'],
                            'subject': 'Physics'},
 'Derivatives': {'aliases': ['derivative', 'derivatives', 'differentiation'],
                 'profile': {'components': ['Function',
                                            'Secant',
                                            'Tangent',
                                            'Slope'],
                             'example': ['For the function x squared at x '
                                         'equal to one, the tangent slope '
                                         'equals two. Secant slopes approach '
                                         'this value as the interval becomes '
                                         'smaller.'],
                             'introduction': 'A derivative measures the '
                                             'instantaneous rate of change of '
                                             'a function. Geometrically it '
                                             'gives the tangent slope at a '
                                             'point where the function is '
                                             'differentiable.',
                             'mechanism': 'Choose two nearby points on the '
                                          'curve and calculate the secant '
                                          'slope. As the second point '
                                          'approaches the first, the slope '
                                          'approaches the derivative.',
                             'model': ['f prime = limit of difference quotient',
                                       'For x²: derivative = 2x'],
                             'summary': ['Derivatives describe local rates of '
                                         'change. The limiting slope exists at '
                                         'differentiable points and is useful '
                                         'in motion, optimization and many '
                                         'other scientific applications.'],
                             'title': 'Derivatives'},
                 'spoken': ['A derivative measures the instantaneous rate of '
                            'change of a function. Geometrically it gives the '
                            'tangent slope at a point where the function is '
                            'differentiable.',
                            'The main elements are Function, Secant, Tangent '
                            'and Slope. These quantities help describe the '
                            'mathematical relationships and interpret the '
                            'results of the model.',
                            'Choose two nearby points on the curve and '
                            'calculate the secant slope. As the second point '
                            'approaches the first, the slope approaches the '
                            'derivative.',
                            'The difference quotient divides the change in '
                            'function value by the change in input. Its limit '
                            'as the input interval approaches zero defines the '
                            'derivative.',
                            'For the function x squared at x equal to one, the '
                            'tangent slope equals two. Secant slopes approach '
                            'this value as the interval becomes smaller.',
                            'Derivatives describe local rates of change. The '
                            'limiting slope exists at differentiable points '
                            'and is useful in motion, optimization and many '
                            'other scientific applications.'],
                 'subject': 'Mathematics'},
 'Matrix Multiplication': {'aliases': ['matrix multiplication',
                                       'multiply matrices'],
                           'profile': {'components': ['Rows',
                                                      'Columns',
                                                      'Products',
                                                      'Output matrix'],
                                       'example': ['Multiplying the row '
                                                   'containing one and two by '
                                                   'the column containing '
                                                   'three and four gives '
                                                   'eleven, because the two '
                                                   'products are three and '
                                                   'eight.'],
                                       'introduction': 'Matrix multiplication '
                                                       'combines rows of the '
                                                       'first matrix with '
                                                       'columns of the second '
                                                       'matrix. The inner '
                                                       'dimensions must agree '
                                                       'for the operation to '
                                                       'be defined.',
                                       'mechanism': 'Select a row and a '
                                                    'column, multiply '
                                                    'corresponding entries and '
                                                    'add their products. '
                                                    'Repeat this calculation '
                                                    'for each position in the '
                                                    'resulting output matrix.',
                                       'model': ['Cij = sum over k of Aik Bkj'],
                                       'summary': ['Matrix multiplication is '
                                                   'generally not commutative. '
                                                   'The output dimensions '
                                                   'follow the first matrix '
                                                   'row count and the second '
                                                   'matrix column count when '
                                                   'their inner dimensions '
                                                   'agree.'],
                                       'title': 'Matrix Multiplication'},
                           'spoken': ['Matrix multiplication combines rows of '
                                      'the first matrix with columns of the '
                                      'second matrix. The inner dimensions '
                                      'must agree for the operation to be '
                                      'defined.',
                                      'The main elements are Rows, Columns, '
                                      'Products and Output matrix. These '
                                      'quantities help describe the '
                                      'mathematical relationships and '
                                      'interpret the results of the model.',
                                      'Select a row and a column, multiply '
                                      'corresponding entries and add their '
                                      'products. Repeat this calculation for '
                                      'each position in the resulting output '
                                      'matrix.',
                                      'Each output entry is the sum of '
                                      'products of matching row and column '
                                      'entries. The number of terms equals the '
                                      'shared inner dimension of the matrices.',
                                      'Multiplying the row containing one and '
                                      'two by the column containing three and '
                                      'four gives eleven, because the two '
                                      'products are three and eight.',
                                      'Matrix multiplication is generally not '
                                      'commutative. The output dimensions '
                                      'follow the first matrix row count and '
                                      'the second matrix column count when '
                                      'their inner dimensions agree.'],
                           'subject': 'Mathematics'},
 'Refraction': {'aliases': ['refraction', 'light refraction', 'snell law'],
                'profile': {'components': ['Incident ray',
                                           'Normal',
                                           'Refracted ray',
                                           'Refractive index'],
                            'example': ['Light entering glass of refractive '
                                        'index one point five from air at '
                                        'thirty degrees refracts at '
                                        'approximately nineteen point five '
                                        'degrees relative to the normal.'],
                            'introduction': 'Refraction occurs when light '
                                            'changes speed across a boundary '
                                            'between transparent materials. '
                                            'The direction generally changes '
                                            'unless the light enters '
                                            'perpendicular to the boundary.',
                            'mechanism': 'The incident and refracted angles '
                                         'are measured from the normal. Light '
                                         'entering a medium with a higher '
                                         'refractive index bends toward the '
                                         'normal.',
                            'model': ['n1 sin(theta1) = n2 sin(theta2)'],
                            'summary': ['Snell law relates angles to '
                                        'refractive indices. The direction of '
                                        'bending depends on which medium has '
                                        'the higher index and on the incident '
                                        'angle.'],
                            'title': 'Refraction'},
                'spoken': ['Refraction occurs when light changes speed across '
                           'a boundary between transparent materials. The '
                           'direction generally changes unless the light '
                           'enters perpendicular to the boundary.',
                           'The main elements are Incident ray, Normal, '
                           'Refracted ray and Refractive index. These '
                           'quantities help describe the mathematical '
                           'relationships and interpret the results of the '
                           'model.',
                           'The incident and refracted angles are measured '
                           'from the normal. Light entering a medium with a '
                           'higher refractive index bends toward the normal.',
                           'Multiply each refractive index by the sine of its '
                           'corresponding angle. Snell law equates these '
                           'products for light crossing a stationary boundary '
                           'between transparent media.',
                           'Light entering glass of refractive index one point '
                           'five from air at thirty degrees refracts at '
                           'approximately nineteen point five degrees relative '
                           'to the normal.',
                           'Snell law relates angles to refractive indices. '
                           'The direction of bending depends on which medium '
                           'has the higher index and on the incident angle.'],
                'subject': 'Physics'},
 'Vector Addition': {'aliases': ['vector addition', 'adding vectors'],
                     'profile': {'components': ['Vector',
                                                'Magnitude',
                                                'Direction',
                                                'Resultant'],
                                 'example': ['A vector pointing three units '
                                             'horizontally and another '
                                             'pointing four units vertically '
                                             'produce a resultant of magnitude '
                                             'five units by the Pythagorean '
                                             'theorem.'],
                                 'introduction': 'Vectors represent quantities '
                                                 'with magnitude and '
                                                 'direction. Adding vectors '
                                                 'combines their components to '
                                                 'produce a resultant that '
                                                 'describes their total effect '
                                                 'in the chosen coordinate '
                                                 'system.',
                                 'mechanism': 'Place the tail of the second '
                                              'vector at the head of the first '
                                              'vector. The resultant connects '
                                              'the original starting point to '
                                              'the final endpoint.',
                                 'model': ['R = A + B', 'Rx = Ax + Bx'],
                                 'summary': ['Vector addition combines '
                                             'corresponding components and '
                                             'preserves direction information. '
                                             'The head to tail construction '
                                             'provides a geometric '
                                             'interpretation of the same '
                                             'component wise calculation.'],
                                 'title': 'Vector Addition'},
                     'spoken': ['Vectors represent quantities with magnitude '
                                'and direction. Adding vectors combines their '
                                'components to produce a resultant that '
                                'describes their total effect in the chosen '
                                'coordinate system.',
                                'The main elements are Vector, Magnitude, '
                                'Direction and Resultant. These quantities '
                                'help describe the mathematical relationships '
                                'and interpret the results of the model.',
                                'Place the tail of the second vector at the '
                                'head of the first vector. The resultant '
                                'connects the original starting point to the '
                                'final endpoint.',
                                'Add horizontal components together and '
                                'vertical components together. The magnitude '
                                'of the resultant is the square root of the '
                                'sum of its squared components.',
                                'A vector pointing three units horizontally '
                                'and another pointing four units vertically '
                                'produce a resultant of magnitude five units '
                                'by the Pythagorean theorem.',
                                'Vector addition combines corresponding '
                                'components and preserves direction '
                                'information. The head to tail construction '
                                'provides a geometric interpretation of the '
                                'same component wise calculation.'],
                     'subject': 'Mathematics'},
 'Wave Propagation': {'aliases': ['wave propagation', 'sinusoidal wave'],
                      'profile': {'components': ['Amplitude',
                                                 'Wavelength',
                                                 'Frequency',
                                                 'Phase'],
                                  'example': ['A sinusoidal wave with '
                                              'wavelength two metres and '
                                              'frequency three hertz travels '
                                              'at six metres per second in a '
                                              'medium where these parameters '
                                              'remain constant.'],
                                  'introduction': 'A travelling wave transfers '
                                                  'energy through '
                                                  'oscillations. In a '
                                                  'sinusoidal model, amplitude '
                                                  'measures displacement while '
                                                  'wavelength measures the '
                                                  'spatial distance between '
                                                  'consecutive peaks.',
                                  'mechanism': 'As time increases, the phase '
                                               'changes and the wave pattern '
                                               'travels along the horizontal '
                                               'direction. Individual medium '
                                               'particles oscillate around '
                                               'their equilibrium positions.',
                                  'model': ['y = A sin(kx - omega t)',
                                            'v = frequency × wavelength'],
                                  'summary': ['Wave speed depends on '
                                              'wavelength and frequency. The '
                                              'travelling pattern transports '
                                              'energy without requiring the '
                                              'medium to move continuously '
                                              'along with the wave.'],
                                  'title': 'Wave Propagation'},
                      'spoken': ['A travelling wave transfers energy through '
                                 'oscillations. In a sinusoidal model, '
                                 'amplitude measures displacement while '
                                 'wavelength measures the spatial distance '
                                 'between consecutive peaks.',
                                 'The main elements are Amplitude, Wavelength, '
                                 'Frequency and Phase. These quantities help '
                                 'describe the mathematical relationships and '
                                 'interpret the results of the model.',
                                 'As time increases, the phase changes and the '
                                 'wave pattern travels along the horizontal '
                                 'direction. Individual medium particles '
                                 'oscillate around their equilibrium '
                                 'positions.',
                                 'Wave number equals two pi divided by '
                                 'wavelength. Angular frequency equals two pi '
                                 'times frequency, and their ratio gives the '
                                 'speed of the travelling wave.',
                                 'A sinusoidal wave with wavelength two metres '
                                 'and frequency three hertz travels at six '
                                 'metres per second in a medium where these '
                                 'parameters remain constant.',
                                 'Wave speed depends on wavelength and '
                                 'frequency. The travelling pattern transports '
                                 'energy without requiring the medium to move '
                                 'continuously along with the wave.'],
                      'subject': 'Physics'}})

# PHASE8E3B
PROFILES.update({'Atomic Structure': {'aliases': ['atomic structure', 'structure of atom'],
                      'profile': {'components': ['Nucleus',
                                                 'Protons',
                                                 'Neutrons',
                                                 'Electrons'],
                                  'example': ['Carbon twelve contains six '
                                              'protons, six neutrons and six '
                                              'electrons. Its simplified shell '
                                              'representation places two '
                                              'electrons in the first shell '
                                              'and four in the second.'],
                                  'introduction': 'Atoms contain a nucleus '
                                                  'surrounded by electrons. '
                                                  'The nucleus contains '
                                                  'protons and usually '
                                                  'neutrons, while electrons '
                                                  'occupy quantum states '
                                                  'rather than fixed classical '
                                                  'orbits.',
                                  'mechanism': 'A simplified shell diagram '
                                               'groups electrons by energy '
                                               'level. For neutral carbon, six '
                                               'electrons balance six protons, '
                                               'with two electrons in the '
                                               'first shell.',
                                  'model': ['Z = proton count',
                                            'Neutral atom: electrons = '
                                            'protons'],
                                  'summary': ['Shell diagrams illustrate '
                                              'electron occupancy but do not '
                                              'represent actual electron '
                                              'trajectories. Quantum orbitals '
                                              'describe probability '
                                              'distributions rather than tiny '
                                              'planets moving around a '
                                              'nucleus.'],
                                  'title': 'Atomic Structure'},
                      'spoken': ['Atoms contain a nucleus surrounded by '
                                 'electrons. The nucleus contains protons and '
                                 'usually neutrons, while electrons occupy '
                                 'quantum states rather than fixed classical '
                                 'orbits.',
                                 'The main elements are Nucleus, Protons, '
                                 'Neutrons and Electrons. Each component '
                                 'contributes to the process and helps explain '
                                 'the overall scientific model.',
                                 'A simplified shell diagram groups electrons '
                                 'by energy level. For neutral carbon, six '
                                 'electrons balance six protons, with two '
                                 'electrons in the first shell.',
                                 'The atomic number counts protons in the '
                                 'nucleus. A neutral atom has an equal number '
                                 'of electrons, while isotopes differ in their '
                                 'neutron counts.',
                                 'Carbon twelve contains six protons, six '
                                 'neutrons and six electrons. Its simplified '
                                 'shell representation places two electrons in '
                                 'the first shell and four in the second.',
                                 'Shell diagrams illustrate electron occupancy '
                                 'but do not represent actual electron '
                                 'trajectories. Quantum orbitals describe '
                                 'probability distributions rather than tiny '
                                 'planets moving around a nucleus.'],
                      'subject': 'Chemistry'},
 'Cell Structure': {'aliases': ['cell structure',
                                'animal cell structure',
                                'animal cell'],
                    'profile': {'components': ['Cell membrane',
                                               'Nucleus',
                                               'Mitochondria',
                                               'Ribosomes'],
                                'example': ['A protein producing animal cell '
                                            'uses genetic instructions from '
                                            'DNA, messenger RNA and ribosomes. '
                                            'Energy supplied through '
                                            'metabolism supports the many '
                                            'steps of protein production.'],
                                'introduction': 'An animal cell contains '
                                                'specialized structures that '
                                                'cooperate to maintain life. '
                                                'The cell membrane separates '
                                                'the interior from its '
                                                'surroundings and regulates '
                                                'movement of substances.',
                                'mechanism': 'The nucleus stores most cellular '
                                             'DNA, ribosomes synthesize '
                                             'proteins, and mitochondria '
                                             'generate much of the ATP used by '
                                             'many animal cells through '
                                             'cellular respiration.',
                                'model': ['DNA → RNA → protein'],
                                'summary': ['Animal cells contain cooperating '
                                            'organelles rather than '
                                            'independent miniature organisms. '
                                            'Their structures vary with cell '
                                            'type, and this simplified diagram '
                                            'does not represent every cellular '
                                            'component.'],
                                'title': 'Cell Structure'},
                    'spoken': ['An animal cell contains specialized structures '
                               'that cooperate to maintain life. The cell '
                               'membrane separates the interior from its '
                               'surroundings and regulates movement of '
                               'substances.',
                               'The main elements are Cell membrane, Nucleus, '
                               'Mitochondria and Ribosomes. Each component '
                               'contributes to the process and helps explain '
                               'the overall scientific model.',
                               'The nucleus stores most cellular DNA, '
                               'ribosomes synthesize proteins, and '
                               'mitochondria generate much of the ATP used by '
                               'many animal cells through cellular '
                               'respiration.',
                               'Cellular organization links structures with '
                               'functions. Genetic information guides protein '
                               'production, while energy metabolism supports '
                               'many processes that maintain and regulate the '
                               'living cell.',
                               'A protein producing animal cell uses genetic '
                               'instructions from DNA, messenger RNA and '
                               'ribosomes. Energy supplied through metabolism '
                               'supports the many steps of protein production.',
                               'Animal cells contain cooperating organelles '
                               'rather than independent miniature organisms. '
                               'Their structures vary with cell type, and this '
                               'simplified diagram does not represent every '
                               'cellular component.'],
                    'subject': 'Biology'},
 'Chemical Reactions': {'aliases': ['chemical reactions',
                                    'chemical reaction',
                                    'balancing chemical equations'],
                        'profile': {'components': ['Reactants',
                                                   'Products',
                                                   'Atoms',
                                                   'Coefficients'],
                                    'example': ['Two hydrogen molecules '
                                                'contain four hydrogen atoms, '
                                                'and one oxygen molecule '
                                                'contains two oxygen atoms. '
                                                'Two water molecules contain '
                                                'exactly those same numbers of '
                                                'atoms.'],
                                    'introduction': 'Chemical reactions '
                                                    'rearrange atoms into new '
                                                    'substances through '
                                                    'changes in chemical '
                                                    'bonds. In ordinary '
                                                    'chemical reactions, the '
                                                    'number of atoms of each '
                                                    'element is conserved.',
                                    'mechanism': 'Hydrogen and oxygen '
                                                 'molecules can react to form '
                                                 'water. A balanced '
                                                 'representation uses two '
                                                 'hydrogen molecules and one '
                                                 'oxygen molecule to produce '
                                                 'two water molecules.',
                                    'model': ['2 H2 + O2 → 2 H2O'],
                                    'summary': ['Balanced equations express '
                                                'conservation of atoms and '
                                                'mass in chemical reactions. '
                                                'They describe overall '
                                                'stoichiometry rather than '
                                                'necessarily showing every '
                                                'elementary step of the '
                                                'reaction.'],
                                    'title': 'Chemical Reactions'},
                        'spoken': ['Chemical reactions rearrange atoms into '
                                   'new substances through changes in chemical '
                                   'bonds. In ordinary chemical reactions, the '
                                   'number of atoms of each element is '
                                   'conserved.',
                                   'The main elements are Reactants, Products, '
                                   'Atoms and Coefficients. Each component '
                                   'contributes to the process and helps '
                                   'explain the overall scientific model.',
                                   'Hydrogen and oxygen molecules can react to '
                                   'form water. A balanced representation uses '
                                   'two hydrogen molecules and one oxygen '
                                   'molecule to produce two water molecules.',
                                   'Coefficients multiply entire chemical '
                                   'formulas. Balancing requires equal counts '
                                   'of each element on both sides without '
                                   'changing the chemical formulas of the '
                                   'participating substances.',
                                   'Two hydrogen molecules contain four '
                                   'hydrogen atoms, and one oxygen molecule '
                                   'contains two oxygen atoms. Two water '
                                   'molecules contain exactly those same '
                                   'numbers of atoms.',
                                   'Balanced equations express conservation of '
                                   'atoms and mass in chemical reactions. They '
                                   'describe overall stoichiometry rather than '
                                   'necessarily showing every elementary step '
                                   'of the reaction.'],
                        'subject': 'Chemistry'},
 'Photosynthesis': {'aliases': ['photosynthesis', 'process of photosynthesis'],
                    'profile': {'components': ['Light',
                                               'Water',
                                               'Carbon dioxide',
                                               'Chloroplast'],
                                'example': ['Six carbon dioxide molecules and '
                                            'six water molecules appear in the '
                                            'simplified net equation for one '
                                            'glucose molecule and six oxygen '
                                            'molecules under light driven '
                                            'conditions.'],
                                'introduction': 'Photosynthesis converts light '
                                                'energy into chemical energy '
                                                'in plants and other '
                                                'photosynthetic organisms. In '
                                                'oxygenic photosynthesis, '
                                                'water and carbon dioxide '
                                                'contribute to the overall '
                                                'process.',
                                'mechanism': 'Light reactions in chloroplasts '
                                             'use light energy and water, '
                                             'releasing oxygen. The Calvin '
                                             'cycle uses carbon dioxide and '
                                             'energy carrying molecules to '
                                             'build carbohydrate precursors.',
                                'model': ['6 CO2 + 6 H2O → C6H12O6 + 6 O2'],
                                'summary': ['Photosynthesis stores energy in '
                                            'organic compounds and releases '
                                            'oxygen in oxygenic organisms. The '
                                            'overall equation summarizes net '
                                            'changes, not the detailed '
                                            'sequence of biochemical '
                                            'reactions.'],
                                'title': 'Photosynthesis'},
                    'spoken': ['Photosynthesis converts light energy into '
                               'chemical energy in plants and other '
                               'photosynthetic organisms. In oxygenic '
                               'photosynthesis, water and carbon dioxide '
                               'contribute to the overall process.',
                               'The main elements are Light, Water, Carbon '
                               'dioxide and Chloroplast. Each component '
                               'contributes to the process and helps explain '
                               'the overall scientific model.',
                               'Light reactions in chloroplasts use light '
                               'energy and water, releasing oxygen. The Calvin '
                               'cycle uses carbon dioxide and energy carrying '
                               'molecules to build carbohydrate precursors.',
                               'The simplified overall equation represents '
                               'carbon dioxide and water forming glucose and '
                               'oxygen using light energy. Actual '
                               'photosynthesis involves many intermediate '
                               'biochemical reactions and molecules.',
                               'Six carbon dioxide molecules and six water '
                               'molecules appear in the simplified net '
                               'equation for one glucose molecule and six '
                               'oxygen molecules under light driven '
                               'conditions.',
                               'Photosynthesis stores energy in organic '
                               'compounds and releases oxygen in oxygenic '
                               'organisms. The overall equation summarizes net '
                               'changes, not the detailed sequence of '
                               'biochemical reactions.'],
                    'subject': 'Biology'},
 'Probability': {'aliases': ['probability',
                             'basic probability',
                             'probability of dice'],
                 'profile': {'components': ['Sample space',
                                            'Event',
                                            'Outcomes',
                                            'Probability'],
                             'example': ['A fair six sided die has three even '
                                         'outcomes among six possible '
                                         'outcomes. Therefore the probability '
                                         'of rolling an even number is one '
                                         'half.'],
                             'introduction': 'Probability quantifies '
                                             'uncertainty using numbers '
                                             'between zero and one. For '
                                             'equally likely outcomes, the '
                                             'probability of an event equals '
                                             'its favorable outcome count '
                                             'divided by total outcomes.',
                             'mechanism': 'Consider a fair six sided die with '
                                          'six possible outcomes. Highlight '
                                          'the even outcomes two, four and six '
                                          'to identify the event within the '
                                          'sample space.',
                             'model': ['P(event) = favorable / total'],
                             'summary': ['Probability measures uncertainty '
                                         'rather than guaranteeing an '
                                         'individual result. Repeated '
                                         'independent trials may approach the '
                                         'theoretical proportion, although '
                                         'short sequences can show substantial '
                                         'random variation.'],
                             'title': 'Probability'},
                 'spoken': ['Probability quantifies uncertainty using numbers '
                            'between zero and one. For equally likely '
                            'outcomes, the probability of an event equals its '
                            'favorable outcome count divided by total '
                            'outcomes.',
                            'The main elements are Sample space, Event, '
                            'Outcomes and Probability. Each component '
                            'contributes to the process and helps explain the '
                            'overall scientific model.',
                            'Consider a fair six sided die with six possible '
                            'outcomes. Highlight the even outcomes two, four '
                            'and six to identify the event within the sample '
                            'space.',
                            'For equally likely outcomes, divide the number of '
                            'favorable outcomes by the total number of '
                            'possible outcomes. This counting rule depends on '
                            'the equal likelihood assumption.',
                            'A fair six sided die has three even outcomes '
                            'among six possible outcomes. Therefore the '
                            'probability of rolling an even number is one '
                            'half.',
                            'Probability measures uncertainty rather than '
                            'guaranteeing an individual result. Repeated '
                            'independent trials may approach the theoretical '
                            'proportion, although short sequences can show '
                            'substantial random variation.'],
                 'subject': 'Mathematics'}})

# PHASE8G15: grounded model-family profiles
from .generalized_model_router import resolve, build_visual_data
_previous_lookup_8g15 = lookup

def lookup(topic):
    existing = _previous_lookup_8g15(topic)
    if existing:
        return existing
    route = build_visual_data(topic)
    if not route:
        return None
    d = route['visual_data']
    model = route['model']
    title, subject, components, intro, mechanism, formula, example, summary = {
        'transformer': ('Electrical Transformer','Electrical Engineering',['Primary winding','Secondary winding','Magnetic core','AC supply'], 'An electrical transformer transfers energy between circuits through electromagnetic induction, allowing alternating voltage to change without a direct electrical connection between isolated windings.', 'Alternating current creates changing magnetic flux in the core. The flux links the secondary winding, where the turns ratio determines the induced voltage.', 'Vs/Vp = Ns/Np', 'For an ideal transformer with {} primary turns and {} secondary turns, an input of {} volts produces {} volts at the secondary.'.format(d.get('primary_turns'),d.get('secondary_turns'),d.get('input_voltage'),d.get('output_voltage')), 'Ideal transformers conserve power, so increasing voltage reduces current for a given transferred power. Real transformers experience winding resistance, magnetic losses and leakage flux.'),
        'hydraulics': ('Hydraulic Force Multiplication','Mechanical Engineering',['Input piston','Output piston','Confined fluid','Piston area'], 'Hydraulic systems transmit forces through confined fluid. Differences in piston area allow a relatively small applied force to produce a larger output force.', 'Applied force creates fluid pressure that acts throughout the confined liquid. The larger piston experiences greater force because pressure acts over its larger surface area.', 'F2 = F1 * A2/A1', 'An input force of fifty newtons on a piston of two square centimetres produces {} newtons on a piston of ten square centimetres in the ideal model.'.format(d.get('output_force')), 'Force multiplication does not create energy. The larger piston moves a shorter distance, while real hydraulic systems also experience friction and fluid flow losses.'),
        'kinematics': ('Forward Kinematics','Mechanical Engineering',['Base joint','Rigid links','Relative joint angles','End effector'], 'Forward kinematics calculates the position of a robotic arm from its known joint configuration and link geometry, providing a foundation for robot motion analysis.', 'As the relative joint angle changes, the attached rigid link rotates. The joint position of the end effector follows from adding the displacement vectors of the links.', 'x = sum(L cos(theta)); y = sum(L sin(theta))', 'For two unit length links with the first horizontal and the second rotated ninety degrees relative to it, the end effector reaches coordinates one metre, one metre.', 'Forward kinematics predicts position from joint angles. Inverse kinematics solves the opposite problem, and physical robots additionally require consideration of joint limits and collisions.'),
        'beam': ('Simply Supported Beam','Civil Engineering',['Beam span','Point load','Left support','Right support'], 'A simply supported beam transfers applied loads to its supports. Static equilibrium determines how the supporting forces depend on the position and magnitude of a load.', 'As the load moves toward a support, the reaction force at that support increases. The opposite reaction decreases while their sum balances the downward load.', 'RA + RB = W; RB * L = W * x', 'A hundred newton load located nine metres from the left support on a ten metre span produces a right reaction of ninety newtons.', 'Force and moment equilibrium determine reactions for this ideal beam. Actual bridge design also requires stress, deflection, distributed loading and structural safety analysis.'),
        'bernoulli': ('Bernoulli Principle','Physics',['Fluid density','Flow velocity','Static pressure','Streamline'], 'Bernoulli principle relates pressure, speed and elevation in ideal fluid flow. It helps interpret pressure changes in pipes and some aspects of aerodynamic flow.', 'Along a streamline at equal elevation, increasing flow velocity reduces static pressure under the ideal assumptions. The animation illustrates this relationship using a changing pipe cross section.', 'P + 0.5*rho*v^2 = constant at equal height', 'For fluid density one point two kilograms per cubic metre, speeds of ten and twenty metres per second give a pressure difference of {} pascals.'.format(d.get('pressure_a_minus_b')), 'The relationship assumes steady, incompressible and inviscid flow along a streamline. Aircraft lift requires the full pressure distribution and cannot be predicted from this example alone.'),
        'induction': ('Electromagnetic Induction','Electrical Engineering',['Coil','Magnetic field','Magnetic flux','Induced voltage'], 'Electromagnetic induction occurs when magnetic flux linked with a circuit changes. This principle underlies generators, transformers and many electrical sensing devices used in engineering.', 'Moving a magnet relative to a coil changes the linked magnetic flux. This induces an electromotive force whose direction opposes the change in flux linkage.', 'EMF = -N*dPhi/dt', 'For a hundred turns and flux increasing from zero point zero one to zero point zero three webers in half a second, induced voltage is negative four volts.', 'Induced voltage depends on the rate of flux change and winding turns. The negative sign expresses Lenz law relative to the chosen orientation of the circuit.'),
        'osmosis': ('Osmosis','Biology',['Water','Dissolved solute','Selective membrane','Osmotic pressure'], 'Osmosis is net solvent movement across a selectively permeable membrane driven by a difference in solvent chemical potential. It is important for water balance in living cells.', 'Water can cross the selective membrane while the illustrated solute cannot. Under equal initial pressure, net water movement occurs toward the side with greater solute concentration.', 'Pi = i*c*R*T', 'For an ideal dilute solution at three hundred kelvin with concentration of one mole per cubic metre and factor unity, osmotic pressure is approximately 2494 pascals.', 'Osmotic pressure is the pressure needed to prevent net osmosis under the specified conditions. It does not describe how quickly water crosses a membrane.')
    }[model]
    component_narration = 'The model contains ' + ', '.join(components[:-1]) + ' and ' + components[-1] + '. Each element represents a distinct physical quantity or part of the system being studied.'
    model_narration = {
      'transformer':'The secondary voltage divided by primary voltage equals the secondary turns divided by primary turns for an ideal transformer operating with alternating magnetic flux.',
      'hydraulics':'Pressure equals force divided by area. Equal transmitted pressure means the output force equals the input force multiplied by the ratio of output area to input area.',
      'kinematics':'Each link contributes horizontal and vertical displacement through cosine and sine of its absolute orientation. Relative joint angles are accumulated before calculating these displacement vectors.',
      'beam':'The support reactions sum to the applied load. Taking moments about the left support gives the right reaction multiplied by span equal to load multiplied by distance.',
      'bernoulli':'At equal elevation, static pressure plus half the fluid density multiplied by velocity squared remains constant along a streamline in the ideal flow model.',
      'induction':'Faraday law relates induced voltage to the negative rate of change of magnetic flux linkage. For uniform linkage, multiply the flux change rate by winding turns.',
      'osmosis':'For ideal dilute solutions, osmotic pressure equals the product of the solute particle factor, molar concentration, gas constant and absolute temperature. Concentration uses consistent units.'
    }[model]
    return {'subject':subject,'aliases':[route['normalized_topic']], 'profile':{'title':title,'introduction':intro,'components':components,'mechanism':mechanism,'model':[formula], 'example':[example], 'summary':[summary]}, 'spoken':[intro,component_narration,mechanism,model_narration,example,summary]}
