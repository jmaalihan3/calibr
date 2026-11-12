```json
{
  "unit": 6,
  "unit\_name": "Study Design",
  "questions": \[
    {
      "id": 1,
      "topic": "Sampling and observational studies",
      "question": "A researcher wants to estimate the proportion of students at a large university who support a new campus policy. She sets up a table in the student union building at noon on a Tuesday and asks passing students to fill out a short survey. Which of the following best describes the main limitation of this sampling strategy?",
      "choices": \[
        {
          "id": "A",
          "text": "The sample size will inevitably be too small to reach statistical significance.",
          "is\_correct": false,
          "explanation": "Assumes the problem is necessarily sample size or statistical significance. Even a very large convenience sample may be unrepresentative because students present at this location and time can differ from other students.",
          "misconception\_id": "Q01-M01"
        },
        {
          "id": "B",
          "text": "It relies on a convenience sample, introducing systematic bias because students present at that time and location may differ systematically from the broader student population.",
          "is\_correct": true,
          "explanation": "This is convenience sampling: students are approached because they are easy to reach. Those at the student union at noon may differ in policy support from students who are elsewhere, creating a risk of selection bias."
        },
        {
          "id": "C",
          "text": "It is an observational study, which means no conclusions about population parameters can ever be drawn.",
          "is\_correct": false,
          "explanation": "Observational surveys can support population estimates when they use suitable probability sampling and account for relevant sources of bias. Being observational is not, by itself, the problem here.",
          "misconception\_id": "Q01-M02"
        },
        {
          "id": "D",
          "text": "The sampling method causes confounding, making it impossible to separate the effect of the policy from the effect of the survey location.",
          "is\_correct": false,
          "explanation": "Confuses selection bias in who is surveyed with confounding in a comparison of explanatory variables and outcomes. The main concern is whether respondents represent the target student population.",
          "misconception\_id": "Q01-M03"
        }
      ],
      "review": {
        "title": "Identifying convenience sampling and selection bias",
        "learning\_objective": "Recognize convenience sampling methods and explain why they lead to selection bias",
        "related\_concepts": \[
          "Sampling bias",
          "Convenience sample",
          "Observational studies",
          "Generalizability"
        ]
      }
    },
    {
      "id": 2,
      "topic": "Sampling and observational studies",
      "question": "A city council member mails a survey to all 10,000 households in her district asking, 'Do you support raising local property taxes to fund public parks?' Only 500 households return the survey, and 80% of respondents oppose the increase. What is the primary concern when interpreting this result?",
      "choices": \[
        {
          "id": "A",
          "text": "Undercoverage, because households that rent their homes were excluded from the mailing.",
          "is\_correct": false,
          "explanation": "The survey was mailed to every household, including renter households, as stated. The main issue is that most contacted households did not respond, not that renters were excluded from the mailing.",
          "misconception\_id": "Q02-M01"
        },
        {
          "id": "B",
          "text": "Nonresponse bias, because the households that returned the survey may differ in their views from the households that did not respond.",
          "is\_correct": true,
          "explanation": "Only 500 of the 10,000 contacted households responded. If willingness to respond is associated with opinions about the tax increase, the respondents’ 80% opposition rate may not represent all households. Strong opinions are one possible explanation, not a certainty."
        },
        {
          "id": "C",
          "text": "High sampling variability, because 500 responses is too small a sample relative to 10,000 households.",
          "is\_correct": false,
          "explanation": "A sample of 500 may yield useful precision under an appropriate sampling and response process. Its size relative to 10,000 does not establish excessive sampling variability; the salient issue is potential systematic differences between respondents and nonrespondents.",
          "misconception\_id": "Q02-M02"
        },
        {
          "id": "D",
          "text": "Placebo effect, because respondents react to the idea of paying higher taxes.",
          "is\_correct": false,
          "explanation": "The placebo effect refers to psychological responses to fake treatments in experiments, not self-selection bias in public opinion polling.",
          "misconception\_id": "Q02-M03"
        }
      ],
      "review": {
        "title": "Recognizing nonresponse bias in a mailed survey",
        "learning\_objective": "Identify nonresponse bias when many contacted households fail to respond and distinguish it from undercoverage",
        "related\_concepts": \[
          "Nonresponse bias",
          "Voluntary response sample",
          "Survey methodology",
          "Representativeness"
        ]
      }
    },
    {
      "id": 3,
      "topic": "Sampling methods",
      "question": "A quality manager wants to survey employees at a large manufacturing company. The company has five distinct shifts: Morning, Afternoon, Evening, Night, and Weekend. The manager randomly selects 20 employees from each of the five shifts to participate. What sampling method did the manager use?",
      "choices": \[
        {
          "id": "A",
          "text": "Cluster sampling",
          "is\_correct": false,
          "explanation": "Cluster sampling involves randomly selecting entire groups (clusters) and surveying all individuals within those chosen groups, rather than taking a random sample from within every group.",
          "misconception\_id": "Q03-M01"
        },
        {
          "id": "B",
          "text": "Stratified random sampling",
          "is\_correct": true,
          "explanation": "The employees are first divided into shift-based strata, and a random sample is drawn independently from every shift. Selecting an equal number per shift is stratified sampling, though it need not produce an overall sample proportional to shift sizes."
        },
        {
          "id": "C",
          "text": "Systematic random sampling",
          "is\_correct": false,
          "explanation": "Systematic sampling selects every $k^{\\\\text{th}}$ individual from an ordered list, rather than taking random samples within pre-defined strata.",
          "misconception\_id": "Q03-M02"
        },
        {
          "id": "D",
          "text": "Simple random sampling",
          "is\_correct": false,
          "explanation": "In a simple random sample of size n, every distinct subset of n employees has the same selection probability. Fixing the number selected from each shift constrains the possible sample combinations, so this is stratified rather than a single SRS of all employees.",
          "misconception\_id": "Q03-M03"
        }
      ],
      "review": {
        "title": "Distinguishing stratified sampling from other sampling methods",
        "learning\_objective": "Identify stratified random sampling and differentiate it from cluster and simple random sampling",
        "related\_concepts": \[
          "Stratified random sampling",
          "Strata",
          "Sampling design",
          "Probability sampling"
        ]
      }
    },
    {
      "id": 4,
      "topic": "Sampling methods",
      "question": "A school district consists of 12 elementary schools. An evaluator wants to sample students' reading habits. She randomly selects 3 of the 12 elementary schools and assesses every student in those 3 schools. Which sampling design was executed?",
      "choices": \[
        {
          "id": "A",
          "text": "Stratified random sampling",
          "is\_correct": false,
          "explanation": "Stratified sampling requires taking some individuals from \*all\* groups, whereas cluster sampling takes \*all\* individuals from \*some\* randomly selected groups.",
          "misconception\_id": "Q04-M01"
        },
        {
          "id": "B",
          "text": "Cluster sampling",
          "is\_correct": true,
          "explanation": "Cluster sampling divides the population into naturally occurring groups (clusters), randomly selects a subset of clusters, and includes all individuals within the selected clusters."
        },
        {
          "id": "C",
          "text": "Simple random sampling",
          "is\_correct": false,
          "explanation": "Simple random sampling chooses individual students directly across the entire district, whereas here entire schools (clusters) were the sampling units.",
          "misconception\_id": "Q04-M02"
        },
        {
          "id": "D",
          "text": "Systematic sampling",
          "is\_correct": false,
          "explanation": "Systematic sampling selects individuals at regular numerical intervals from a list, not full existing groups at random.",
          "misconception\_id": "Q04-M03"
        }
      ],
      "review": {
        "title": "Identifying cluster sampling",
        "learning\_objective": "Recognize cluster sampling structures and distinguish them from stratified sampling",
        "related\_concepts": \[
          "Cluster sampling",
          "Sampling units",
          "Observational study design",
          "Probability sampling"
        ]
      }
    },
    {
      "id": 5,
      "topic": "Sampling methods",
      "question": "What is the defining characteristic of a Simple Random Sample (SRS) of size $n$ from a population of size $N$?",
      "choices": \[
        {
          "id": "A",
          "text": "Every individual in the population has an equal chance of being selected, and every subset of size $n$ has an equal chance of being chosen.",
          "is\_correct": true,
          "explanation": "In an SRS, not only does every individual have an equal probability of selection, but every distinct subset of size $n$ also has an equal probability of being the selected sample."
        },
        {
          "id": "B",
          "text": "Every subgroup of the population is guaranteed to be represented in exact proportion to its size in the overall population.",
          "is\_correct": false,
          "explanation": "Stratified sampling can be designed to allocate sample sizes proportionally to subgroup populations; quota sampling sets subgroup targets but is generally not probability sampling. Neither makes exact proportional representation a defining feature of a simple random sample.",
          "misconception\_id": "Q05-M01"
        },
        {
          "id": "C",
          "text": "Individuals are selected at fixed numerical intervals from an alphabetized master list.",
          "is\_correct": false,
          "explanation": "Selecting at fixed intervals describes systematic sampling, which does not allow every possible combination of size $n$ to be chosen.",
          "misconception\_id": "Q05-M02"
        },
        {
          "id": "D",
          "text": "Sampling is conducted without replacement so that no individual can be selected twice.",
          "is\_correct": false,
          "explanation": "Sampling without replacement prevents duplicates but is not unique to simple random sampling. The defining property of an SRS of size n is that each possible subset of n distinct individuals is equally likely to be chosen.",
          "misconception\_id": "Q05-M03"
        }
      ],
      "review": {
        "title": "Defining Simple Random Sampling (SRS)",
        "learning\_objective": "Define a Simple Random Sample based on equal probability of subset selection",
        "related\_concepts": \[
          "Simple random sample",
          "Probability sampling",
          "Equal probability selection",
          "Sampling theory"
        ]
      }
    },
    {
      "id": 6,
      "topic": "Sources of bias in surveys",
      "question": "A study asks high school students: 'Given the well-documented harmful effects of screen time on sleep quality, how many hours of screen time do you use before bed?' Which source of bias is most likely present in this question?",
      "choices": \[
        {
          "id": "A",
          "text": "Undercoverage bias",
          "is\_correct": false,
          "explanation": "Undercoverage occurs when certain members of the population are left out of the process of choosing the sample, not from how questions are phrased.",
          "misconception\_id": "Q06-M01"
        },
        {
          "id": "B",
          "text": "Wording of questions (question wording bias)",
          "is\_correct": true,
          "explanation": "The phrase about harmful effects is leading language: it may influence how respondents interpret the question or report their screen time. It does not establish that every respondent will underreport or that the bias has a particular direction."
        },
        {
          "id": "C",
          "text": "Nonresponse bias",
          "is\_correct": false,
          "explanation": "Nonresponse bias occurs when selected individuals refuse or fail to respond, rather than respondents giving skewed answers to a leading question.",
          "misconception\_id": "Q06-M02"
        },
        {
          "id": "D",
          "text": "Sampling variability",
          "is\_correct": false,
          "explanation": "Sampling variability is natural variation between different random samples, whereas leading questions cause systematic directional error (bias).",
          "misconception\_id": "Q06-M03"
        }
      ],
      "review": {
        "title": "Recognizing question wording bias",
        "learning\_objective": "Identify leading or loaded survey questions as sources of measurement/response bias",
        "related\_concepts": \[
          "Question wording bias",
          "Response bias",
          "Survey design",
          "Measurement error"
        ]
      }
    },
    {
      "id": 7,
      "topic": "Sources of bias in surveys",
      "question": "A researcher conducts face-to-face interviews asking participants, 'Have you ever cheated on your income taxes?' Most respondents answer 'No.' A follow-up anonymous survey reports a higher percentage admitting to cheating. Assuming the difference reflects reporting behavior rather than different samples, what bias is a likely explanation for the face-to-face answers?",
      "choices": \[
        {
          "id": "A",
          "text": "Selection bias",
          "is\_correct": false,
          "explanation": "Selection bias stems from how the sample was chosen from the population, whereas here respondents altered their answers due to interviewer presence.",
          "misconception\_id": "Q07-M01"
        },
        {
          "id": "B",
          "text": "Response bias (social desirability bias)",
          "is\_correct": true,
          "explanation": "Respondents may underreport behavior they perceive as socially undesirable when questioned face to face. This is social desirability bias, a form of response bias; the difference between surveys alone does not prove which individual answers were inaccurate."
        },
        {
          "id": "C",
          "text": "Undercoverage bias",
          "is\_correct": false,
          "explanation": "Undercoverage refers to omitting part of the sampling frame, not to truthful vs. untruthful reporting by sampled subjects.",
          "misconception\_id": "Q07-M02"
        },
        {
          "id": "D",
          "text": "Nonresponse bias",
          "is\_correct": false,
          "explanation": "Nonresponse bias concerns differences between people who respond and those who do not. Here the intended concern is how answers are reported by participants who do respond.",
          "misconception\_id": "Q07-M03"
        }
      ],
      "review": {
        "title": "Understanding response bias and social desirability",
        "learning\_objective": "Explain social desirability bias as a form of response bias in self-reported data",
        "related\_concepts": \[
          "Response bias",
          "Social desirability bias",
          "Interviewer effect",
          "Data collection errors"
        ]
      }
    },
    {
      "id": 8,
      "topic": "Randomized experiments",
      "question": "What is the primary purpose of using random assignment in a randomized controlled experiment?",
      "choices": \[
        {
          "id": "A",
          "text": "To ensure that the sample is representative of the general population.",
          "is\_correct": false,
          "explanation": "Random sampling can improve the basis for generalizing results to the population sampled, but it does not guarantee representativeness in every realized sample. Random assignment instead helps make treatment groups comparable for causal inference.",
          "misconception\_id": "Q08-M01"
        },
        {
          "id": "B",
          "text": "To create treatment groups that are roughly equivalent with respect to potential confounding variables prior to receiving treatments.",
          "is\_correct": true,
          "explanation": "Random assignment tends to distribute both measured and unmeasured pre-treatment characteristics across groups without systematic favoritism. It does not guarantee perfectly balanced groups in any single experiment; remaining differences and chance variability must still be considered."
        },
        {
          "id": "C",
          "text": "To guarantee that the experiment produces statistically significant results.",
          "is\_correct": false,
          "explanation": "Random assignment neither guarantees a statistically significant result nor guarantees an unbiased or precise estimate under every possible problem with the experiment. Its principal benefit is reducing systematic confounding in treatment comparisons.",
          "misconception\_id": "Q08-M02"
        },
        {
          "id": "D",
          "text": "To eliminate all experimental variability and measurement error.",
          "is\_correct": false,
          "explanation": "Random assignment does not eliminate chance imbalance, sampling variation, or measurement error. It makes treatment allocation independent of pre-treatment characteristics by design, reducing systematic confounding.",
          "misconception\_id": "Q08-M03"
        }
      ],
      "review": {
        "title": "Purpose of random assignment in experiments",
        "learning\_objective": "Explain how random assignment balances confounding variables across treatment groups",
        "related\_concepts": \[
          "Random assignment",
          "Experimental design",
          "Confounding variables",
          "Causation"
        ]
      }
    },
    {
      "id": 9,
      "topic": "Randomized experiments",
      "question": "A clinical trial evaluates a new medication for high blood pressure. Group A receives the new medication, while Group B receives identical-looking sugar pills. Neither the patients nor the doctors evaluating their health know who received which pill. This study is best described as:",
      "choices": \[
        {
          "id": "A",
          "text": "A double-blind, placebo-controlled experiment.",
          "is\_correct": true,
          "explanation": "The study uses an inactive placebo and keeps both patients and outcome evaluators unaware of which treatment each patient receives. That supports describing it as double-blind and placebo-controlled; random assignment was not specified."
        },
        {
          "id": "B",
          "text": "A single-blind observational study.",
          "is\_correct": false,
          "explanation": "Treatments were actively imposed (medication vs. placebo), making this an experiment rather than an observational study.",
          "misconception\_id": "Q09-M01"
        },
        {
          "id": "C",
          "text": "A matched-pairs observational study.",
          "is\_correct": false,
          "explanation": "The study imposes treatments and uses two independent parallel groups rather than pairing subjects based on characteristics.",
          "misconception\_id": "Q09-M02"
        },
        {
          "id": "D",
          "text": "A double-blind stratified survey.",
          "is\_correct": false,
          "explanation": "Surveys gather observational data; assigning medical treatments constitutes an experimental design.",
          "misconception\_id": "Q09-M03"
        }
      ],
      "review": {
        "title": "Classifying experimental controls and blinding",
        "learning\_objective": "Identify key elements of experimental design including placebos and double-blinding",
        "related\_concepts": \[
          "Double-blind experiment",
          "Placebo effect",
          "Control group",
          "Experimental design"
        ]
      }
    },
    {
      "id": 10,
      "topic": "Randomized experiments",
      "question": "What is a key reason researchers may use a placebo control group when ethically and scientifically appropriate in a trial of a new medical treatment?",
      "choices": \[
        {
          "id": "A",
          "text": "To satisfy legal requirements without affecting statistical conclusions.",
          "is\_correct": false,
          "explanation": "A placebo control can have an important scientific role, but its use is not merely a legal formality. Whether it is ethical or appropriate depends on the setting and available effective treatments.",
          "misconception\_id": "Q10-M01"
        },
        {
          "id": "B",
          "text": "To distinguish effects specific to the active treatment from changes associated with receiving an apparently similar inactive treatment.",
          "is\_correct": true,
          "explanation": "A placebo comparison helps account for expectations, background changes over time, and other nonspecific influences shared by both groups. It can help estimate the additional effect of an active treatment beyond the placebo condition, when such a comparison is appropriate."
        },
        {
          "id": "C",
          "text": "To ensure that all participants in the study receive a beneficial medical intervention.",
          "is\_correct": false,
          "explanation": "A placebo generally lacks the tested active ingredient and is not guaranteed to provide medical benefit. It may be inappropriate to withhold an effective treatment solely to provide a placebo control.",
          "misconception\_id": "Q10-M02"
        },
        {
          "id": "D",
          "text": "To reduce the required sample size needed for detecting a statistical difference.",
          "is\_correct": false,
          "explanation": "A placebo group supplies a comparison condition; it does not inherently reduce the sample size needed for a reliable result. Sample size depends on the study design, expected effect, variability, and desired precision or power.",
          "misconception\_id": "Q10-M03"
        }
      ],
      "review": {
        "title": "Role of placebos in experimental design",
        "learning\_objective": "Explain the placebo effect and why placebo controls are used in experiments",
        "related\_concepts": \[
          "Placebo effect",
          "Control group",
          "Blinding",
          "Experimental control"
        ]
      }
    },
    {
      "id": 11,
      "topic": "Multifactor experiments",
      "question": "An agricultural experimenter tests the growth of tomato plants under 2 different soil types (Sandy and Clay) and 3 different watering schedules (Daily, Twice weekly, Weekly). How many distinct treatment combinations are in this experiment?",
      "choices": \[
        {
          "id": "A",
          "text": "5 treatments",
          "is\_correct": false,
          "explanation": "Adding factor levels ($2 + 3 = 5$) confuses total factor levels with the number of combined treatment groups.",
          "misconception\_id": "Q11-M01"
        },
        {
          "id": "B",
          "text": "6 treatments",
          "is\_correct": true,
          "explanation": "In a multi-factor experiment, total treatment conditions equal the product of the levels of each factor ($2 \\\\text{ soil types} \\\\times 3 \\\\text{ watering schedules} = 6 \\\\text{ treatments}$)."
        },
        {
          "id": "C",
          "text": "8 treatments",
          "is\_correct": false,
          "explanation": "Choosing 8 may reflect mistakenly treating the design as three two-level factors (2^3), but an answer alone does not reveal the exact calculation. The actual design has 2 × 3 = 6 combinations.",
          "misconception\_id": "Q11-M02"
        },
        {
          "id": "D",
          "text": "2 treatments",
          "is\_correct": false,
          "explanation": "Confuses the number of factors (2: soil type and watering schedule) with the total number of treatment combinations.",
          "misconception\_id": "Q11-M03"
        }
      ],
      "review": {
        "title": "Identifying factors and treatment combinations",
        "learning\_objective": "Calculate the number of treatment combinations in a multi-factor experimental design",
        "related\_concepts": \[
          "Factors",
          "Factor levels",
          "Treatments",
          "Factorial design"
        ]
      }
    },
    {
      "id": 12,
      "topic": "Multifactor experiments",
      "question": "What is a key advantage of conducting a multi-factor experiment over running multiple separate single-factor experiments?",
      "choices": \[
        {
          "id": "A",
          "text": "Multi-factor experiments completely eliminate the need for random assignment.",
          "is\_correct": false,
          "explanation": "Random assignment remains essential in multi-factor designs to control for extraneous variables.",
          "misconception\_id": "Q12-M01"
        },
        {
          "id": "B",
          "text": "Multi-factor experiments allow researchers to study interactions between factors.",
          "is\_correct": true,
          "explanation": "A factorial design varies more than one factor within the same experiment, allowing researchers to examine whether the effect of one factor depends on the level of another (an interaction). Separate single-factor experiments often do not support such direct interaction comparisons."
        },
        {
          "id": "C",
          "text": "Multi-factor experiments remove the possibility of sampling variability.",
          "is\_correct": false,
          "explanation": "Having multiple factors does not remove random variation in measured outcomes or uncertainty about estimated treatment effects.",
          "misconception\_id": "Q12-M02"
        },
        {
          "id": "D",
          "text": "Multi-factor experiments ensure that all results can be generalized to any target population without random sampling.",
          "is\_correct": false,
          "explanation": "Generalizability depends on how subjects are selected from a population, not on whether the experiment has multiple factors.",
          "misconception\_id": "Q12-M03"
        }
      ],
      "review": {
        "title": "Understanding interaction effects in experiments",
        "learning\_objective": "Explain the benefit of multi-factor designs in evaluating interaction effects",
        "related\_concepts": \[
          "Factorial design",
          "Interaction effects",
          "Explanatory variables",
          "Experimental design"
        ]
      }
    },
    {
      "id": 13,
      "topic": "Block designs and matched pairs",
      "question": "A researcher wants to compare two reading programs for 3rd graders. Knowing that prior reading level strongly influences progress, she groups students by reading level (Low, Medium, High) and then randomly assigns students within each group to Program A or Program B. What type of experimental design is this?",
      "choices": \[
        {
          "id": "A",
          "text": "Completely randomized design",
          "is\_correct": false,
          "explanation": "A completely randomized design assigns treatments randomly across all subjects without first grouping them by a blocking variable.",
          "misconception\_id": "Q13-M01"
        },
        {
          "id": "B",
          "text": "Randomized block design",
          "is\_correct": true,
          "explanation": "In a randomized block design, subjects are first grouped into homogeneous blocks based on an extraneous characteristic (reading level), and treatments are randomly assigned within each block."
        },
        {
          "id": "C",
          "text": "Stratified observational design",
          "is\_correct": false,
          "explanation": "Because treatments (reading programs) are deliberately assigned by the researcher, this is an experiment, not an observational study.",
          "misconception\_id": "Q13-M02"
        },
        {
          "id": "D",
          "text": "Simple random sample design",
          "is\_correct": false,
          "explanation": "Simple random sampling is a method for selecting survey participants from a population, not an experimental design for assigning treatments.",
          "misconception\_id": "Q13-M03"
        }
      ],
      "review": {
        "title": "Identifying randomized block designs",
        "learning\_objective": "Identify randomized block designs and explain how blocking accounts for variability",
        "related\_concepts": \[
          "Randomized block design",
          "Blocking variable",
          "Variance reduction",
          "Experimental control"
        ]
      }
    },
    {
      "id": 14,
      "topic": "Block designs and matched pairs",
      "question": "An investigator tests two shoe sole materials (Material X and Material Y) for durability. She recruits 20 runners. Each runner wears a shoe with Material X on one foot and Material Y on the other foot, with the foot assignment randomized for each runner. What experimental design is used?",
      "choices": \[
        {
          "id": "A",
          "text": "Completely randomized design",
          "is\_correct": false,
          "explanation": "In a completely randomized design, experimental units would be assigned to treatments without the within-runner pairing used here. Assigning different runners to different sole materials is one possible implementation, but a 10-versus-10 split is not required by the definition.",
          "misconception\_id": "Q14-M01"
        },
        {
          "id": "B",
          "text": "Matched-pairs design",
          "is\_correct": true,
          "explanation": "Each runner provides a matched pair of feet: one foot receives Material X and the other receives Material Y, with left/right allocation randomized within the runner. The comparison controls for many runner-level characteristics. This is not a before-and-after or treatment-order design."
        },
        {
          "id": "C",
          "text": "Cluster randomized design",
          "is\_correct": false,
          "explanation": "Cluster randomization assigns entire existing groups to treatments, whereas here paired units within an individual receive distinct treatments.",
          "misconception\_id": "Q14-M02"
        },
        {
          "id": "D",
          "text": "Two-stage sample design",
          "is\_correct": false,
          "explanation": "Two-stage sampling refers to a complex survey sampling procedure, not a treatment assignment strategy in an experiment.",
          "misconception\_id": "Q14-M03"
        }
      ],
      "review": {
        "title": "Recognizing matched-pairs experimental designs",
        "learning\_objective": "Recognize matched-pairs designs where subjects act as their own controls",
        "related\_concepts": \[
          "Matched-pairs design",
          "Subject as own control",
          "Blocking",
          "Experimental design"
        ]
      }
    },
    {
      "id": 15,
      "topic": "Block designs and matched pairs",
      "question": "What is the primary statistical reason for using blocking in an experimental design?",
      "choices": \[
        {
          "id": "A",
          "text": "To increase the generalizability of results to unstudied populations.",
          "is\_correct": false,
          "explanation": "Generalizability depends on random selection from the population, whereas blocking controls internal variability within the experiment.",
          "misconception\_id": "Q15-M01"
        },
        {
          "id": "B",
          "text": "To reduce unexplained variability (experimental error) within treatment comparisons by isolating the variation caused by a known nuisance variable.",
          "is\_correct": true,
          "explanation": "Blocking groups experimental units by a characteristic related to the outcome. Accounting for between-block differences can reduce residual variability in treatment comparisons and improve precision, though the amount of improvement is not guaranteed."
        },
        {
          "id": "C",
          "text": "To ensure that treatment assignment is completely non-random.",
          "is\_correct": false,
          "explanation": "Randomization is still required \*within\* each block; blocking organizes subjects into groups before random assignment occurs.",
          "misconception\_id": "Q15-M02"
        },
        {
          "id": "D",
          "text": "To prevent participants from knowing which treatment group they belong to.",
          "is\_correct": false,
          "explanation": "Preventing knowledge of treatment assignment is blinding, not blocking.",
          "misconception\_id": "Q15-M03"
        }
      ],
      "review": {
        "title": "Statistical purpose of blocking",
        "learning\_objective": "Explain how blocking reduces variation within experimental units",
        "related\_concepts": \[
          "Blocking",
          "Variance reduction",
          "Experimental control",
          "Nuisance variables"
        ]
      }
    },
    {
      "id": 16,
      "topic": "Correlation and causality",
      "question": "A strong positive correlation is observed between ice cream sales and drowning rates in a coastal city. Which statement correctly interprets this relationship?",
      "choices": \[
        {
          "id": "A",
          "text": "Eating ice cream causes people to cramp up and drown.",
          "is\_correct": false,
          "explanation": "Assuming correlation implies causation without experimental evidence is a fundamental statistical fallacy.",
          "misconception\_id": "Q16-M01"
        },
        {
          "id": "B",
          "text": "Outdoor temperature is a confounding variable associated with both higher ice cream sales and increased swimming activity.",
          "is\_correct": true,
          "explanation": "Warm weather can increase ice cream purchases and the number of people swimming, which can in turn affect drowning counts. This provides a plausible common-cause explanation for the observed association, without showing that ice cream sales cause drownings."
        },
        {
          "id": "C",
          "text": "Because the correlation is strong, a randomized experiment is unnecessary to claim causation.",
          "is\_correct": false,
          "explanation": "No strength of correlation in observational data can prove causation by itself due to possible confounding variables.",
          "misconception\_id": "Q16-M02"
        },
        {
          "id": "D",
          "text": "Increased drowning rates cause grieving families to buy more ice cream for comfort.",
          "is\_correct": false,
          "explanation": "Invents a causal mechanism in the reverse direction without evidence. An observed association by itself does not identify either direction of causation; a common factor such as warmer weather is a plausible explanation here.",
          "misconception\_id": "Q16-M03"
        }
      ],
      "review": {
        "title": "Distinguishing correlation from causation",
        "learning\_objective": "Identify confounding variables that create spurious correlations in observational data",
        "related\_concepts": \[
          "Correlation vs causation",
          "Confounding variable",
          "Spurious association",
          "Observational data"
        ]
      }
    },
    {
      "id": 17,
      "topic": "Correlation and causality",
      "question": "Which study design most directly supports a cause-and-effect conclusion about the effect of a treatment, assuming the study is conducted well?",
      "choices": \[
        {
          "id": "A",
          "text": "When a strong linear relationship ($r > 0.9$) is found in a large observational study.",
          "is\_correct": false,
          "explanation": "A strong observational association is not sufficient by itself to justify a causal conclusion: other differences between the compared groups may explain it. Some observational research can support causal inference with additional designs and assumptions, but correlation strength alone is not enough.",
          "misconception\_id": "Q17-M01"
        },
        {
          "id": "B",
          "text": "When treatments are randomly assigned to subjects in a well-designed experiment.",
          "is\_correct": true,
          "explanation": "Randomly assigning treatments makes treatment groups comparable in expectation and supports causal interpretation of differences in outcomes, assuming the experiment is otherwise well designed and analyzed. Randomization does not guarantee identical groups or perfect implementation."
        },
        {
          "id": "C",
          "text": "When a simple random sample is drawn from the target population.",
          "is\_correct": false,
          "explanation": "Random sampling addresses which population the sample can represent; random treatment assignment addresses systematic differences between treatment groups. Random sampling alone does not establish a treatment effect.",
          "misconception\_id": "Q17-M02"
        },
        {
          "id": "D",
          "text": "When a scatterplot of the two variables shows no outliers.",
          "is\_correct": false,
          "explanation": "Absence of outliers affects model fit but does not justify causal conclusions.",
          "misconception\_id": "Q17-M03"
        }
      ],
      "review": {
        "title": "Establishing causal conclusions",
        "learning\_objective": "State the conditions (random assignment) required for causal inference",
        "related\_concepts": \[
          "Causal inference",
          "Random assignment",
          "Experimental design",
          "Confounding"
        ]
      }
    },
    {
      "id": 18,
      "topic": "Correlation and causality",
      "question": "A study finds that adults who regularly meditate have lower average resting heart rates than those who do not meditate. Can we conclude that meditating causes lower resting heart rates?",
      "choices": \[
        {
          "id": "A",
          "text": "Yes, because lower resting heart rate is a direct physiological outcome.",
          "is\_correct": false,
          "explanation": "Assuming a causal physiological mechanism without experimental manipulation ignores alternative explanations such as general lifestyle differences.",
          "misconception\_id": "Q18-M01"
        },
        {
          "id": "B",
          "text": "No, because this is an observational study and health-conscious individuals might both meditate and engage in other healthy behaviors that lower heart rate.",
          "is\_correct": true,
          "explanation": "Meditation was observed rather than randomly assigned. Differences in exercise, diet, health status, stress, or other characteristics could help explain the observed heart-rate difference. The study establishes an association but does not, by itself, establish causation."
        },
        {
          "id": "C",
          "text": "Yes, provided the sample size of adults was sufficiently large.",
          "is\_correct": false,
          "explanation": "Large sample size reduces sampling error but does not eliminate confounding in observational studies.",
          "misconception\_id": "Q18-M02"
        },
        {
          "id": "D",
          "text": "No, because heart rate is a continuous variable and cannot be analyzed causally.",
          "is\_correct": false,
          "explanation": "Continuous outcomes, such as resting heart rate, can be used in causal studies. Whether a causal conclusion is warranted depends on the design, assumptions, and evidence, not whether the outcome is continuous.",
          "misconception\_id": "Q18-M03"
        }
      ],
      "review": {
        "title": "Evaluating causal claims in observational studies",
        "learning\_objective": "Explain why self-selection in observational studies prevents causal inference",
        "related\_concepts": \[
          "Self-selection bias",
          "Confounding variables",
          "Observational study limitations",
          "Causality"
        ]
      }
    },
    {
      "id": 19,
      "topic": "Generalizing results and drawing conclusions",
      "question": "A medical researcher recruits 100 adult volunteers with insomnia from a single local sleep clinic. She randomly assigns 50 volunteers to a new sleep therapy and 50 to a standard therapy. The new therapy produces a statistically significant improvement in sleep duration. What conclusions can be validly drawn?",
      "choices": \[
        {
          "id": "A",
          "text": "The new therapy causes improved sleep, and this conclusion can be generalized to all adults with insomnia globally.",
          "is\_correct": false,
          "explanation": "Random assignment supports a treatment-effect interpretation within the study, assuming good implementation. Recruitment from volunteers at one clinic does not justify generalizing automatically to all adults with insomnia worldwide.",
          "misconception\_id": "Q19-M01"
        },
        {
          "id": "B",
          "text": "The randomized comparison supports a causal conclusion for the volunteers studied, but extending the finding to all adults with insomnia is not justified by this sample alone.",
          "is\_correct": true,
          "explanation": "Random assignment supports a causal comparison between therapies among the volunteers, subject to normal design and analysis assumptions. Because they came from one clinic and were not randomly sampled from all adults with insomnia, broad population generalization is not established. Applicability to similar patients requires further judgment and evidence."
        },
        {
          "id": "C",
          "text": "No causal conclusion can be made because participants volunteered rather than being randomly selected.",
          "is\_correct": false,
          "explanation": "Random selection and random assignment serve different purposes. Even with volunteers, random assignment can support causal conclusions about the randomized treatment comparison within the study.",
          "misconception\_id": "Q19-M02"
        },
        {
          "id": "D",
          "text": "Neither causation nor generalizability can be claimed.",
          "is\_correct": false,
          "explanation": "The lack of a probability sample limits generalization, but random assignment can still support a causal conclusion about the treatment comparison within the experiment, if other design assumptions hold.",
          "misconception\_id": "Q19-M03"
        }
      ],
      "review": {
        "title": "Scope of inference: Random assignment vs random selection",
        "learning\_objective": "Determine the scope of inference for cause-and-effect vs generalizability based on experimental design",
        "related\_concepts": \[
          "Scope of inference",
          "Internal validity",
          "External validity",
          "Generalizability"
        ]
      }
    },
    {
      "id": 20,
      "topic": "Generalizing results and drawing conclusions",
      "question": "A researcher selects a Simple Random Sample of high school seniors nationwide and observes that students who participate in music programs have significantly higher average SAT scores. Which combination of inferences is justified?",
      "choices": \[
        {
          "id": "A",
          "text": "Causation: Yes; Generalizability: Yes.",
          "is\_correct": false,
          "explanation": "A nationwide simple random sample provides a basis for population inference, subject to nonresponse and measurement limitations. Music participation was observed rather than assigned, so this association alone does not establish a causal effect.",
          "misconception\_id": "Q20-M01"
        },
        {
          "id": "B",
          "text": "Causation: No; Generalizability: Yes.",
          "is\_correct": true,
          "explanation": "A simple random sample of nationwide high school seniors supports inferences about that population, assuming an appropriate sampling frame, adequate response, and valid measurement. Without random assignment or other sufficient causal evidence, the observed difference in SAT scores does not establish that music programs cause higher scores."
        },
        {
          "id": "C",
          "text": "Causation: Yes; Generalizability: No.",
          "is\_correct": false,
          "explanation": "Confuses the role of random sampling (generalizability) with random assignment (causation).",
          "misconception\_id": "Q20-M02"
        },
        {
          "id": "D",
          "text": "Causation: No; Generalizability: No.",
          "is\_correct": false,
          "explanation": "A nationwide simple random sample can support generalization to the population from which it was selected, although this is not automatic if nonresponse or other biases are present.",
          "misconception\_id": "Q20-M03"
        }
      ],
      "review": {
        "title": "Scope of inference in sample surveys",
        "learning\_objective": "Distinguish between population generalizability and causal inference in observational studies",
        "related\_concepts": \[
          "Scope of inference",
          "Random selection",
          "Observational study",
          "Generalizability"
        ]
      }
    }
  ]
}
```

