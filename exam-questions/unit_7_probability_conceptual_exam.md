```json
{
  "unit": 7,
  "unit_name": "Probability",
  "questions": [
    {
      "id": 1,
      "topic": "Basic theoretical probability",
      "question": "A fair six-sided die is rolled five times and lands on 6 every single time. On the sixth roll, which outcome is most likely to occur?",
      "choices": [
        {
          "id": "A",
          "text": "Any number other than 6, because the die is due to balance out the streak of sixes.",
          "is_correct": false,
          "explanation": "Reflects the gambler's fallacy (law of small numbers), mistakenly believing that random processes self-correct over short sequences to match theoretical proportions.",
          "misconception_id": "Q01-M01"
        },
        {
          "id": "B",
          "text": "Rolling another 6, because the die has shown a tendency toward landing on 6.",
          "is_correct": false,
          "explanation": "Reflects the 'hot-hand' fallacy or representativeness heuristic, assuming a short random streak indicates a physical bias in a known fair object.",
          "misconception_id": "Q01-M02"
        },
        {
          "id": "C",
          "text": "Every face from 1 to 6 is equally likely on the sixth roll.",
          "is_correct": true,
          "explanation": "A fair die has no memory of past outcomes. Each roll is an independent trial with an identical theoretical probability of $1/6$ for each face, regardless of prior streaks."
        },
        {
          "id": "D",
          "text": "An odd number, because only even numbers have appeared so far.",
          "is_correct": false,
          "explanation": "Applies the gambler's fallacy to parity (even vs. odd), assuming future outcomes must compensate for an imbalance in previous trials.",
          "misconception_id": "Q01-M03"
        }
      ],
      "review": {
        "title": "Independence of trials and the gambler's fallacy",
        "learning_objective": "Explain why theoretical probabilities remain constant across independent trials regardless of prior outcomes",
        "related_concepts": [
          "Theoretical probability",
          "Gambler's fallacy",
          "Independent trials",
          "Equally likely outcomes"
        ]
      }
    },
    {
      "id": 2,
      "topic": "Basic theoretical probability",
      "question": "A weather app reports a $0.85$ probability of rain tomorrow, while an entomologist estimates a $0.002$ probability that a randomly selected beetle has a rare genetic mutation. Which statement accurately compares these two events?",
      "choices": [
        {
          "id": "A",
          "text": "Rain tomorrow is guaranteed to happen, whereas the genetic mutation is completely impossible.",
          "is_correct": false,
          "explanation": "Confuses high probability ($0.85$) with certainty ($1$) and very low probability ($0.002$) with impossibility ($0$).",
          "misconception_id": "Q02-M01"
        },
        {
          "id": "B",
          "text": "Rain tomorrow is likely to occur, whereas the genetic mutation is very unlikely to occur, though neither is certain or impossible.",
          "is_correct": true,
          "explanation": "Probabilities range from $0$ (impossible) to $1$ (certain). A probability of $0.85$ indicates a strong likelihood without certainty, while $0.002$ indicates a rare event that is still possible."
        },
        {
          "id": "C",
          "text": "If it does not rain tomorrow, the weather app's probability of $0.85$ was mathematically incorrect.",
          "is_correct": false,
          "explanation": "Misinterprets a single-trial outcome as invalidating a probabilistic forecast; an event with probability $0.85$ is still expected not to occur $15\\%$ of the time.",
          "misconception_id": "Q02-M02"
        },
        {
          "id": "D",
          "text": "Both events are equally unpredictable because neither has a probability of $0$, $0.5$, or $1$.",
          "is_correct": false,
          "explanation": "Treats probability as a coarse three-category label (impossible, 50-50, certain) rather than a continuous scale measuring degrees of likelihood.",
          "misconception_id": "Q02-M03"
        }
      ],
      "review": {
        "title": "Interpreting the probability scale from 0 to 1",
        "learning_objective": "Interpret probability values between 0 and 1 as measures of relative likelihood rather than deterministic guarantees",
        "related_concepts": [
          "Probability scale",
          "Likelihood",
          "Certain and impossible events"
        ]
      }
    },
    {
      "id": 3,
      "topic": "Probability using sample spaces",
      "question": "A student flips two fair coins and defines the sample space of 'number of heads' as $\\{0, 1, 2\\}$. The student concludes that the probability of getting exactly $1$ head is $1/3$. What is the flaw in this reasoning?",
      "choices": [
        {
          "id": "A",
          "text": "The student omitted the outcome of getting $3$ heads.",
          "is_correct": false,
          "explanation": "Incorrectly identifies the maximum number of heads possible when flipping two coins.",
          "misconception_id": "Q03-M01"
        },
        {
          "id": "B",
          "text": "The outcomes in $\\{0, 1, 2\\}$ are not equally likely because there are two distinct ways to get $1$ head (HT and TH) and only one way each for $0$ or $2$ heads.",
          "is_correct": true,
          "explanation": "Dividing $1$ by the size of a sample space only yields valid theoretical probabilities when all outcomes in that sample space are equally likely. In the equally likely sample space $\\{\\text{HH}, \\text{HT}, \\text{TH}, \\text{TT}\\}$, $1$ head occurs in $2$ of the $4$ outcomes ($1/2$)."
        },
        {
          "id": "C",
          "text": "Coin flips are dependent events, so sample spaces cannot be used to find their probabilities.",
          "is_correct": false,
          "explanation": "Incorrectly claims coin flips are dependent and falsely restricts the applicability of sample spaces.",
          "misconception_id": "Q03-M02"
        },
        {
          "id": "D",
          "text": "The probability of getting $1$ head is $1/4$ because HT and TH are considered the exact same physical event.",
          "is_correct": false,
          "explanation": "Conflates unordered combinations with equally likely ordered outcomes, undercounting the event of obtaining one head.",
          "misconception_id": "Q03-M03"
        }
      ],
      "review": {
        "title": "Equiprobability bias in sample spaces",
        "learning_objective": "Recognize when outcomes in a sample space are not equally likely and construct an equally likely sample space",
        "related_concepts": [
          "Sample space",
          "Equally likely outcomes",
          "Equiprobability bias",
          "Compound events"
        ]
      }
    },
    {
      "id": 4,
      "topic": "Probability using sample spaces",
      "question": "A spinner is divided into three unequal sectors: Red covers half the circle, Blue covers a quarter, and Green covers a quarter. A student lists the sample space as $\\{\\text{Red}, \\text{Blue}, \\text{Green}\\}$ and claims $P(\\text{Red}) = 1/3$. Which principle did the student violate?",
      "choices": [
        {
          "id": "A",
          "text": "The sum of probabilities in a sample space must equal $1$.",
          "is_correct": false,
          "explanation": "Assigning $1/3$ to each of three outcomes still sums to $1$, so this axiom is not the specific principle violated.",
          "misconception_id": "Q04-M01"
        },
        {
          "id": "B",
          "text": "The uniform probability formula $\\frac{\\text{number of favorable outcomes}}{\\text{total outcomes}}$ applies only when every outcome in the sample space is equally likely.",
          "is_correct": true,
          "explanation": "Counting outcomes in a sample space requires equally likely elementary outcomes. Because Red occupies twice the area of Blue or Green, the outcomes are weighted unequally ($P(\\text{Red}) = 1/2$)."
        },
        {
          "id": "C",
          "text": "A valid sample space can only contain numerical outcomes, not color names.",
          "is_correct": false,
          "explanation": "Confuses a sample space (set of all possible outcomes) with a random variable (which maps outcomes to numbers).",
          "misconception_id": "Q04-M02"
        },
        {
          "id": "D",
          "text": "Sample spaces are only valid for experimental probability, never for geometric spinners.",
          "is_correct": false,
          "explanation": "Mistakenly separates theoretical sample space reasoning from geometric probability models.",
          "misconception_id": "Q04-M03"
        }
      ],
      "review": {
        "title": "Non-uniform sample spaces",
        "learning_objective": "Distinguish between listing possible outcomes and assigning probabilities when outcomes have unequal weights",
        "related_concepts": [
          "Sample space",
          "Uniform probability model",
          "Equiprobability bias"
        ]
      }
    },
    {
      "id": 5,
      "topic": "Basic set operations",
      "question": "In a school survey, set $A$ represents students who play a varsity sport and set $B$ represents students who play in the school band. How is the set $A \\cap B^c$ (or $A \\setminus B$) interpreted in context?",
      "choices": [
        {
          "id": "A",
          "text": "Students who neither play a varsity sport nor play in the school band.",
          "is_correct": false,
          "explanation": "Describes $(A \\cup B)^c = A^c \\cap B^c$, applying the complement to both sets rather than only set $B$.",
          "misconception_id": "Q05-M01"
        },
        {
          "id": "B",
          "text": "Students who play a varsity sport and do not play in the school band.",
          "is_correct": true,
          "explanation": "The intersection ($\\cap$) requires both conditions to hold simultaneously: membership in set $A$ (plays a varsity sport) and membership in $B^c$, the complement of $B$ (does not play in the school band)."
        },
        {
          "id": "C",
          "text": "Students who either play a varsity sport or do not play in the school band.",
          "is_correct": false,
          "explanation": "Confuses set intersection ($\\cap$, 'and') with set union ($\\cup$, 'or').",
          "misconception_id": "Q05-M02"
        },
        {
          "id": "D",
          "text": "Students who play both a varsity sport and in the school band.",
          "is_correct": false,
          "explanation": "Overlooks the complement symbol on $B$, interpreting the expression simply as $A \\cap B$.",
          "misconception_id": "Q05-M03"
        }
      ],
      "review": {
        "title": "Interpreting set intersection and complement",
        "learning_objective": "Translate set notation involving intersections and complements into verbal descriptions of events",
        "related_concepts": [
          "Set intersection",
          "Complement of a set",
          "Relative complement",
          "Event notation"
        ]
      }
    },
    {
      "id": 6,
      "topic": "Basic set operations",
      "question": "For two events $A$ and $B$ in a sample space $S$, which region of a Venn diagram represents the complement of their union, $(A \\cup B)^c$?",
      "choices": [
        {
          "id": "A",
          "text": "The region outside both circle $A$ and circle $B$, which is equivalent to $A^c \\cap B^c$.",
          "is_correct": true,
          "explanation": "The union $A \\cup B$ consists of all outcomes in $A$, in $B$, or in both. Its complement $(A \\cup B)^c$ contains everything in $S$ outside that union—namely, outcomes in neither $A$ nor $B$ ($A^c \\cap B^c$)."
        },
        {
          "id": "B",
          "text": "All regions of the Venn diagram except the overlapping lens where $A$ and $B$ intersect.",
          "is_correct": false,
          "explanation": "Confuses the complement of the union $(A \\cup B)^c$ with the complement of the intersection $(A \\cap B)^c$.",
          "misconception_id": "Q06-M01"
        },
        {
          "id": "C",
          "text": "Only the region inside circle $A$ that does not overlap with circle $B$, plus the region inside circle $B$ that does not overlap with $A$.",
          "is_correct": false,
          "explanation": "Describes the symmetric difference $(A \\setminus B) \\cup (B \\setminus A)$ rather than the complement of the union.",
          "misconception_id": "Q06-M02"
        },
        {
          "id": "D",
          "text": "The overlapping lens where circle $A$ and circle $B$ intersect.",
          "is_correct": false,
          "explanation": "Confuses $(A \\cup B)^c$ with the intersection $A \\cap B$.",
          "misconception_id": "Q06-M03"
        }
      ],
      "review": {
        "title": "Union, complement, and De Morgan's Law",
        "learning_objective": "Identify the complement of a union of two sets on a Venn diagram and relate it to the intersection of their complements",
        "related_concepts": [
          "Set union",
          "Complement of a set",
          "De Morgan's laws",
          "Venn diagrams"
        ]
      }
    },
    {
      "id": 7,
      "topic": "Experimental probability",
      "question": "A student tosses a standard thumbtack $20$ times and observes that it lands point-up $14$ times, giving an experimental probability of $0.70$. If the student tosses the same thumbtack $2{,}000$ times, what can be said about the new experimental probability?",
      "choices": [
        {
          "id": "A",
          "text": "It will be much closer to the true long-run probability of landing point-up, which may differ somewhat from $0.70$.",
          "is_correct": true,
          "explanation": "By the Law of Large Numbers, relative frequencies from small samples ($n = 20$) experience substantial sampling variability, whereas large numbers of trials ($n = 2{,}000$) stabilize near the true underlying probability."
        },
        {
          "id": "B",
          "text": "It must equal $0.50$, because every object with two possible landing positions has a $50\\%$ theoretical probability for each.",
          "is_correct": false,
          "explanation": "Applies equiprobability bias to an asymmetric physical object whose two outcomes do not have equal physical probabilities.",
          "misconception_id": "Q07-M01"
        },
        {
          "id": "C",
          "text": "It will be exactly $0.70$ ($1{,}400$ point-up tosses) because the first $20$ tosses established the thumbtack's exact probability.",
          "is_correct": false,
          "explanation": "Treats a small-sample experimental relative frequency as the exact theoretical parameter rather than an estimate subject to random variation.",
          "misconception_id": "Q07-M02"
        },
        {
          "id": "D",
          "text": "It will be less reliable than the $20$-toss result because more trials introduce more opportunities for random error.",
          "is_correct": false,
          "explanation": "Reverses the Law of Large Numbers, confusing the total count of deviations with the relative proportion of outcomes.",
          "misconception_id": "Q07-M03"
        }
      ],
      "review": {
        "title": "Experimental probability and the Law of Large Numbers",
        "learning_objective": "Explain how increasing the number of trials reduces variability in experimental probability and stabilizes relative frequency",
        "related_concepts": [
          "Experimental probability",
          "Relative frequency",
          "Law of Large Numbers",
          "Sample size"
        ]
      }
    },
    {
      "id": 8,
      "topic": "Experimental probability",
      "question": "During a free-throw practice session, Maya makes $36$ out of $50$ shots ($72\\%$). Her coach uses this result to estimate that Maya has a $0.72$ probability of making her next free throw. Which assumption is necessary for this experimental probability to be a valid prediction?",
      "choices": [
        {
          "id": "A",
          "text": "Maya's shooting conditions and skill level remain consistent, and each shot is independent of previous shots.",
          "is_correct": true,
          "explanation": "Using past empirical relative frequency to predict future outcomes relies on stationarity (consistent underlying conditions) and independence across trials."
        },
        {
          "id": "B",
          "text": "Maya must make exactly $72$ out of every $100$ shots she ever takes in the future.",
          "is_correct": false,
          "explanation": "Confuses an expected long-run proportion with a deterministic guarantee for every fixed block of trials.",
          "misconception_id": "Q08-M01"
        },
        {
          "id": "C",
          "text": "Free throws must have a theoretical probability determined by geometry before experimental probability can be used.",
          "is_correct": false,
          "explanation": "Falsely assumes that empirical probability cannot exist without an a priori theoretical symmetry model.",
          "misconception_id": "Q08-M02"
        },
        {
          "id": "D",
          "text": "Because $50$ is an even number, Maya's true theoretical probability must be $0.50$, making $0.72$ impossible.",
          "is_correct": false,
          "explanation": "Confuses binary outcomes (make/miss) with equally likely $50\\%$ probabilities.",
          "misconception_id": "Q08-M03"
        }
      ],
      "review": {
        "title": "Making predictions from experimental probability",
        "learning_objective": "Identify the conditions under which empirical relative frequencies provide reliable probability estimates",
        "related_concepts": [
          "Experimental probability",
          "Empirical probability",
          "Independence",
          "Making predictions"
        ]
      }
    },
    {
      "id": 9,
      "topic": "Randomness, probability, and simulation",
      "question": "A cereal company puts $1$ of $4$ different toy prizes in each box with equal probability. A student wants to simulate how many boxes must be bought to collect all $4$ toys by rolling a fair six-sided die, assigning digits $1, 2, 3, 4$ to the four toys and ignoring rolls of $5$ and $6$. Is this simulation valid?",
      "choices": [
        {
          "id": "A",
          "text": "No, because ignoring $5$ and $6$ artificially inflates the number of trials needed and distorts the probabilities of the four toys.",
          "is_correct": false,
          "explanation": "Mistakenly believes that discarding unused random outcomes biases the relative probabilities among the remaining equally likely outcomes.",
          "misconception_id": "Q09-M01"
        },
        {
          "id": "B",
          "text": "Yes, because each retained roll has an equal $1/4$ conditional probability of representing each toy, matching the real-world model.",
          "is_correct": true,
          "explanation": "Conditioned on rolling $\\{1, 2, 3, 4\\}$, each of the four numbers is equally likely ($1/4$), and each roll is independent—faithfully modeling independent draws of four equally likely prizes."
        },
        {
          "id": "C",
          "text": "No, because a simulation can only be valid if the random device has the exact same number of faces as the number of outcomes.",
          "is_correct": false,
          "explanation": "Assumes a strict one-to-one correspondence between device outcomes and event outcomes is required, overlooking valid rejection sampling.",
          "misconception_id": "Q09-M02"
        },
        {
          "id": "D",
          "text": "Yes, provided the student stops rolling after exactly $4$ rolls in every simulated trial.",
          "is_correct": false,
          "explanation": "Confuses a fixed-sample-size simulation with a waiting-time simulation that continues until all four distinct outcomes appear.",
          "misconception_id": "Q09-M03"
        }
      ],
      "review": {
        "title": "Designing valid probability simulations",
        "learning_objective": "Evaluate whether a random device assignment accurately models the probabilities and stopping rules of a chance process",
        "related_concepts": [
          "Simulation",
          "Randomness",
          "Uniform distribution",
          "Rejection sampling"
        ]
      }
    },
    {
      "id": 10,
      "topic": "Randomness, probability, and simulation",
      "question": "A basketball player makes $80\\%$ of her free throws. In a simulation of $1{,}000$ sets of $5$ free throws under the assumption that her true probability is $0.80$, she makes all $5$ shots in $328$ of the simulated sets. What does this simulation result tell us?",
      "choices": [
        {
          "id": "A",
          "text": "Making $5$ out of $5$ free throws occurs about $32.8\\%$ of the time by chance alone for an $80\\%$ shooter, so a $5$-for-$5$ streak is not unusual.",
          "is_correct": true,
          "explanation": "Simulations estimate the sampling distribution under a baseline model. Observing an event in $328/1{,}000 = 32.8\\%$ of simulated trials shows the outcome is common under the $0.80$ model and does not provide evidence that her skill has changed."
        },
        {
          "id": "B",
          "text": "Her true free-throw percentage is actually $32.8\\%$, not $80\\%$.",
          "is_correct": false,
          "explanation": "Confuses the probability of a compound streak ($P(\\text{5 makes in 5 attempts}) \\approx 0.328$) with the single-shot success probability ($0.80$).",
          "misconception_id": "Q10-M01"
        },
        {
          "id": "C",
          "text": "The simulation is flawed because an $80\\%$ shooter should make $5$ out of $5$ shots $80\\%$ of the time.",
          "is_correct": false,
          "explanation": "Equates the probability of a single success with the probability of five consecutive successes.",
          "misconception_id": "Q10-M02"
        },
        {
          "id": "D",
          "text": "If she makes all $5$ shots in a real game, it proves statistically that her shooting ability has improved above $80\\%$.",
          "is_correct": false,
          "explanation": "Misinterprets a high simulated p-value ($0.328$) as statistically significant evidence against the null model.",
          "misconception_id": "Q10-M03"
        }
      ],
      "review": {
        "title": "Interpreting simulation results and statistical significance",
        "learning_objective": "Use simulated relative frequencies to judge whether an observed outcome is plausible by chance or statistically unusual",
        "related_concepts": [
          "Simulation",
          "Statistical significance",
          "Compound events",
          "Sampling variability"
        ]
      }
    },
    {
      "id": 11,
      "topic": "Addition rule",
      "question": "In a certain town, $40\\%$ of households subscribe to a streaming video service ($A$) and $30\\%$ subscribe to a music streaming service ($B$). Why is it generally incorrect to conclude that $70\\%$ of households subscribe to at least one of the two services?",
      "choices": [
        {
          "id": "A",
          "text": "Because $P(A) + P(B)$ double-counts households that subscribe to both services, so $P(A \\cap B)$ must be subtracted.",
          "is_correct": true,
          "explanation": "By the general addition rule, $P(A \\cup B) = P(A) + P(B) - P(A \\cap B)$. Simply adding $P(A) + P(B)$ equals $P(A \\cup B)$ only when $A$ and $B$ are mutually exclusive ($P(A \\cap B) = 0$)."
        },
        {
          "id": "B",
          "text": "Because the probability of 'at least one' is always found by multiplying $P(A) \\times P(B)$, which gives $12\\%$.",
          "is_correct": false,
          "explanation": "Confuses the union $P(A \\cup B)$ ('or') with the intersection $P(A \\cap B)$ ('and') for independent events.",
          "misconception_id": "Q11-M01"
        },
        {
          "id": "C",
          "text": "Because probabilities of two different events can never be added together unless the events are independent.",
          "is_correct": false,
          "explanation": "Confuses the condition for the simple addition rule (mutually exclusive/disjoint events) with independence.",
          "misconception_id": "Q11-M02"
        },
        {
          "id": "D",
          "text": "Because the union of two events must always be smaller than either individual event's probability.",
          "is_correct": false,
          "explanation": "Reverses set inclusion logic: since $A \\subseteq (A \\cup B)$, we always have $P(A \\cup B) \\ge \\max(P(A), P(B))$.",
          "misconception_id": "Q11-M03"
        }
      ],
      "review": {
        "title": "General addition rule and overlapping events",
        "learning_objective": "Explain why the intersection of two non-mutually exclusive events must be subtracted when finding the probability of their union",
        "related_concepts": [
          "Addition rule",
          "Mutually exclusive events",
          "Union of events",
          "Intersection of events"
        ]
      }
    },
    {
      "id": 12,
      "topic": "Addition rule",
      "question": "Suppose event $A$ and event $B$ each have a positive probability ($P(A) > 0$ and $P(B) > 0$). If $A$ and $B$ are mutually exclusive (disjoint), which statement must be true?",
      "choices": [
        {
          "id": "A",
          "text": "$A$ and $B$ are also independent events.",
          "is_correct": false,
          "explanation": "Confuses mutually exclusive events with independent events. In fact, two events with positive probabilities that are mutually exclusive can never be independent because knowing one occurred forces the probability of the other to drop to $0$.",
          "misconception_id": "Q12-M01"
        },
        {
          "id": "B",
          "text": "$P(A \\cap B) = 0$ and $P(A \\cup B) = P(A) + P(B)$.",
          "is_correct": true,
          "explanation": "Mutually exclusive events cannot occur simultaneously, meaning their intersection is empty ($P(A \\cap B) = 0$). Consequently, the general addition rule simplifies to $P(A \\cup B) = P(A) + P(B)$."
        },
        {
          "id": "C",
          "text": "$P(A) + P(B)$ must equal $1$.",
          "is_correct": false,
          "explanation": "Confuses mutually exclusive events with complementary (collectively exhaustive) events; disjoint events need not cover the entire sample space.",
          "misconception_id": "Q12-M02"
        },
        {
          "id": "D",
          "text": "$P(A \\cup B) = P(A) \\times P(B)$.",
          "is_correct": false,
          "explanation": "Applies the multiplication rule for independent intersections to the union of mutually exclusive events.",
          "misconception_id": "Q12-M03"
        }
      ],
      "review": {
        "title": "Properties of mutually exclusive events",
        "learning_objective": "Distinguish mutually exclusive events from independent and complementary events",
        "related_concepts": [
          "Mutually exclusive events",
          "Disjoint sets",
          "Addition rule",
          "Independence"
        ]
      }
    },
    {
      "id": 13,
      "topic": "Multiplication rule for independent events",
      "question": "A person is described as quiet, analytical, and passionate about classic literature. Consider two statements about this person: (1) 'Alex works at a university' and (2) 'Alex works at a university and reads poetry.' Which statement has a higher probability of being true?",
      "choices": [
        {
          "id": "A",
          "text": "Statement 2, because the personality description fits someone who reads poetry.",
          "is_correct": false,
          "explanation": "Exhibits the conjunction fallacy (representativeness heuristic), judging a specific conjunction to be more probable than one of its constituent events because it feels more representative of a stereotype.",
          "misconception_id": "Q13-M01"
        },
        {
          "id": "B",
          "text": "Statement 1, because the event 'works at a university and reads poetry' is a subset of 'works at a university.'",
          "is_correct": true,
          "explanation": "For any two events $A$ and $B$, the intersection $A \\cap B$ is contained within $A$, so $P(A \\cap B) \\le P(A)$ always holds. Adding a second requirement can never increase probability."
        },
        {
          "id": "C",
          "text": "Both statements have the exact same probability because working at a university and reading poetry are independent.",
          "is_correct": false,
          "explanation": "Even if two events are independent, multiplying $P(A)$ by $P(B) < 1$ yields a smaller probability than $P(A)$ alone.",
          "misconception_id": "Q13-M02"
        },
        {
          "id": "D",
          "text": "Statement 2, because combining two plausible facts increases the overall likelihood of the description.",
          "is_correct": false,
          "explanation": "Confuses the union of two events ('or', which increases probability) with the intersection of two events ('and', which decreases or maintains probability).",
          "misconception_id": "Q13-M03"
        }
      ],
      "review": {
        "title": "Conjunction fallacy and subset monotonicity",
        "learning_objective": "Apply the monotonicity property of probability to recognize that a joint event cannot be more probable than either individual event",
        "related_concepts": [
          "Conjunction fallacy",
          "Compound events",
          "Set intersection",
          "Probability axioms"
        ]
      }
    },
    {
      "id": 14,
      "topic": "Multiplication rule for independent events",
      "question": "A complex satellite system relies on $10$ independent backup sensors. If any single sensor fails, the system shuts down. Each sensor has a $0.99$ probability of working properly during a mission. Why is the probability that the overall system works properly noticeably lower than $0.99$?",
      "choices": [
        {
          "id": "A",
          "text": "Because the system only works if all $10$ sensors succeed simultaneously, and multiplying probabilities less than $1$ ($0.99^{10}$) decreases the joint probability as more independent conditions are required.",
          "is_correct": true,
          "explanation": "For independent events, $P(S_1 \\cap S_2 \\cap \\dots \\cap S_{10}) = (0.99)^{10} \\approx 0.904$. Requiring every component in a series to succeed compounds the small risk of failure across all $10$ trials."
        },
        {
          "id": "B",
          "text": "Because the probability that the system works is $1 - (10 \\times 0.01) = 0.90$, since failure probabilities add directly.",
          "is_correct": false,
          "explanation": "Applies the mutually exclusive addition rule to independent failure events, ignoring the overlap where multiple sensors fail simultaneously.",
          "misconception_id": "Q14-M01"
        },
        {
          "id": "C",
          "text": "Because having $10$ sensors makes them physically dependent on one another, which lowers each sensor's individual reliability.",
          "is_correct": false,
          "explanation": "Misattributes the mathematical effect of joint probability multiplication to physical dependence among components.",
          "misconception_id": "Q14-M02"
        },
        {
          "id": "D",
          "text": "Actually, the system probability remains $0.99$ because the average reliability across all $10$ sensors is still $0.99$.",
          "is_correct": false,
          "explanation": "Confuses the expected reliability of a single randomly chosen sensor with the joint probability that all $10$ sensors succeed simultaneously.",
          "misconception_id": "Q14-M03"
        }
      ],
      "review": {
        "title": "Compound probability of independent events",
        "learning_objective": "Reason conceptually about how the joint probability of multiple independent events changes as the number of required successes increases",
        "related_concepts": [
          "Multiplication rule",
          "Independent events",
          "Compound events",
          "At least one probability"
        ]
      }
    },
    {
      "id": 15,
      "topic": "Multiplication rule for independent events",
      "question": "A gardener plants $4$ seeds, and each seed independently has a $0.30$ probability of sprouting. A student wants to find the probability that **at least one** seed sprouts and proposes calculating $0.30 + 0.30 + 0.30 + 0.30 = 1.20$. Besides exceeding $1$, what is the conceptual error in the student's method?",
      "choices": [
        {
          "id": "A",
          "text": "The student should have multiplied $0.30^4$ to get the probability that at least one seed sprouts.",
          "is_correct": false,
          "explanation": "Calculates $P(\\text{all 4 sprout})$ rather than $P(\\text{at least 1 sprouts}) = 1 - (0.70)^4$.",
          "misconception_id": "Q15-M01"
        },
        {
          "id": "B",
          "text": "Adding individual probabilities treats overlapping outcomes (such as $2$, $3$, or $4$ seeds sprouting) as mutually exclusive, counting them multiple times; instead, one should find $1 - P(\\text{none sprout})$.",
          "is_correct": true,
          "explanation": "The events 'seed $i$ sprouts' are not disjoint, so adding their probabilities overcounts outcomes where multiple seeds sprout. Using the complement rule, $P(\\text{at least one}) = 1 - P(\\text{none}) = 1 - (0.70)^4$, avoids overlap cleanly."
        },
        {
          "id": "C",
          "text": "The student should have subtracted $0.30^4$ from $1$ to find the probability that at least one seed sprouts.",
          "is_correct": false,
          "explanation": "Confuses the complement of 'at least one success' ('zero successes') with the complement of 'all successes' ('at least one failure').",
          "misconception_id": "Q15-M02"
        },
        {
          "id": "D",
          "text": "The probability that at least one seed sprouts must be less than $0.30$ because more seeds create more competition.",
          "is_correct": false,
          "explanation": "Reverses subset logic: the event 'at least one of 4 seeds sprouts' includes 'seed 1 sprouts', so its probability must be at least $0.30$.",
          "misconception_id": "Q15-M03"
        }
      ],
      "review": {
        "title": "Probability of 'at least one' using complements",
        "learning_objective": "Explain why 'at least one' probabilities are computed via the complement of 'none' rather than summing individual trial probabilities",
        "related_concepts": [
          "At least one probability",
          "Complement rule",
          "Independent events",
          "Overlapping events"
        ]
      }
    },
    {
      "id": 16,
      "topic": "Multiplication rule for dependent events",
      "question": "A jar contains $5$ red marbles and $5$ blue marbles. Two marbles are drawn at random **without replacement**. Compare the probability that the second marble is red given that the first was red, $P(R_2 \\mid R_1)$, with the unconditional probability that the second marble is red, $P(R_2)$.",
      "choices": [
        {
          "id": "A",
          "text": "$P(R_2 \\mid R_1)$ is less than $P(R_2)$, because removing a red marble first lowers the proportion of red marbles remaining in the jar.",
          "is_correct": true,
          "explanation": "Before any marble is observed, by symmetry $P(R_2) = 5/10 = 0.50$. However, once we condition on $R_1$, only $4$ red marbles remain out of $9$ total, so $P(R_2 \\mid R_1) = 4/9 \\approx 0.444 < 0.50$."
        },
        {
          "id": "B",
          "text": "Both probabilities equal $4/9$, because by the time the second marble is drawn, there are always $9$ marbles left in the jar.",
          "is_correct": false,
          "explanation": "Assumes that knowing a marble was removed implies knowing its color; without knowing the first marble's color, $P(R_2)$ averages over both possibilities ($R_1$ and $B_1$) to equal $1/2$.",
          "misconception_id": "Q16-M01"
        },
        {
          "id": "C",
          "text": "Both probabilities equal $5/10$, because marbles do not have memory and each draw has the same starting composition.",
          "is_correct": false,
          "explanation": "Confuses sampling without replacement (which physically alters the population composition) with independent sampling with replacement.",
          "misconception_id": "Q16-M02"
        },
        {
          "id": "D",
          "text": "$P(R_2)$ cannot be defined without knowing whether the first marble drawn was red or blue.",
          "is_correct": false,
          "explanation": "Fails to recognize that marginal/unconditional probability $P(R_2)$ is well-defined via the Law of Total Probability across all possible first draws.",
          "misconception_id": "Q16-M03"
        }
      ],
      "review": {
        "title": "Sampling without replacement and conditional updates",
        "learning_objective": "Distinguish between conditional probability after observing a first draw and unconditional probability before observing any draw",
        "related_concepts": [
          "Dependent events",
          "Sampling without replacement",
          "Conditional probability",
          "Law of Total Probability"
        ]
      }
    },
    {
      "id": 17,
      "topic": "Multiplication rule for dependent events",
      "question": "A quality-control inspector tests microchips from a batch of $100$ chips containing $10$ defective chips, selecting $2$ chips without replacement. Why is $P(\\text{both defective})$ slightly smaller than $(0.10)^2$?",
      "choices": [
        {
          "id": "A",
          "text": "Because the general multiplication rule multiplies $P(D_1)$ by $P(D_2 \\mid D_1)$, and removing the first defective chip reduces the conditional probability of a second defect to $9/99$.",
          "is_correct": true,
          "explanation": "Under the general multiplication rule, $P(D_1 \\cap D_2) = P(D_1) \\cdot P(D_2 \\mid D_1) = \\frac{10}{100} \\cdot \\frac{9}{99}$. Because $9/99 < 10/100$, the joint probability is smaller than under independent sampling with replacement."
        },
        {
          "id": "B",
          "text": "Because without replacement, the two events become mutually exclusive, making the probability of both occurring equal to $0$.",
          "is_correct": false,
          "explanation": "Confuses dependent events (where the probability changes) with mutually exclusive events (where joint occurrence is impossible).",
          "misconception_id": "Q17-M01"
        },
        {
          "id": "C",
          "text": "Because testing without replacement increases the probability that the second chip is defective to $10/99$, which reduces the overall product.",
          "is_correct": false,
          "explanation": "Correctly notes the denominator drops to $99$, but forgets to decrement the numerator for the defective chip already removed.",
          "misconception_id": "Q17-M02"
        },
        {
          "id": "D",
          "text": "Because $(0.10)^2$ calculates the probability that at least one chip is defective rather than both.",
          "is_correct": false,
          "explanation": "Misinterprets the product of two probabilities as representing a union ('at least one') rather than a joint intersection ('both').",
          "misconception_id": "Q17-M03"
        }
      ],
      "review": {
        "title": "General multiplication rule for dependent events",
        "learning_objective": "Apply the general multiplication rule to explain how sampling without replacement alters joint probabilities",
        "related_concepts": [
          "General multiplication rule",
          "Dependent events",
          "Sampling without replacement",
          "Conditional probability"
        ]
      }
    },
    {
      "id": 18,
      "topic": "Conditional probability and independence",
      "question": "A diagnostic test for a rare disease that affects $1\\%$ of a population is $95\\%$ accurate: it tests positive for $95\\%$ of people with the disease and tests negative for $95\\%$ of healthy people. If a randomly chosen person tests positive, why is the probability that they actually have the disease $P(\\text{Disease} \\mid +)$ much lower than $95\\%$?",
      "choices": [
        {
          "id": "A",
          "text": "Because $P(+ \\mid \\text{Disease}) \\ne P(\\text{Disease} \\mid +)$; the huge group of healthy people ($99\\%$) produces many false positives ($5\\%$ of $99\\%$), outnumbering the true positives ($95\\%$ of $1\\%$).",
          "is_correct": true,
          "explanation": "Confusing $P(A \\mid B)$ with $P(B \\mid A)$ is the inverse conditional fallacy (prosecutor's fallacy), combined with base-rate neglect. Because the disease is rare, false positives from the large healthy population outnumber true positives."
        },
        {
          "id": "B",
          "text": "Because $P(\\text{Disease} \\mid +)$ must equal $1 - 0.95 = 0.05$, which is the false-positive rate of the test.",
          "is_correct": false,
          "explanation": "Confuses the false-positive rate $P(+ \\mid \\text{Healthy}) = 0.05$ with the posterior probability $P(\\text{Disease} \\mid +)$.",
          "misconception_id": "Q18-M01"
        },
        {
          "id": "C",
          "text": "Because a diagnostic test result and a person's true disease status are statistically independent events.",
          "is_correct": false,
          "explanation": "Falsely assumes test results and disease status are independent, which would make the test completely useless.",
          "misconception_id": "Q18-M02"
        },
        {
          "id": "D",
          "text": "Actually, $P(\\text{Disease} \\mid +)$ is exactly $95\\%$ because test accuracy is defined as the probability of having the disease given a positive result.",
          "is_correct": false,
          "explanation": "Directly commits the transposition (inverse conditional) fallacy, equating sensitivity $P(+ \\mid \\text{Disease})$ with positive predictive value $P(\\text{Disease} \\mid +)$.",
          "misconception_id": "Q18-M03"
        }
      ],
      "review": {
        "title": "Direction of conditioning and base-rate neglect",
        "learning_objective": "Distinguish between P(A | B) and P(B | A) and explain how base rates affect conditional probabilities",
        "related_concepts": [
          "Conditional probability",
          "Inverse conditional fallacy",
          "Base-rate neglect",
          "Bayes' theorem"
        ]
      }
    },
    {
      "id": 19,
      "topic": "Conditional probability and independence",
      "question": "In a large high school, $30\\%$ of all students take an AP science course. Among students who play a musical instrument, $30\\%$ take an AP science course. What does this tell us about the events 'takes an AP science course' ($S$) and 'plays a musical instrument' ($M$)?",
      "choices": [
        {
          "id": "A",
          "text": "Events $S$ and $M$ are independent, because knowing whether a student plays an instrument does not change the probability that they take an AP science course: $P(S \\mid M) = P(S)$.",
          "is_correct": true,
          "explanation": "By definition, two events $S$ and $M$ are independent if and only if $P(S \\mid M) = P(S)$ (equivalently, $P(S \\cap M) = P(S)P(M)$). Here, both probabilities equal $0.30$."
        },
        {
          "id": "B",
          "text": "Events $S$ and $M$ are mutually exclusive, because they share the exact same $30\\%$ probability.",
          "is_correct": false,
          "explanation": "Confuses equality of conditional and marginal probabilities (independence) with disjointness (mutually exclusive events).",
          "misconception_id": "Q19-M01"
        },
        {
          "id": "C",
          "text": "Events $S$ and $M$ are dependent, because $30\\%$ of musicians take AP science, showing a strong positive association.",
          "is_correct": false,
          "explanation": "Misinterprets a non-zero conditional probability as evidence of dependence without comparing it to the baseline marginal rate $P(S) = 30\\%$.",
          "misconception_id": "Q19-M02"
        },
        {
          "id": "D",
          "text": "No student can both play an instrument and take an AP science course, so $P(S \\cap M) = 0$.",
          "is_correct": false,
          "explanation": "Directly contradicts the problem statement: $30\\%$ of musicians take AP science, so $P(S \\cap M) = 0.30 \\cdot P(M) > 0$.",
          "misconception_id": "Q19-M03"
        }
      ],
      "review": {
        "title": "Testing events for statistical independence",
        "learning_objective": "Determine whether two events are independent by comparing conditional probability P(A | B) to marginal probability P(A)",
        "related_concepts": [
          "Statistical independence",
          "Conditional probability",
          "Marginal probability",
          "Association"
        ]
      }
    },
    {
      "id": 20,
      "topic": "Conditional probability and independence",
      "question": "A two-way table summarizes survey responses from $200$ adults regarding their preferred commute method (Car vs. Transit) and age group (Under $40$ vs. $40$ and older). To determine whether commute preference is independent of age group, which comparison is conceptually appropriate?",
      "choices": [
        {
          "id": "A",
          "text": "Compare the conditional proportion of Transit riders among adults Under $40$ with the conditional proportion of Transit riders among adults $40$ and older.",
          "is_correct": true,
          "explanation": "Independence means the conditional distribution of one variable is identical across all categories of the other variable: $P(\\text{Transit} \\mid \\text{Under } 40) = P(\\text{Transit} \\mid 40+) = P(\\text{Transit})$."
        },
        {
          "id": "B",
          "text": "Compare the raw count of Transit riders Under $40$ with the raw count of Transit riders $40$ and older, regardless of group sizes.",
          "is_correct": false,
          "explanation": "Compares raw cell counts rather than conditional proportions, which is misleading whenever the two age groups have different total sample sizes.",
          "misconception_id": "Q20-M01"
        },
        {
          "id": "C",
          "text": "Check whether the total number of adults Under $40$ equals the total number of adults $40$ and older.",
          "is_correct": false,
          "explanation": "Confuses equal marginal group sizes with statistical independence between the two variables.",
          "misconception_id": "Q20-M02"
        },
        {
          "id": "D",
          "text": "Check whether every cell in the two-way table contains at least one person.",
          "is_correct": false,
          "explanation": "Confuses non-empty intersections (non-mutually exclusive categories) with independence.",
          "misconception_id": "Q20-M03"
        }
      ],
      "review": {
        "title": "Checking independence in two-way tables",
        "learning_objective": "Use conditional proportions in a two-way table to evaluate whether two categorical events are independent",
        "related_concepts": [
          "Two-way tables",
          "Conditional probability",
          "Statistical independence",
          "Conditional distribution"
        ]
      }
    }
  ]
}
```