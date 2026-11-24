```json
{
  "unit": 3,
  "unit_name": "Summarizing quantitative data",
  "questions": [
    {
      "id": 1,
      "topic": "Measuring center in quantitative data",
      "question": "A local non-profit has 9 full-time employees earning salaries between $40,000 and $60,000, and 1 executive director earning $450,000. Which measure of center best represents a 'typical' employee salary at this organization, and why?",
      "choices": [
        {
          "id": "A",
          "text": "The mean, because it incorporates every single salary in the organization to give a true mathematical average.",
          "is_correct": false,
          "explanation": "Assumes that using all data values automatically makes a summary statistic representative, ignoring how extreme outliers pull the arithmetic mean away from the bulk of the data.",
          "misconception_id": "Q01-M01"
        },
        {
          "id": "B",
          "text": "The median, because it is resistant to the extreme upper outlier and reflects the middle of the majority of salaries.",
          "is_correct": true,
          "explanation": "The distribution of salaries is strongly skewed to the right due to the executive director's high salary. Because the median depends only on the middle position of ordered data, it is resistant to outliers and better reflects a typical salary."
        },
        {
          "id": "C",
          "text": "The mode, because in any skewed distribution, the most frequent value is always equal to the median.",
          "is_correct": false,
          "explanation": "Falsely believes that mode and median are always identical in skewed distributions, and overlooks that continuous or distinct salary data may not even have a meaningful mode.",
          "misconception_id": "Q01-M02"
        },
        {
          "id": "D",
          "text": "Either the mean or the median, because both measures remain unchanged when a single extreme value is present.",
          "is_correct": false,
          "explanation": "Incorrectly attributes the resistance property of the median to the mean as well, failing to recognize the sensitivity of the mean to extreme values.",
          "misconception_id": "Q01-M03"
        }
      ],
      "review": {
        "title": "Choosing the appropriate measure of center",
        "learning_objective": "Select between mean and median based on distribution shape and the presence of outliers",
        "related_concepts": [
          "Measures of center",
          "Resistance to outliers",
          "Skewed distributions",
          "Median",
          "Mean"
        ]
      }
    },
    {
      "id": 2,
      "topic": "Measuring center in quantitative data",
      "question": "A dot plot of 15 quiz scores is balanced like a seesaw on a fulcrum placed at the mean score of 75. If one student whose score was 80 retakes the quiz and scores 95, how must the fulcrum move to keep the distribution balanced?",
      "choices": [
        {
          "id": "A",
          "text": "It must move to the right by 1 point, because the total sum of deviations from the mean must remain zero.",
          "is_correct": true,
          "explanation": "The mean is the physical balance point of a distribution where the sum of signed distances (deviations) to the left equals the sum of signed distances to the right. Increasing one of 15 scores by 15 points shifts the balance point right by 15 / 15 = 1 point."
        },
        {
          "id": "B",
          "text": "It stays at 75, because the number of data points on the right side of the fulcrum did not change.",
          "is_correct": false,
          "explanation": "Confuses the mean (which weights values by their distance from the center) with the median (which depends only on the count of observations on each side).",
          "misconception_id": "Q02-M01"
        },
        {
          "id": "C",
          "text": "It must move to the right by 15 points, matching the exact increase in the student's score.",
          "is_correct": false,
          "explanation": "Fails to account for the sample size (n = 15) sharing the change in total sum, assuming a 1-to-1 shift between a single data point and the mean.",
          "misconception_id": "Q02-M02"
        },
        {
          "id": "D",
          "text": "It must move to the left, to compensate for the heavier weight added to the right side of the seesaw.",
          "is_correct": false,
          "explanation": "Reverses the physical intuition of a balance point, thinking the fulcrum moves away from added weight rather than toward it.",
          "misconception_id": "Q02-M03"
        }
      ],
      "review": {
        "title": "Mean as the balance point of a distribution",
        "learning_objective": "Interpret the arithmetic mean conceptually as the physical balance point of a data distribution",
        "related_concepts": [
          "Mean as balance point",
          "Deviations from the mean",
          "Dot plots",
          "Arithmetic mean"
        ]
      }
    },
    {
      "id": 3,
      "topic": "More on mean and median",
      "question": "A distribution of household commute times in a large city is unimodal and strongly skewed to the right. Which statement must be true about the relationship between the mean and the median of these commute times?",
      "choices": [
        {
          "id": "A",
          "text": "The median is greater than the mean because most households have shorter commute times.",
          "is_correct": false,
          "explanation": "Inverts the direction of skew impact, thinking that a high concentration of low values pulls the mean down below the median rather than the long right tail pulling the mean up.",
          "misconception_id": "Q03-M01"
        },
        {
          "id": "B",
          "text": "The mean and the median are approximately equal because the distribution has only one peak.",
          "is_correct": false,
          "explanation": "Conflates unimodality (having a single peak) with symmetry, assuming any single-peaked distribution has equal mean and median.",
          "misconception_id": "Q03-M02"
        },
        {
          "id": "C",
          "text": "The mean is greater than the median because the unusually long commute times in the right tail pull the mean upward.",
          "is_correct": true,
          "explanation": "In a right-skewed distribution, extreme values in the long right tail exert strong leverage on the arithmetic mean, pulling it to the right of the median."
        },
        {
          "id": "D",
          "text": "The relationship cannot be determined without knowing the exact sample size.",
          "is_correct": false,
          "explanation": "Incorrectly assumes that the directional ordering of mean and median in a clearly skewed distribution depends on sample size rather than the asymmetry of the distribution.",
          "misconception_id": "Q03-M03"
        }
      ],
      "review": {
        "title": "Comparing mean and median in skewed distributions",
        "learning_objective": "Determine the relative positions of the mean and median from the skewness of a distribution",
        "related_concepts": [
          "Skewed distributions",
          "Mean vs. median",
          "Right-skewed distribution",
          "Distribution shape"
        ]
      }
    },
    {
      "id": 4,
      "topic": "More on mean and median",
      "question": "A dataset consists of 21 distinct test scores. Suppose the highest score in the dataset is accidentally recorded as 980 instead of 98. How do the mean and the median change as a result of this data-entry error?",
      "choices": [
        {
          "id": "A",
          "text": "The mean increases substantially, while the median stays exactly the same.",
          "is_correct": true,
          "explanation": "Changing the largest value in an ordered list of 21 distinct scores to an even larger number does not change which value sits in the 11th (middle) position, so the median is unchanged. However, the sum increases by 882, increasing the mean by 42 points."
        },
        {
          "id": "B",
          "text": "Both the mean and the median increase, though the mean increases by a larger amount.",
          "is_correct": false,
          "explanation": "Believes that making an extreme value even more extreme shifts the median slightly toward the outlier.",
          "misconception_id": "Q04-M01"
        },
        {
          "id": "C",
          "text": "The mean increases substantially, and the median shifts up by one position to the 12th score.",
          "is_correct": false,
          "explanation": "Confuses modifying an existing maximum value with adding a new observation to the dataset, which would shift the median's index.",
          "misconception_id": "Q04-M02"
        },
        {
          "id": "D",
          "text": "Neither changes immediately because 980 is an outlier and is automatically excluded from summary calculations.",
          "is_correct": false,
          "explanation": "Falsely assumes that statistical formulas automatically filter out outliers without human intervention.",
          "misconception_id": "Q04-M03"
        }
      ],
      "review": {
        "title": "Impact of increasing an outlier on mean and median",
        "learning_objective": "Predict how modifying an extreme value affects the mean and median of a dataset",
        "related_concepts": [
          "Outliers",
          "Resistance to outliers",
          "Mean",
          "Median"
        ]
      }
    },
    {
      "id": 5,
      "topic": "More on mean and median",
      "question": "A teacher decides to add 5 bonus points to every student's exam score in a class of 30 students. Which of the following accurately describes what happens to the mean and the median of the class scores?",
      "choices": [
        {
          "id": "A",
          "text": "The mean increases by 5 points, while the median remains unchanged because the middle student's rank did not change.",
          "is_correct": false,
          "explanation": "Confuses rank order with numerical value, overlooking that the value at the middle rank also had 5 points added to it.",
          "misconception_id": "Q05-M01"
        },
        {
          "id": "B",
          "text": "Both the mean and the median increase by 5 points.",
          "is_correct": true,
          "explanation": "Adding a constant c to every observation shifts the entire distribution rigidly by c units, increasing every measure of position (including both the mean and the median) by c."
        },
        {
          "id": "C",
          "text": "The mean increases by 150 points (30 times 5), while the median increases by 5 points.",
          "is_correct": false,
          "explanation": "Confuses the change in the total sum of all scores (30 * 5 = 150) with the change in the average score per student.",
          "misconception_id": "Q05-M02"
        },
        {
          "id": "D",
          "text": "Neither the mean nor the median changes because adding the same constant to everyone preserves relative differences.",
          "is_correct": false,
          "explanation": "Confuses measures of center (which shift when a constant is added) with measures of spread (such as range, IQR, and standard deviation, which remain unchanged).",
          "misconception_id": "Q05-M03"
        }
      ],
      "review": {
        "title": "Effects of shifting a dataset on measures of center",
        "learning_objective": "Determine how adding a constant to every data value affects the mean and median",
        "related_concepts": [
          "Data transformations",
          "Shifting data",
          "Measures of center",
          "Mean",
          "Median"
        ]
      }
    },
    {
      "id": 6,
      "topic": "Interquartile range (IQR)",
      "question": "Two datasets, Set X and Set Y, have the exact same median of 50 and the exact same overall range of 40. However, Set X has an interquartile range (IQR) of 6, while Set Y has an IQR of 28. What does this tell you about how the two distributions differ?",
      "choices": [
        {
          "id": "A",
          "text": "Set X has more outliers than Set Y because its central spread is much smaller than its total range.",
          "is_correct": false,
          "explanation": "Overgeneralizes that a small IQR relative to the range guarantees multiple outliers, rather than recognizing it simply means the middle 50% is tightly clustered while at least one extreme value exists near the ends.",
          "misconception_id": "Q06-M01"
        },
        {
          "id": "B",
          "text": "The middle 50% of values in Set X are clustered much more tightly around the center than the middle 50% of values in Set Y.",
          "is_correct": true,
          "explanation": "The IQR (Q3 - Q1) measures the span of the middle half of the ordered data. A smaller IQR indicates that the central 50% of observations are concentrated within a narrower interval."
        },
        {
          "id": "C",
          "text": "Set Y contains more data points than Set X, which causes the distance between its quartiles to widen.",
          "is_correct": false,
          "explanation": "Confuses sample size with variability, assuming that a larger IQR implies a larger number of observations.",
          "misconception_id": "Q06-M02"
        },
        {
          "id": "D",
          "text": "Set X is symmetric while Set Y must be heavily skewed.",
          "is_correct": false,
          "explanation": "Confuses the magnitude of spread (IQR) with the symmetry or skewness of a distribution; both datasets could be perfectly symmetric.",
          "misconception_id": "Q06-M03"
        }
      ],
      "review": {
        "title": "Interpreting the interquartile range (IQR)",
        "learning_objective": "Compare the spread of the central half of distributions using the interquartile range",
        "related_concepts": [
          "Interquartile range (IQR)",
          "Quartiles",
          "Measures of spread",
          "Range"
        ]
      }
    },
    {
      "id": 7,
      "topic": "Interquartile range (IQR)",
      "question": "Why is the interquartile range (IQR) generally preferred over the range when comparing the variability of datasets that contain extreme outliers?",
      "choices": [
        {
          "id": "A",
          "text": "The IQR uses every data value in its calculation, whereas the range only uses two values.",
          "is_correct": false,
          "explanation": "Falsely attributes the property of using all observations (characteristic of standard deviation or MAD) to the IQR, which actually relies only on Q1 and Q3.",
          "misconception_id": "Q07-M01"
        },
        {
          "id": "B",
          "text": "The range cannot be calculated if a dataset has negative values or outliers.",
          "is_correct": false,
          "explanation": "Holds a false procedural belief that extreme or negative values prevent computing Max - Min.",
          "misconception_id": "Q07-M02"
        },
        {
          "id": "C",
          "text": "The IQR measures the spread of the middle 50% of the data, ignoring the lowest 25% and highest 25% where outliers reside.",
          "is_correct": true,
          "explanation": "Because the range (Max - Min) is determined solely by the two most extreme points, a single outlier can inflate it dramatically. The IQR focuses on Q3 - Q1, making it resistant to extreme values in the tails."
        },
        {
          "id": "D",
          "text": "The IQR is always larger than the range, providing a more conservative estimate of variability.",
          "is_correct": false,
          "explanation": "Reverses the mathematical inequality between IQR and range; since Q1 >= Min and Q3 <= Max, the IQR can never exceed the range.",
          "misconception_id": "Q07-M03"
        }
      ],
      "review": {
        "title": "Comparing range and interquartile range (IQR)",
        "learning_objective": "Explain why the IQR is resistant to outliers compared to the range",
        "related_concepts": [
          "Interquartile range (IQR)",
          "Range",
          "Resistance to outliers",
          "Measures of spread"
        ]
      }
    },
    {
      "id": 8,
      "topic": "Variance and standard deviation of a population",
      "question": "Without doing any calculations, which of the following populations of 5 numbers has the largest standard deviation?",
      "choices": [
        {
          "id": "A",
          "text": "{100, 100, 100, 100, 100}",
          "is_correct": false,
          "explanation": "Confuses large magnitude of data values with large variability; identical values have zero deviation from the mean, so the standard deviation is 0.",
          "misconception_id": "Q08-M01"
        },
        {
          "id": "B",
          "text": "{10, 12, 14, 16, 18}",
          "is_correct": false,
          "explanation": "Selects a evenly spaced dataset with moderate spread (deviations of 0, 2, and 4 from the mean of 14), overlooking a dataset whose points lie much farther from its center.",
          "misconception_id": "Q08-M02"
        },
        {
          "id": "C",
          "text": "{1, 1, 10, 19, 19}",
          "is_correct": true,
          "explanation": "Standard deviation measures typical distance from the mean (here, 10). Four of the five points in {1, 1, 10, 19, 19} are 9 units away from the mean, giving much larger squared deviations than any other option."
        },
        {
          "id": "D",
          "text": "{1, 9, 10, 11, 19}",
          "is_correct": false,
          "explanation": "Judges spread solely by the minimum and maximum (1 and 19), ignoring that the inner points (9 and 11) are clustered tightly near the mean of 10.",
          "misconception_id": "Q08-M03"
        }
      ],
      "review": {
        "title": "Conceptual understanding of standard deviation",
        "learning_objective": "Compare standard deviations across datasets by evaluating how far observations lie from the mean",
        "related_concepts": [
          "Standard deviation",
          "Deviations from the mean",
          "Variability",
          "Measures of spread"
        ]
      }
    },
    {
      "id": 9,
      "topic": "Variance and standard deviation of a population",
      "question": "In the formula for population variance, why do we square the deviations from the mean, $(x_i - \\mu)^2$, before summing them?",
      "choices": [
        {
          "id": "A",
          "text": "Because without squaring, positive and negative deviations from the mean always sum to zero, cancelling each other out.",
          "is_correct": true,
          "explanation": "Because the mean is the balance point of the distribution, the sum of signed deviations is always identically zero. Squaring makes all terms non-negative (and weights larger deviations more heavily) so spread can be measured."
        },
        {
          "id": "B",
          "text": "Because squaring ensures that the variance has the exact same units of measurement as the original data.",
          "is_correct": false,
          "explanation": "Confuses variance with standard deviation; squaring actually produces squared units, which is why we take the square root at the end to get standard deviation.",
          "misconception_id": "Q09-M01"
        },
        {
          "id": "C",
          "text": "Because squaring eliminates the influence of outliers on the measure of spread.",
          "is_correct": false,
          "explanation": "Believes the opposite of what squaring does; squaring actually amplifies large deviations, making variance and standard deviation highly sensitive to outliers.",
          "misconception_id": "Q09-M02"
        },
        {
          "id": "D",
          "text": "Because negative data values cannot be subtracted from the mean without first squaring them.",
          "is_correct": false,
          "explanation": "Holds an arithmetic misconception that subtraction requires positive numbers.",
          "misconception_id": "Q09-M03"
        }
      ],
      "review": {
        "title": "Rationale behind squared deviations in variance",
        "learning_objective": "Explain why deviations from the mean are squared when computing variance",
        "related_concepts": [
          "Variance",
          "Deviations from the mean",
          "Standard deviation",
          "Sum of squares"
        ]
      }
    },
    {
      "id": 10,
      "topic": "Variance and standard deviation of a population",
      "question": "A botanist measures the heights (in centimeters) of all 400 trees in a small orchard and finds a population mean of $\\mu = 250\\text{ cm}$ and a population standard deviation of $\\sigma = 15\\text{ cm}$. What is the best conceptual interpretation of $\\sigma = 15\\text{ cm}$?",
      "choices": [
        {
          "id": "A",
          "text": "Every tree in the orchard has a height between 235 cm and 265 cm.",
          "is_correct": false,
          "explanation": "Confuses standard deviation with the half-range, wrongly assuming no data points can fall more than one standard deviation away from the mean.",
          "misconception_id": "Q10-M01"
        },
        {
          "id": "B",
          "text": "The difference between the tallest tree and the shortest tree in the orchard is 15 cm.",
          "is_correct": false,
          "explanation": "Confuses standard deviation with the range (maximum minus minimum).",
          "misconception_id": "Q10-M02"
        },
        {
          "id": "C",
          "text": "The tree heights typically vary by about 15 cm from the mean height of 250 cm.",
          "is_correct": true,
          "explanation": "Standard deviation represents a typical or representative distance of observations from the mean, expressed in the original units (cm)."
        },
        {
          "id": "D",
          "text": "Half of the trees in the orchard are within 15 cm of the mean height.",
          "is_correct": false,
          "explanation": "Confuses one standard deviation around the mean with the interquartile range (which captures the middle 50% of ordered values).",
          "misconception_id": "Q10-M03"
        }
      ],
      "review": {
        "title": "Interpreting standard deviation in context",
        "learning_objective": "Interpret standard deviation as the typical distance of data values from the mean",
        "related_concepts": [
          "Standard deviation",
          "Interpreting variability",
          "Population parameters",
          "Measures of spread"
        ]
      }
    },
    {
      "id": 11,
      "topic": "Variance and standard deviation of a sample",
      "question": "A researcher collects a random sample of $n = 10$ batteries from a factory production line to estimate the variability in battery life across the entire factory. Which symbol and formula denominator should the researcher use?",
      "choices": [
        {
          "id": "A",
          "text": "Sample standard deviation $s$, dividing the sum of squared deviations by $n - 1 = 9$.",
          "is_correct": true,
          "explanation": "Because the data represent a sample used to estimate a population parameter, sample standard deviation (s) is appropriate, and Bessel's correction (dividing by n - 1) corrects for the tendency of sample deviations around the sample mean to underestimate true population variance."
        },
        {
          "id": "B",
          "text": "Population standard deviation $\\sigma$, dividing the sum of squared deviations by $n = 10$.",
          "is_correct": false,
          "explanation": "Treats a random sample as if it were the entire population, using population notation and a biased divisor for estimation.",
          "misconception_id": "Q11-M01"
        },
        {
          "id": "C",
          "text": "Sample standard deviation $s$, dividing the sum of squared deviations by $n = 10$ because all 10 sampled values were measured.",
          "is_correct": false,
          "explanation": "Assumes that because every element in the sample was measured, dividing by n gives an unbiased estimate of the population variance.",
          "misconception_id": "Q11-M02"
        },
        {
          "id": "D",
          "text": "Population standard deviation $\\sigma$, dividing the sum of squared deviations by $n - 1 = 9$.",
          "is_correct": false,
          "explanation": "Mixes population parameter notation with the sample degrees-of-freedom divisor.",
          "misconception_id": "Q11-M03"
        }
      ],
      "review": {
        "title": "Distinguishing sample and population standard deviation",
        "learning_objective": "Identify when to use sample standard deviation (s) versus population standard deviation (sigma) and their respective denominators",
        "related_concepts": [
          "Sample standard deviation",
          "Population standard deviation",
          "Degrees of freedom",
          "Sample vs. population"
        ]
      }
    },
    {
      "id": 12,
      "topic": "More on standard deviation",
      "question": "When computing sample variance $s^2$ from a random sample, why do we divide the sum of squared deviations from the sample mean $\\bar{x}$ by $n - 1$ instead of $n$?",
      "choices": [
        {
          "id": "A",
          "text": "Because one data point in every sample is always an outlier that needs to be removed.",
          "is_correct": false,
          "explanation": "Misinterprets n - 1 as physically discarding one outlier observation rather than adjusting the divisor for degrees of freedom.",
          "misconception_id": "Q12-M01"
        },
        {
          "id": "B",
          "text": "Because sample points tend to cluster closer to their own sample mean $\\bar{x}$ than to the true population mean $\\mu$, so dividing by $n$ systematically underestimates the population variance.",
          "is_correct": true,
          "explanation": "The sample mean minimizes the sum of squared deviations for that specific sample, making the sum of squared deviations around x-bar smaller than around the true population mean mu. Dividing by n - 1 inflates the estimate just enough to make sample variance unbiased."
        },
        {
          "id": "C",
          "text": "Because dividing by $n$ would make the sample standard deviation larger than the population standard deviation.",
          "is_correct": false,
          "explanation": "Reverses the algebraic effect of decreasing the denominator (dividing by n produces a smaller quotient than dividing by n - 1) and reverses the direction of bias.",
          "misconception_id": "Q12-M02"
        },
        {
          "id": "D",
          "text": "Because a sample of size $n$ only contains $n - 1$ numbers once the mean is subtracted.",
          "is_correct": false,
          "explanation": "Confuses the constraint that deviations sum to zero (leaving n - 1 independent pieces of information) with losing a data point during subtraction.",
          "misconception_id": "Q12-M03"
        }
      ],
      "review": {
        "title": "Intuition behind dividing by n - 1 in sample variance",
        "learning_objective": "Explain why dividing by n - 1 produces an unbiased estimate of population variance",
        "related_concepts": [
          "Unbiased estimator",
          "Sample variance",
          "Degrees of freedom",
          "Bessel's correction"
        ]
      }
    },
    {
      "id": 13,
      "topic": "Box and whisker plots",
      "question": "Consider a box plot where the right whisker is much longer than the left whisker, and the median line inside the box is closer to $Q_1$ than to $Q_3$. Which statement is true about the distribution?",
      "choices": [
        {
          "id": "A",
          "text": "There are many more data points in the upper 25% of the distribution than in the lower 25%.",
          "is_correct": false,
          "explanation": "Confuses visual length on a box plot with frequency/count of observations; by definition, each of the four sections of a box plot contains approximately 25% of the data.",
          "misconception_id": "Q13-M01"
        },
        {
          "id": "B",
          "text": "The distribution is skewed to the right, with the upper 50% of values spread out over a wider interval than the lower 50%.",
          "is_correct": true,
          "explanation": "Each quartile section holds 25% of the data. Longer intervals between the median and Q3 and between Q3 and the maximum show that the upper half of observations are stretched across a wider range of values, indicating right skewness."
        },
        {
          "id": "C",
          "text": "The distribution is skewed to the left because the values on the left side are densely packed together.",
          "is_correct": false,
          "explanation": "Defines skewness by where the data are most concentrated (the peak) rather than the direction of the stretched tail.",
          "misconception_id": "Q13-M02"
        },
        {
          "id": "D",
          "text": "The mean of the distribution must be located at the exact center of the box.",
          "is_correct": false,
          "explanation": "Assumes box plots display the mean at the geometric midpoint of the box, whereas box plots display the five-number summary (Min, Q1, Median, Q3, Max) and not the mean.",
          "misconception_id": "Q13-M03"
        }
      ],
      "review": {
        "title": "Interpreting shape and density from box plots",
        "learning_objective": "Infer skewness and relative concentration of data from the lengths of sections in a box plot",
        "related_concepts": [
          "Box plots",
          "Five-number summary",
          "Skewed distributions",
          "Quartiles"
        ]
      }
    },
    {
      "id": 14,
      "topic": "Box and whisker plots",
      "question": "Two classes, Class A ($n = 24$ students) and Class B ($n = 120$ students), take the same standardized test. Their box plots look identical, with the exact same minimum, $Q_1$, median, $Q_3$, and maximum. Which conclusion is valid?",
      "choices": [
        {
          "id": "A",
          "text": "Class A and Class B have the exact same mean score and standard deviation.",
          "is_correct": false,
          "explanation": "Assumes identical five-number summaries guarantee identical means and standard deviations, overlooking that individual values within each quartile can be arranged differently.",
          "misconception_id": "Q14-M01"
        },
        {
          "id": "B",
          "text": "Class B has five times as many students scoring above the median as Class A does.",
          "is_correct": true,
          "explanation": "In both classes, 50% of students score above the median. Since Class B has 120 students (60 above the median) and Class A has 24 students (12 above the median), Class B has five times as many students in that upper half."
        },
        {
          "id": "C",
          "text": "Both classes must have the exact same number of students scoring in the interquartile range.",
          "is_correct": false,
          "explanation": "Confuses equal proportions (50% of each class) with equal raw counts of individuals.",
          "misconception_id": "Q14-M02"
        },
        {
          "id": "D",
          "text": "Both distributions must be unimodal and bell-shaped.",
          "is_correct": false,
          "explanation": "Overinterprets box plots, which hide modality (peaks and gaps) and can make bimodal or uniform distributions look symmetric.",
          "misconception_id": "Q14-M03"
        }
      ],
      "review": {
        "title": "Comparing box plots of different sample sizes",
        "learning_objective": "Distinguish between proportions and counts when comparing box plots from groups of different sizes",
        "related_concepts": [
          "Box plots",
          "Comparing distributions",
          "Quartiles",
          "Proportions vs. counts"
        ]
      }
    },
    {
      "id": 15,
      "topic": "Box and whisker plots",
      "question": "A dataset of daily rainfall amounts has $Q_1 = 2\\text{ mm}$ and $Q_3 = 10\\text{ mm}$. Using the standard $1.5 \\times \\text{IQR}$ rule, what is the threshold above which a daily rainfall measurement is classified as a high outlier?",
      "choices": [
        {
          "id": "A",
          "text": "12 mm, because $1.5 \\times (10 - 2) = 12$.",
          "is_correct": false,
          "explanation": "Calculates 1.5 * IQR correctly (12 mm), but forgets to add that distance onto Q3 to establish the upper fence.",
          "misconception_id": "Q15-M01"
        },
        {
          "id": "B",
          "text": "22 mm, because outliers lie more than $1.5 \\times \\text{IQR}$ above $Q_3$.",
          "is_correct": true,
          "explanation": "The IQR is Q3 - Q1 = 10 - 2 = 8 mm. According to the 1.5 * IQR rule, the upper fence is Q3 + 1.5 * IQR = 10 + 1.5(8) = 10 + 12 = 22 mm."
        },
        {
          "id": "C",
          "text": "15 mm, because the upper fence is $1.5 \\times Q_3$.",
          "is_correct": false,
          "explanation": "Multiplies the third quartile directly by 1.5 instead of multiplying the interquartile range by 1.5 and adding it to Q3.",
          "misconception_id": "Q15-M02"
        },
        {
          "id": "D",
          "text": "18 mm, because outliers lie $1.5 \\times \\text{IQR}$ above the median of 6 mm.",
          "is_correct": false,
          "explanation": "Adds 1.5 * IQR to the midpoint/median rather than to the third quartile (Q3).",
          "misconception_id": "Q15-M03"
        }
      ],
      "review": {
        "title": "Identifying outliers with the 1.5 x IQR rule",
        "learning_objective": "Apply the 1.5 x IQR rule to determine outlier boundaries from quartiles",
        "related_concepts": [
          "Outliers",
          "1.5 x IQR rule",
          "Interquartile range (IQR)",
          "Quartiles"
        ]
      }
    },
    {
      "id": 16,
      "topic": "Other measures of spread",
      "question": "How does the Mean Absolute Deviation (MAD) conceptually differ from the standard deviation when measuring the spread of a dataset?",
      "choices": [
        {
          "id": "A",
          "text": "MAD measures distances from the median, whereas standard deviation measures distances from the mean.",
          "is_correct": false,
          "explanation": "Confuses Mean Absolute Deviation with median-based statistics; MAD measures absolute deviations from the arithmetic mean.",
          "misconception_id": "Q16-M01"
        },
        {
          "id": "B",
          "text": "MAD takes the simple average of the absolute distances from the mean, whereas standard deviation squares those distances first, giving disproportionately greater weight to extreme values.",
          "is_correct": true,
          "explanation": "MAD computes the arithmetic average of |x_i - mean|, treating every unit of distance linearly. Standard deviation averages squared deviations before taking a square root, penalizing large deviations more heavily."
        },
        {
          "id": "C",
          "text": "MAD can be negative if most data points lie below the mean, whereas standard deviation is always positive.",
          "is_correct": false,
          "explanation": "Forgets that absolute values are always non-negative, so MAD can never be negative.",
          "misconception_id": "Q16-M02"
        },
        {
          "id": "D",
          "text": "MAD is always larger than the standard deviation for any dataset with variability.",
          "is_correct": false,
          "explanation": "Reverses the mathematical relationship (Jensen's inequality); because squaring emphasizes larger deviations, standard deviation is always greater than or equal to MAD.",
          "misconception_id": "Q16-M03"
        }
      ],
      "review": {
        "title": "Comparing Mean Absolute Deviation (MAD) and standard deviation",
        "learning_objective": "Contrast how MAD and standard deviation weight deviations from the mean",
        "related_concepts": [
          "Mean absolute deviation (MAD)",
          "Standard deviation",
          "Deviations from the mean",
          "Measures of spread"
        ]
      }
    },
    {
      "id": 17,
      "topic": "Other measures of spread",
      "question": "A weather station records hourly temperatures in degrees Celsius for 24 hours. Later, all 24 temperatures are converted to degrees Fahrenheit using $F = 1.8C + 32$. How do the range and the IQR of the temperatures change after this conversion?",
      "choices": [
        {
          "id": "A",
          "text": "Both the range and the IQR are multiplied by 1.8, and then 32 is added to each.",
          "is_correct": false,
          "explanation": "Applies the additive shift (+32) to measures of spread, failing to recognize that shifting all values upward leaves distances between values unchanged.",
          "misconception_id": "Q17-M01"
        },
        {
          "id": "B",
          "text": "Both the range and the IQR are multiplied by 1.8, and the +32 shift has no effect on either of them.",
          "is_correct": true,
          "explanation": "Measures of spread measure distances between positions in a distribution. Multiplying every value by 1.8 stretches all distances by a factor of 1.8, whereas adding 32 translates every point equally without changing distances."
        },
        {
          "id": "C",
          "text": "The range is multiplied by 1.8, while the IQR remains unchanged because quartiles are resistant to linear transformations.",
          "is_correct": false,
          "explanation": "Confuses resistance to outliers with invariance under rescaling; quartiles rescale just like all other data values.",
          "misconception_id": "Q17-M02"
        },
        {
          "id": "D",
          "text": "Neither the range nor the IQR changes because the underlying physical temperatures did not change.",
          "is_correct": false,
          "explanation": "Fails to recognize that summary statistics carry the measurement units of the recorded numbers, so changing scale from Celsius to Fahrenheit changes numerical spread.",
          "misconception_id": "Q17-M03"
        }
      ],
      "review": {
        "title": "Effects of linear transformations on measures of spread",
        "learning_objective": "Determine how multiplying and adding constants affects measures of spread such as range and IQR",
        "related_concepts": [
          "Data transformations",
          "Rescaling data",
          "Shifting data",
          "Range",
          "Interquartile range (IQR)"
        ]
      }
    },
    {
      "id": 18,
      "topic": "More on mean and median",
      "question": "A basketball player has a mean of 18 points per game across 10 games. In her 11th game, she scores 18 points. What happens to her mean and standard deviation after the 11th game?",
      "choices": [
        {
          "id": "A",
          "text": "The mean stays at 18 points, and the standard deviation decreases because a new observation with zero deviation from the mean was added.",
          "is_correct": true,
          "explanation": "Adding a value equal to the current mean leaves the mean unchanged. Because this new value has a squared deviation of (18 - 18)^2 = 0, the sum of squared deviations stays the same while the denominator increases, lowering the standard deviation."
        },
        {
          "id": "B",
          "text": "Both the mean and the standard deviation stay exactly the same because the new score matches the average.",
          "is_correct": false,
          "explanation": "Correctly sees that the mean is unchanged, but overlooks that increasing the sample size with a value right at the center reduces average distance from the mean.",
          "misconception_id": "Q18-M01"
        },
        {
          "id": "C",
          "text": "The mean stays at 18 points, and the standard deviation increases because there are now more games in the dataset.",
          "is_correct": false,
          "explanation": "Believes that adding any additional data point automatically increases variability.",
          "misconception_id": "Q18-M02"
        },
        {
          "id": "D",
          "text": "The mean increases slightly because 18 points are added to her total season points.",
          "is_correct": false,
          "explanation": "Confuses an increase in the cumulative sum of points with an increase in the mean per game.",
          "misconception_id": "Q18-M03"
        }
      ],
      "review": {
        "title": "Effect of adding a data point equal to the mean",
        "learning_objective": "Predict how adding an observation at the mean affects both the center and spread of a dataset",
        "related_concepts": [
          "Effects of adding a data point",
          "Mean",
          "Standard deviation",
          "Deviations from the mean"
        ]
      }
    },
    {
      "id": 19,
      "topic": "Variance and standard deviation of a population",
      "question": "When summarizing a dataset that is strongly skewed to the right with several extreme high outliers, which pair of summary statistics provides the most appropriate description of center and spread?",
      "choices": [
        {
          "id": "A",
          "text": "Mean and standard deviation, because they utilize every value in the dataset.",
          "is_correct": false,
          "explanation": "Prioritizes using all values over resistance, ignoring that both the mean and standard deviation are severely distorted by skewness and outliers.",
          "misconception_id": "Q19-M01"
        },
        {
          "id": "B",
          "text": "Median and interquartile range (IQR), because both are resistant to skewness and outliers.",
          "is_correct": true,
          "explanation": "The five-number summary components—specifically the median for center and IQR for spread—are non-parametric order statistics that remain stable despite extreme values in the tails."
        },
        {
          "id": "C",
          "text": "Mean and interquartile range (IQR), so that one measure accounts for outliers while the other ignores them.",
          "is_correct": false,
          "explanation": "Pairs incompatible summaries; standard statistical practice pairs resistant measures together (median and IQR) or non-resistant measures together (mean and standard deviation).",
          "misconception_id": "Q19-M02"
        },
        {
          "id": "D",
          "text": "Median and range, because the median finds the center and the range shows the full extent of the outliers.",
          "is_correct": false,
          "explanation": "Pairs a resistant measure of center with the most outlier-sensitive measure of spread (range).",
          "misconception_id": "Q19-M03"
        }
      ],
      "review": {
        "title": "Matching appropriate measures of center and spread",
        "learning_objective": "Select paired measures of center and spread appropriate for skewed versus symmetric distributions",
        "related_concepts": [
          "Mean and standard deviation vs. median and IQR",
          "Resistance to outliers",
          "Skewed distributions",
          "Summarizing quantitative data"
        ]
      }
    },
    {
      "id": 20,
      "topic": "Measuring center in quantitative data",
      "question": "A histogram of reaction times (in milliseconds) is symmetric and bell-shaped, with a single central peak around 320 ms and no outliers. Which statement best describes the summary statistics of this distribution?",
      "choices": [
        {
          "id": "A",
          "text": "The mean, median, and mode are all approximately equal to 320 ms, and the mean and standard deviation are appropriate summaries.",
          "is_correct": true,
          "explanation": "In a symmetric, unimodal distribution without outliers, the balance point (mean), the middle value (median), and the peak (mode) coincide near the center, making mean and standard deviation ideal summaries."
        },
        {
          "id": "B",
          "text": "The mean is greater than the median because reaction times cannot be negative.",
          "is_correct": false,
          "explanation": "Assumes a lower boundary at zero forces a distribution to be right-skewed even when the histogram is explicitly symmetric.",
          "misconception_id": "Q20-M01"
        },
        {
          "id": "C",
          "text": "The median and IQR must be used instead of the mean and standard deviation because histogram bins hide individual values.",
          "is_correct": false,
          "explanation": "Confuses how data are displayed (binned in a histogram) with the underlying distribution's suitability for mean and standard deviation.",
          "misconception_id": "Q20-M02"
        },
        {
          "id": "D",
          "text": "The standard deviation must be zero because the distribution is symmetric around its peak.",
          "is_correct": false,
          "explanation": "Confuses symmetry around the mean with having no spread around the mean.",
          "misconception_id": "Q20-M03"
        }
      ],
      "review": {
        "title": "Summarizing symmetric, unimodal distributions",
        "learning_objective": "Identify the alignment of mean, median, and mode and select summary measures for symmetric distributions",
        "related_concepts": [
          "Symmetric distributions",
          "Mean, median, and mode",
          "Standard deviation",
          "Distribution shape"
        ]
      }
    }
  ]
}
```