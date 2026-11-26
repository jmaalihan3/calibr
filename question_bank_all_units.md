```json
{
  "title": "StatCal Question Bank — All Units",
  "units": [
    {
      "unit": 1,
      "unit_name": "Analyzing Categorical Data",
      "questions": [
        {
          "id": 1,
          "topic": "Analyzing one categorical variable",
          "question": "A researcher records the primary color of cars in a parking lot. Which type of variable is 'car color', and what is the best way to summarize the distribution?",
          "choices": [
            {
              "id": "A",
              "text": "Quantitative; summarized by the mean and standard deviation.",
              "is_correct": false,
              "explanation": "Confuses qualitative categories with quantitative measures, assuming any data collection automatically results in numerical variables suitable for arithmetic mean.",
              "misconception_id": "Q01-M01"
            },
            {
              "id": "B",
              "text": "Categorical; summarized by frequencies or relative frequencies of each category.",
              "is_correct": true,
              "explanation": "Car color is a categorical (qualitative) variable because it places individuals into categories without numerical ordering. Categorical variables are summarized using counts (frequencies) or proportions/percentages (relative frequencies)."
            },
            {
              "id": "C",
              "text": "Quantitative; summarized by a histogram or stem-and-leaf plot.",
              "is_correct": false,
              "explanation": "Mistakes categorical labels for continuous numerical values that can be plotted on a continuous number line (histogram/stemplot).",
              "misconception_id": "Q01-M02"
            },
            {
              "id": "D",
              "text": "Categorical; summarized by the median and interquartile range.",
              "is_correct": false,
              "explanation": "Correctly identifies the variable type as categorical, but incorrectly applies quantitative summary statistics (median and IQR), assuming ordinal ranking exists where none does.",
              "misconception_id": "Q01-M03"
            }
          ],
          "review": {
            "title": "Identifying and summarizing categorical variables",
            "learning_objective": "Classify a variable as categorical and select appropriate frequency-based summaries",
            "related_concepts": [
              "Categorical variables",
              "Qualitative data",
              "Frequency",
              "Relative frequency"
            ]
          }
        },
        {
          "id": 2,
          "topic": "Analyzing one categorical variable",
          "question": "Why is a bar chart generally preferred over a pie chart for displaying categorical data in statistical communication?",
          "choices": [
            {
              "id": "A",
              "text": "Bar charts can display quantitative variables, while pie charts cannot.",
              "is_correct": false,
              "explanation": "Incorrectly assumes bar charts are meant for quantitative data, confusing bar charts with histograms.",
              "misconception_id": "Q02-M01"
            },
            {
              "id": "B",
              "text": "Pie charts require the categories to have a natural numerical ordering.",
              "is_correct": false,
              "explanation": "Falsely attributes numerical ordering requirements to pie charts, which actually represent unordered categorical divisions of a whole.",
              "misconception_id": "Q02-M02"
            },
            {
              "id": "C",
              "text": "Human visual perception is better at comparing lengths of bars than angles or surface areas of slices.",
              "is_correct": true,
              "explanation": "Visual perception studies show that humans are much more accurate at comparing linear heights/lengths than comparing angles or relative slice areas in pie charts."
            },
            {
              "id": "D",
              "text": "Pie charts can only be used when relative frequencies do not sum to 100%.",
              "is_correct": false,
              "explanation": "Reverses the fundamental rule of pie charts: pie charts strictly require categories to sum to 100% (the whole), whereas non-summing relative frequencies require bar charts.",
              "misconception_id": "Q02-M03"
            }
          ],
          "review": {
            "title": "Comparing bar charts and pie charts",
            "learning_objective": "Explain why bar lengths often support more accurate category comparisons than pie-slice angles",
            "related_concepts": [
              "Bar charts",
              "Pie charts",
              "Graphical comparison",
              "Visual perception"
            ]
          }
        },
        {
          "id": 3,
          "topic": "Analyzing one categorical variable",
          "question": "A survey asked respondents for their preferred brand of smartphone. A bar graph was created, but the vertical axis started at 40% instead of 0%. What effect does this visual representation have?",
          "choices": [
            {
              "id": "A",
              "text": "It correctly highlights the small relative differences without distorting the data.",
              "is_correct": false,
              "explanation": "Believes that zooming in on differences is visually neutral, ignoring how linear visual height perception distorts proportion when the baseline is removed.",
              "misconception_id": "Q03-M01"
            },
            {
              "id": "B",
              "text": "It visually exaggerates differences between categories, making small differences look deceptively large.",
              "is_correct": true,
              "explanation": "Truncating the vertical axis (not starting at zero) distorts the proportional visual height of bars, creating a misleading perception that small differences between categories are vast."
            },
            {
              "id": "C",
              "text": "It converts the categorical variable into a quantitative variable.",
              "is_correct": false,
              "explanation": "Confuses graphical display manipulation with a change in the underlying data variable type.",
              "misconception_id": "Q03-M02"
            },
            {
              "id": "D",
              "text": "It alters the actual calculated relative frequencies of the responses.",
              "is_correct": false,
              "explanation": "Conflates the visual scaling of the graph display with the mathematical calculations of the raw underlying data.",
              "misconception_id": "Q03-M03"
            }
          ],
          "review": {
            "title": "Recognizing misleading bar-chart scales",
            "learning_objective": "Explain how a truncated vertical axis can exaggerate differences in categorical frequencies",
            "related_concepts": [
              "Bar charts",
              "Axis scales",
              "Zero baseline",
              "Misleading graphs"
            ]
          }
        },
        {
          "id": 4,
          "topic": "Analyzing one categorical variable",
          "question": "A student wants to plot data on respondents' favorite sport, where respondents were allowed to choose up to two sports. Which display is appropriate?",
          "choices": [
            {
              "id": "A",
              "text": "A pie chart, because it shows parts of a whole.",
              "is_correct": false,
              "explanation": "Fails to recognize that permitting multiple choices breaks the 'mutually exclusive whole' requirement of pie charts.",
              "misconception_id": "Q04-M01"
            },
            {
              "id": "B",
              "text": "A bar chart, because total percentage can exceed 100% when categories overlap.",
              "is_correct": true,
              "explanation": "When respondents can select multiple categories, those categories are not mutually exclusive. Consequently, the sum of category percentages can exceed 100% if some respondents select more than one option. A bar chart is appropriate because it can display each category's frequency or percentage without requiring the categories to partition a single whole."
            },
            {
              "id": "C",
              "text": "A histogram, because preferred sport is a continuous categorical variable.",
              "is_correct": false,
              "explanation": "Contradicts basic variable taxonomy by treating non-numerical categories as a continuous numerical variable.",
              "misconception_id": "Q04-M02"
            },
            {
              "id": "D",
              "text": "A pie chart, by scaling all percentages down so they total 100%.",
              "is_correct": false,
              "explanation": "Thinks mathematical scaling/normalization can fix a structural violation of mutual exclusivity, which distorts true category proportions relative to total sample size.",
              "misconception_id": "Q04-M03"
            }
          ],
          "review": {
            "title": "Displaying multiple-response categories",
            "learning_objective": "Choose an appropriate categorical display when respondents may select multiple categories",
            "related_concepts": [
              "Multiple-response data",
              "Bar charts",
              "Category frequencies",
              "Non-mutually exclusive categories"
            ]
          }
        },
        {
          "id": 5,
          "topic": "Analyzing one categorical variable",
          "question": "In a bar chart displaying frequency of eye color, what does the height of each bar represent?",
          "choices": [
            {
              "id": "A",
              "text": "The proportion of observations falling into each eye color category.",
              "is_correct": false,
              "explanation": "Confuses raw frequency (count) with relative frequency (proportion/percentage).",
              "misconception_id": "Q05-M01"
            },
            {
              "id": "B",
              "text": "The total count of individuals observed in each eye color category.",
              "is_correct": true,
              "explanation": "In a frequency bar chart, the height corresponds to the raw count (frequency) of individuals in each discrete category. A relative frequency bar chart displays proportions or percentages."
            },
            {
              "id": "C",
              "text": "The average value calculated for each eye color.",
              "is_correct": false,
              "explanation": "Erroneously assumes categorical labels possess numerical values that can yield an arithmetic mean.",
              "misconception_id": "Q05-M02"
            },
            {
              "id": "D",
              "text": "The probability of randomly selecting an individual with that eye color.",
              "is_correct": false,
              "explanation": "Confuses raw frequency (the number of observations in a category) with relative frequency or empirical probability (the proportion of observations in that category).",
              "misconception_id": "Q05-M03"
            }
          ],
          "review": {
            "title": "Interpreting bar-chart heights",
            "learning_objective": "Interpret the frequency represented by the height of a bar in a categorical display",
            "related_concepts": [
              "Bar charts",
              "Frequency",
              "Categorical distributions"
            ]
          }
        },
        {
          "id": 6,
          "topic": "Two-way tables",
          "question": "A two-way table summarizes data on student grade level (Freshman, Sophomore, Junior, Senior) and preferred study location (Library, Dorm, Cafe). What do the row totals and column totals represent?",
          "choices": [
            {
              "id": "A",
              "text": "Conditional distributions of preferred study location.",
              "is_correct": false,
              "explanation": "Confuses single-variable totals on the margins with conditional distributions, which restrict attention to a specific subgroup row or column.",
              "misconception_id": "Q06-M01"
            },
            {
              "id": "B",
              "text": "Marginal distributions for each categorical variable individually.",
              "is_correct": true,
              "explanation": "The totals along the margins (row and column totals) give the marginal distributions of each variable separately, ignoring the categories of the other variable."
            },
            {
              "id": "C",
              "text": "Joint distributions showing association between grade level and location.",
              "is_correct": false,
              "explanation": "Mistakes isolated marginal totals for joint intersections where two variables overlap.",
              "misconception_id": "Q06-M02"
            },
            {
              "id": "D",
              "text": "Segmented probabilities of independent events.",
              "is_correct": false,
              "explanation": "Assumes table boundaries imply statistical independence calculations rather than descriptive totals.",
              "misconception_id": "Q06-M03"
            }
          ],
          "review": {
            "title": "Interpreting two-way table totals",
            "learning_objective": "Distinguish marginal totals from individual cell counts in a two-way table",
            "related_concepts": [
              "Two-way frequency tables",
              "Row totals",
              "Column totals",
              "Marginal frequencies"
            ]
          }
        },
        {
          "id": 7,
          "topic": "Two-way tables",
          "question": "When constructing a two-way table to compare two categorical variables, what is a 'joint frequency'?",
          "choices": [
            {
              "id": "A",
              "text": "The total number of observations in a single row.",
              "is_correct": false,
              "explanation": "Confuses joint frequency with marginal frequency (the total count of a single row or column).",
              "misconception_id": "Q07-M01"
            },
            {
              "id": "B",
              "text": "The total sample size across all categories.",
              "is_correct": false,
              "explanation": "Confuses a joint cell count with the grand total sample size ($N$).",
              "misconception_id": "Q07-M02"
            },
            {
              "id": "C",
              "text": "The number of observations that fall into a specific combination of one row category and one column category.",
              "is_correct": true,
              "explanation": "A joint frequency is the count of observations satisfying two specific categorical criteria simultaneously (located at the intersection/cell of a specific row and column)."
            },
            {
              "id": "D",
              "text": "The ratio of a specific row total to the overall table total.",
              "is_correct": false,
              "explanation": "Confuses a frequency count with a relative marginal calculation (a proportion).",
              "misconception_id": "Q07-M03"
            }
          ],
          "review": {
            "title": "Understanding joint frequencies",
            "learning_objective": "Identify a joint frequency as a count in the intersection of two categorical levels",
            "related_concepts": [
              "Two-way frequency tables",
              "Joint frequency",
              "Contingency tables"
            ]
          }
        },
        {
          "id": 8,
          "topic": "Two-way tables",
          "question": "In a two-way table with 100 total participants comparing Exercise (Yes/No) and Heart Disease (Yes/No), 20 people exercise and have no heart disease, while 10 people exercise and have heart disease. What is the joint relative frequency of exercising and having no heart disease?",
          "choices": [
            {
              "id": "A",
              "text": "0.20",
              "is_correct": true,
              "explanation": "The joint relative frequency is the cell count divided by the total sample size: 20 / 100 = 0.20 or 20%."
            },
            {
              "id": "B",
              "text": "0.30",
              "is_correct": false,
              "explanation": "Calculates the marginal relative frequency of exercising overall ($[20+10]/100 = 0.30$) instead of the specific joint cell.",
              "misconception_id": "Q08-M01"
            },
            {
              "id": "C",
              "text": "0.66",
              "is_correct": false,
              "explanation": "Calculates a conditional relative frequency ($20/30 \\approx 0.67$) restricted only to exercisers rather than the joint relative frequency out of the total sample.",
              "misconception_id": "Q08-M02"
            },
            {
              "id": "D",
              "text": "0.10",
              "is_correct": false,
              "explanation": "Selects the incorrect cell ('exercise AND heart disease', $10/100 = 0.10$) rather than 'exercise AND no heart disease'.",
              "misconception_id": "Q08-M03"
            }
          ],
          "review": {
            "title": "Calculating relative frequencies from counts",
            "learning_objective": "Determine an appropriate relative frequency using counts from a two-way table",
            "related_concepts": [
              "Two-way frequency tables",
              "Joint relative frequency",
              "Relative frequency",
              "Grand total"
            ]
          }
        },
        {
          "id": 9,
          "topic": "Two-way tables",
          "question": "Which of the following best describes the difference between a marginal relative frequency and a joint relative frequency?",
          "choices": [
            {
              "id": "A",
              "text": "Marginal relative frequencies consider two variables at once; joint relative frequencies consider only one.",
              "is_correct": false,
              "explanation": "Completely reverses the definitions of marginal and joint frequencies.",
              "misconception_id": "Q09-M01"
            },
            {
              "id": "B",
              "text": "Marginal relative frequencies divide cell counts by row totals; joint relative frequencies divide cell counts by column totals.",
              "is_correct": false,
              "explanation": "Confuses marginal and joint frequencies with two different ways of computing conditional frequencies.",
              "misconception_id": "Q09-M02"
            },
            {
              "id": "C",
              "text": "Marginal relative frequencies describe the distribution of one variable overall; joint relative frequencies describe the proportion of observations meeting criteria for both variables simultaneously.",
              "is_correct": true,
              "explanation": "Marginal relative frequencies analyze one variable isolated in the margins (e.g., total proportion of seniors), whereas joint relative frequencies measure the overlap of two categories (e.g., proportion of seniors who study in the library)."
            },
            {
              "id": "D",
              "text": "Marginal relative frequencies always sum to 100%, whereas joint relative frequencies do not.",
              "is_correct": false,
              "explanation": "Falsely believes joint frequencies across all cells do not sum to 100% of the table total.",
              "misconception_id": "Q09-M03"
            }
          ],
          "review": {
            "title": "Distinguishing joint and marginal relative frequencies",
            "learning_objective": "Differentiate cell-based joint relative frequencies from row- or column-total marginal relative frequencies",
            "related_concepts": [
              "Joint relative frequency",
              "Marginal relative frequency",
              "Two-way tables"
            ]
          }
        },
        {
          "id": 10,
          "topic": "Two-way tables",
          "question": "A table categorizes employees by Department (Sales, IT, HR) and Shift (Day, Night). If you want to know what percentage of all employees work in IT, which calculation should you use?",
          "choices": [
            {
              "id": "A",
              "text": "The total count of IT employees divided by the total count of Day shift employees.",
              "is_correct": false,
              "explanation": "Mistakes a ratio of two unrelated marginal totals for an overall relative frequency.",
              "misconception_id": "Q10-M01"
            },
            {
              "id": "B",
              "text": "The cell count of IT employees on the Day shift divided by the total employee count.",
              "is_correct": false,
              "explanation": "Calculates a joint relative frequency for a specific shift (Day shift IT) instead of the total IT proportion across shifts.",
              "misconception_id": "Q10-M02"
            },
            {
              "id": "C",
              "text": "The marginal total count of IT employees divided by the grand total count of employees.",
              "is_correct": true,
              "explanation": "To find the percentage of all employees in a single category regardless of shift, use the marginal relative frequency: Total IT employees divided by the total number of employees."
            },
            {
              "id": "D",
              "text": "The cell count of IT employees on the Night shift divided by the marginal total of IT employees.",
              "is_correct": false,
              "explanation": "Calculates a conditional relative frequency (IT workers on Night shift given IT status) instead of an overall marginal relative frequency.",
              "misconception_id": "Q10-M03"
            }
          ],
          "review": {
            "title": "Finding a marginal percentage",
            "learning_objective": "Calculate the percentage in one category of a variable using the overall sample total",
            "related_concepts": [
              "Marginal relative frequency",
              "Column totals",
              "Grand total",
              "Percentages"
            ]
          }
        },
        {
          "id": 11,
          "topic": "Distributions in two-way tables",
          "question": "To determine whether there is an association between Voting Preference (Candidate A, Candidate B) and Age Group (Young, Adult, Senior), which distribution should be calculated and compared across age groups?",
          "choices": [
            {
              "id": "A",
              "text": "The marginal distribution of Age Group.",
              "is_correct": false,
              "explanation": "Fails to see that marginal distributions isolate a single variable and completely obscure any relationship between variables.",
              "misconception_id": "Q11-M01"
            },
            {
              "id": "B",
              "text": "The joint relative frequencies for all cells.",
              "is_correct": false,
              "explanation": "Uses joint relative frequencies instead of comparing conditional distributions. Joint relative frequencies use the grand total as their denominator, whereas each conditional distribution uses the size of the relevant age group as its denominator.",
              "misconception_id": "Q11-M02"
            },
            {
              "id": "C",
              "text": "The conditional distributions of Voting Preference for each Age Group.",
              "is_correct": true,
              "explanation": "To investigate an association, compare the conditional distributions of one variable across the categories of the other variable. If the conditional distributions differ, this is evidence of an association in the observed data. Whether that association is statistically significant is a separate inferential question requiring additional analysis."
            },
            {
              "id": "D",
              "text": "The overall grand total frequency.",
              "is_correct": false,
              "explanation": "Confuses sample size aggregation with comparative distribution analysis.",
              "misconception_id": "Q11-M03"
            }
          ],
          "review": {
            "title": "Comparing conditional distributions",
            "learning_objective": "Use conditional distributions to assess association between two categorical variables",
            "related_concepts": [
              "Conditional distributions",
              "Association",
              "Two-way relative frequency tables",
              "Comparing groups"
            ]
          }
        },
        {
          "id": 12,
          "topic": "Distributions in two-way tables",
          "question": "What does it mean for two categorical variables to be statistically independent in a two-way table?",
          "choices": [
            {
              "id": "A",
              "text": "The row totals equal the column totals.",
              "is_correct": false,
              "explanation": "Confuses statistical independence between variables with symmetry in sample category sizes.",
              "misconception_id": "Q12-M01"
            },
            {
              "id": "B",
              "text": "The conditional distribution of one variable is the same across all categories of the other variable.",
              "is_correct": true,
              "explanation": "Two categorical variables are independent (have no association) if knowing the category of one variable gives no additional information about the likelihood of the other variable, meaning conditional distributions are identical across categories."
            },
            {
              "id": "C",
              "text": "All cell frequencies in the table are identical.",
              "is_correct": false,
              "explanation": "Assumes independence requires uniform counts across all joint cells, ignoring different group sample sizes.",
              "misconception_id": "Q12-M02"
            },
            {
              "id": "D",
              "text": "The joint relative frequencies sum to zero.",
              "is_correct": false,
              "explanation": "Mistakes statistical independence for mutually exclusive (disjoint) events that cannot occur together.",
              "misconception_id": "Q12-M03"
            }
          ],
          "review": {
            "title": "Understanding independence of categorical variables",
            "learning_objective": "Describe statistical independence in terms of equal conditional distributions",
            "related_concepts": [
              "Statistical independence",
              "Conditional distributions",
              "Association"
            ]
          }
        },
        {
          "id": 13,
          "topic": "Distributions in two-way tables",
          "question": "A stacked (segmented) bar chart is created to display the relationship between Gender and Preferred Pet (Dog, Cat, Fish). What feature on the chart indicates an association between Gender and Preferred Pet?",
          "choices": [
            {
              "id": "A",
              "text": "The total height of each stacked bar is equal to 100%.",
              "is_correct": false,
              "explanation": "Focuses on a standard formatting feature (100% normalization) rather than visual differences between segments.",
              "misconception_id": "Q13-M01"
            },
            {
              "id": "B",
              "text": "The relative segment proportions within the bars differ across genders.",
              "is_correct": true,
              "explanation": "In a segmented bar chart scaled to 100%, if the relative segment sizes (proportions) differ from one group to another, it shows that the conditional distribution changes based on the group, indicating an association."
            },
            {
              "id": "C",
              "text": "The total number of respondents for each gender is different.",
              "is_correct": false,
              "explanation": "Confuses uneven sample sizes between groups with a statistical relationship between the two variables.",
              "misconception_id": "Q13-M02"
            },
            {
              "id": "D",
              "text": "The bars are arranged in alphabetical order by pet type.",
              "is_correct": false,
              "explanation": "Mistakes non-statistical axis layout conventions for evidence of association.",
              "misconception_id": "Q13-M03"
            }
          ],
          "review": {
            "title": "Reading segmented bar charts",
            "learning_objective": "Recognize association through differences in the composition of segmented bars",
            "related_concepts": [
              "Segmented bar charts",
              "Conditional relative frequencies",
              "Association",
              "Categorical distributions"
            ]
          }
        },
        {
          "id": 14,
          "topic": "Distributions in two-way tables",
          "question": "In a study on Medication (Drug A vs. Placebo) and Recovery (Recovered vs. Not Recovered), 70% of Drug A patients recovered and 30% of Placebo patients recovered. What can be concluded conceptually?",
          "choices": [
            {
              "id": "A",
              "text": "There is no association between Medication type and Recovery outcome.",
              "is_correct": false,
              "explanation": "Assumes there is no association because both groups include recovered and non-recovered patients, overlooking the difference between the conditional recovery rates (70% versus 30%).",
              "misconception_id": "Q14-M01"
            },
            {
              "id": "B",
              "text": "There is an association between Medication type and Recovery outcome because the conditional recovery rates are different.",
              "is_correct": true,
              "explanation": "Since the conditional rate of recovery given Drug A (70%) differs from the conditional rate given Placebo (30%), an association exists between the two variables."
            },
            {
              "id": "C",
              "text": "Drug A caused recovery in exactly 70% of all people in the general population.",
              "is_correct": false,
              "explanation": "Over-generalizes a sample percentage to a definitive causal claim for an entire population without scope-of-inference context.",
              "misconception_id": "Q14-M02"
            },
            {
              "id": "D",
              "text": "The marginal distribution of recovery is equal to the conditional distribution of recovery.",
              "is_correct": false,
              "explanation": "Confuses the overall marginal recovery distribution with the group-specific conditional recovery distributions. The overall recovery rate depends on the relative sizes of the Drug A and placebo groups and cannot be determined from the two conditional rates alone.",
              "misconception_id": "Q14-M03"
            }
          ],
          "review": {
            "title": "Comparing recovery rates across groups",
            "learning_objective": "Interpret differences between conditional recovery rates while distinguishing association from causal inference",
            "related_concepts": [
              "Conditional relative frequency",
              "Association",
              "Treatment groups",
              "Causal inference"
            ]
          }
        },
        {
          "id": 15,
          "topic": "Distributions in two-way tables",
          "question": "When examining conditional relative frequencies in a two-way table, what must always be true about the sum of the conditional proportions within a given condition?",
          "choices": [
            {
              "id": "A",
              "text": "They sum to the total sample size N.",
              "is_correct": false,
              "explanation": "Confuses relative proportions (which sum to 1.0 within a condition) with absolute frequency counts.",
              "misconception_id": "Q15-M01"
            },
            {
              "id": "B",
              "text": "They sum to 1.0 (or 100%) for each category of the condition.",
              "is_correct": true,
              "explanation": "A conditional distribution restricts the sample space to a specific row or column. Therefore, the relative proportions within that row or column must sum to 1 (or 100%)."
            },
            {
              "id": "C",
              "text": "They sum to the marginal frequency of the outcome variable.",
              "is_correct": false,
              "explanation": "Confuses the sum of proportions inside a condition with a single marginal count of an outcome variable.",
              "misconception_id": "Q15-M02"
            },
            {
              "id": "D",
              "text": "They sum to 0.50 across all rows and columns.",
              "is_correct": false,
              "explanation": "Arbitrarily assigns a fixed value of 0.50, misapplying concepts of coin flips or binary splits.",
              "misconception_id": "Q15-M03"
            }
          ],
          "review": {
            "title": "Summing conditional proportions",
            "learning_objective": "Recognize that proportions across exhaustive, mutually exclusive categories within one conditioning group sum to one",
            "related_concepts": [
              "Conditional distributions",
              "Conditional relative frequency",
              "Proportions",
              "Mutually exclusive categories"
            ]
          }
        },
        {
          "id": 16,
          "topic": "Distributions in two-way tables",
          "question": "Simpson's Paradox occurs when an observed association between two categorical variables:",
          "choices": [
            {
              "id": "A",
              "text": "Reverses or disappears when data are aggregated across a third lurking variable.",
              "is_correct": true,
              "explanation": "Simpson's Paradox describes a phenomenon where a trend or association present within several sub-groups reverses or disappears when those groups are combined due to an unaccounted-for lurking variable."
            },
            {
              "id": "B",
              "text": "Is proven to be a direct cause-and-effect relationship.",
              "is_correct": false,
              "explanation": "Incorrectly believes Simpson's Paradox strengthens causal proof, whereas it actually reveals hidden confounding.",
              "misconception_id": "Q16-M01"
            },
            {
              "id": "C",
              "text": "Yields marginal distributions that do not sum to 100%.",
              "is_correct": false,
              "explanation": "Mistakes a statistical paradox involving confounding for a mathematical summation error in table margins.",
              "misconception_id": "Q16-M02"
            },
            {
              "id": "D",
              "text": "Occurs because sample sizes in all conditional groups are equal.",
              "is_correct": false,
              "explanation": "Assumes equal subgroup sample sizes trigger the paradox, when in fact *unequal* subgroup weighting across confounding levels drives Simpson's Paradox.",
              "misconception_id": "Q16-M03"
            }
          ],
          "review": {
            "title": "Understanding Simpson’s paradox",
            "learning_objective": "Explain how aggregation across groups can reverse or obscure a conditional association",
            "related_concepts": [
              "Simpson’s paradox",
              "Confounding variables",
              "Aggregated data",
              "Conditional association"
            ]
          }
        },
        {
          "id": 17,
          "topic": "Analyzing one categorical variable",
          "question": "A researcher collects data on college majors (Business, Engineering, Arts, Science). Which graph is appropriate for displaying this distribution, and which is NOT?",
          "choices": [
            {
              "id": "A",
              "text": "Bar chart is appropriate; Stem-and-leaf plot is NOT appropriate.",
              "is_correct": true,
              "explanation": "College major is a categorical variable. Bar charts display categorical data. Stem-and-leaf plots, histograms, and box plots require quantitative numerical data."
            },
            {
              "id": "B",
              "text": "Histogram is appropriate; Pie chart is NOT appropriate.",
              "is_correct": false,
              "explanation": "Confuses histograms (for continuous quantitative data) with bar charts (for categorical data).",
              "misconception_id": "Q17-M01"
            },
            {
              "id": "C",
              "text": "Box plot is appropriate; Bar chart is NOT appropriate.",
              "is_correct": false,
              "explanation": "Mistakes box plots (quantitative 5-number summaries) as tools for categorical distributions.",
              "misconception_id": "Q17-M02"
            },
            {
              "id": "D",
              "text": "Dot plot is appropriate; Segmented bar chart is NOT appropriate.",
              "is_correct": false,
              "explanation": "Assumes dot plots (quantitative values along a continuous number line) are suitable for discrete named categories.",
              "misconception_id": "Q17-M03"
            }
          ],
          "review": {
            "title": "Selecting graphs for categorical data",
            "learning_objective": "Identify appropriate and inappropriate graphical displays for nominal categorical data",
            "related_concepts": [
              "Categorical variables",
              "Bar charts",
              "Pie charts",
              "Histograms"
            ]
          }
        },
        {
          "id": 18,
          "topic": "Two-way tables",
          "question": "A two-way table records Transportation Method (Car, Bus, Bike) and Punctuality (On-time, Late) for 200 workers. If 40 out of 50 bike commuters arrive on time, what is the conditional relative frequency of being on time, GIVEN that a worker commutes by bike?",
          "choices": [
            {
              "id": "A",
              "text": "0.20",
              "is_correct": false,
              "explanation": "Calculates the joint relative frequency out of the entire sample ($40/200 = 0.20$) instead of conditioning strictly on bike commuters.",
              "misconception_id": "Q18-M01"
            },
            {
              "id": "B",
              "text": "0.25",
              "is_correct": false,
              "explanation": "Calculates the complement ratio of late bike commuters out of on-time bike commuters ($10/40 = 0.25$) or misidentifies the condition.",
              "misconception_id": "Q18-M02"
            },
            {
              "id": "C",
              "text": "0.80",
              "is_correct": true,
              "explanation": "The condition is commuting by bike (N = 50). The count meeting the criterion within this condition is 40. Conditional relative frequency = 40 / 50 = 0.80 (80%)."
            },
            {
              "id": "D",
              "text": "0.10",
              "is_correct": false,
              "explanation": "Calculates the proportion of late bike commuters out of the entire sample ($10/200 = 0.10$).",
              "misconception_id": "Q18-M03"
            }
          ],
          "review": {
            "title": "Calculating a conditional relative frequency",
            "learning_objective": "Use the correct subgroup denominator to calculate a conditional percentage",
            "related_concepts": [
              "Conditional relative frequency",
              "Two-way frequency tables",
              "Subgroup denominators"
            ]
          }
        },
        {
          "id": 19,
          "topic": "Distributions in two-way tables",
          "question": "If two categorical variables show NO association in a sample two-way table, what should a side-by-side bar chart of their conditional distributions look like?",
          "choices": [
            {
              "id": "A",
              "text": "The bars within each group will vary dramatically in height.",
              "is_correct": false,
              "explanation": "Mistakes a strong association (varying conditional profiles across groups) for independence/no association.",
              "misconception_id": "Q19-M01"
            },
            {
              "id": "B",
              "text": "The set of bar heights for each group will look identical or nearly identical across all categories.",
              "is_correct": true,
              "explanation": "When there is no association, the conditional distributions are identical across categories, so side-by-side bar charts will exhibit identical profiles/bar patterns across groups."
            },
            {
              "id": "C",
              "text": "All bars for all categories will be equal to zero.",
              "is_correct": false,
              "explanation": "Confuses the absence of an association (equal relative distributions) with the complete absence of observations.",
              "misconception_id": "Q19-M02"
            },
            {
              "id": "D",
              "text": "The bars for the explanatory variable will be twice as tall as the response variable.",
              "is_correct": false,
              "explanation": "Applies an arbitrary numerical scalar ratio to graph heights instead of looking for identical proportional distributions.",
              "misconception_id": "Q19-M03"
            }
          ],
          "review": {
            "title": "Visualizing a lack of association",
            "learning_objective": "Recognize that similar conditional distributions indicate little or no observed association",
            "related_concepts": [
              "Side-by-side bar charts",
              "Conditional distributions",
              "Statistical independence",
              "Association"
            ]
          }
        },
        {
          "id": 20,
          "topic": "Analyzing one categorical variable",
          "question": "Which of the following statistics can be computed for a purely categorical variable like favorite color?",
          "choices": [
            {
              "id": "A",
              "text": "Mean",
              "is_correct": false,
              "explanation": "Assumes category counts can be added and divided to find an arithmetic average category name.",
              "misconception_id": "Q20-M01"
            },
            {
              "id": "B",
              "text": "Median",
              "is_correct": false,
              "explanation": "Assumes nominal categories have an inherent ordinal rank that allows finding a middle value.",
              "misconception_id": "Q20-M02"
            },
            {
              "id": "C",
              "text": "Mode",
              "is_correct": true,
              "explanation": "Because nominal categorical data have no numerical value or meaningful ordering, measures of center like mean and median, and measures of spread like standard deviation cannot be computed. Only the mode (most frequent category) is applicable."
            },
            {
              "id": "D",
              "text": "Standard Deviation",
              "is_correct": false,
              "explanation": "Believes measures of numerical variability can be computed on non-numerical qualitative labels.",
              "misconception_id": "Q20-M03"
            }
          ],
          "review": {
            "title": "Choosing summaries for nominal data",
            "learning_objective": "Identify appropriate summary statistics for a purely nominal categorical variable",
            "related_concepts": [
              "Nominal variables",
              "Mode",
              "Frequency",
              "Relative frequency"
            ]
          }
        }
      ]
    },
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
    },
    {
      "unit": 6,
      "unit_name": "Study Design",
      "questions": [
        {
          "id": 1,
          "topic": "Sampling and observational studies",
          "question": "A researcher wants to estimate the proportion of students at a large university who support a new campus policy. She sets up a table in the student union building at noon on a Tuesday and asks passing students to fill out a short survey. Which of the following best describes the main limitation of this sampling strategy?",
          "choices": [
            {
              "id": "A",
              "text": "The sample size will inevitably be too small to reach statistical significance.",
              "is_correct": false,
              "explanation": "Assumes the problem is necessarily sample size or statistical significance. Even a very large convenience sample may be unrepresentative because students present at this location and time can differ from other students.",
              "misconception_id": "Q01-M01"
            },
            {
              "id": "B",
              "text": "It relies on a convenience sample, introducing systematic bias because students present at that time and location may differ systematically from the broader student population.",
              "is_correct": true,
              "explanation": "This is convenience sampling: students are approached because they are easy to reach. Those at the student union at noon may differ in policy support from students who are elsewhere, creating a risk of selection bias."
            },
            {
              "id": "C",
              "text": "It is an observational study, which means no conclusions about population parameters can ever be drawn.",
              "is_correct": false,
              "explanation": "Observational surveys can support population estimates when they use suitable probability sampling and account for relevant sources of bias. Being observational is not, by itself, the problem here.",
              "misconception_id": "Q01-M02"
            },
            {
              "id": "D",
              "text": "The sampling method causes confounding, making it impossible to separate the effect of the policy from the effect of the survey location.",
              "is_correct": false,
              "explanation": "Confuses selection bias in who is surveyed with confounding in a comparison of explanatory variables and outcomes. The main concern is whether respondents represent the target student population.",
              "misconception_id": "Q01-M03"
            }
          ],
          "review": {
            "title": "Identifying convenience sampling and selection bias",
            "learning_objective": "Recognize convenience sampling methods and explain why they lead to selection bias",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Undercoverage, because households that rent their homes were excluded from the mailing.",
              "is_correct": false,
              "explanation": "The survey was mailed to every household, including renter households, as stated. The main issue is that most contacted households did not respond, not that renters were excluded from the mailing.",
              "misconception_id": "Q02-M01"
            },
            {
              "id": "B",
              "text": "Nonresponse bias, because the households that returned the survey may differ in their views from the households that did not respond.",
              "is_correct": true,
              "explanation": "Only 500 of the 10,000 contacted households responded. If willingness to respond is associated with opinions about the tax increase, the respondents’ 80% opposition rate may not represent all households. Strong opinions are one possible explanation, not a certainty."
            },
            {
              "id": "C",
              "text": "High sampling variability, because 500 responses is too small a sample relative to 10,000 households.",
              "is_correct": false,
              "explanation": "A sample of 500 may yield useful precision under an appropriate sampling and response process. Its size relative to 10,000 does not establish excessive sampling variability; the salient issue is potential systematic differences between respondents and nonrespondents.",
              "misconception_id": "Q02-M02"
            },
            {
              "id": "D",
              "text": "Placebo effect, because respondents react to the idea of paying higher taxes.",
              "is_correct": false,
              "explanation": "The placebo effect refers to psychological responses to fake treatments in experiments, not self-selection bias in public opinion polling.",
              "misconception_id": "Q02-M03"
            }
          ],
          "review": {
            "title": "Recognizing nonresponse bias in a mailed survey",
            "learning_objective": "Identify nonresponse bias when many contacted households fail to respond and distinguish it from undercoverage",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Cluster sampling",
              "is_correct": false,
              "explanation": "Cluster sampling involves randomly selecting entire groups (clusters) and surveying all individuals within those chosen groups, rather than taking a random sample from within every group.",
              "misconception_id": "Q03-M01"
            },
            {
              "id": "B",
              "text": "Stratified random sampling",
              "is_correct": true,
              "explanation": "The employees are first divided into shift-based strata, and a random sample is drawn independently from every shift. Selecting an equal number per shift is stratified sampling, though it need not produce an overall sample proportional to shift sizes."
            },
            {
              "id": "C",
              "text": "Systematic random sampling",
              "is_correct": false,
              "explanation": "Systematic sampling selects every $k^{\\text{th}}$ individual from an ordered list, rather than taking random samples within pre-defined strata.",
              "misconception_id": "Q03-M02"
            },
            {
              "id": "D",
              "text": "Simple random sampling",
              "is_correct": false,
              "explanation": "In a simple random sample of size n, every distinct subset of n employees has the same selection probability. Fixing the number selected from each shift constrains the possible sample combinations, so this is stratified rather than a single SRS of all employees.",
              "misconception_id": "Q03-M03"
            }
          ],
          "review": {
            "title": "Distinguishing stratified sampling from other sampling methods",
            "learning_objective": "Identify stratified random sampling and differentiate it from cluster and simple random sampling",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Stratified random sampling",
              "is_correct": false,
              "explanation": "Stratified sampling requires taking some individuals from *all* groups, whereas cluster sampling takes *all* individuals from *some* randomly selected groups.",
              "misconception_id": "Q04-M01"
            },
            {
              "id": "B",
              "text": "Cluster sampling",
              "is_correct": true,
              "explanation": "Cluster sampling divides the population into naturally occurring groups (clusters), randomly selects a subset of clusters, and includes all individuals within the selected clusters."
            },
            {
              "id": "C",
              "text": "Simple random sampling",
              "is_correct": false,
              "explanation": "Simple random sampling chooses individual students directly across the entire district, whereas here entire schools (clusters) were the sampling units.",
              "misconception_id": "Q04-M02"
            },
            {
              "id": "D",
              "text": "Systematic sampling",
              "is_correct": false,
              "explanation": "Systematic sampling selects individuals at regular numerical intervals from a list, not full existing groups at random.",
              "misconception_id": "Q04-M03"
            }
          ],
          "review": {
            "title": "Identifying cluster sampling",
            "learning_objective": "Recognize cluster sampling structures and distinguish them from stratified sampling",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Every individual in the population has an equal chance of being selected, and every subset of size $n$ has an equal chance of being chosen.",
              "is_correct": true,
              "explanation": "In an SRS, not only does every individual have an equal probability of selection, but every distinct subset of size $n$ also has an equal probability of being the selected sample."
            },
            {
              "id": "B",
              "text": "Every subgroup of the population is guaranteed to be represented in exact proportion to its size in the overall population.",
              "is_correct": false,
              "explanation": "Stratified sampling can be designed to allocate sample sizes proportionally to subgroup populations; quota sampling sets subgroup targets but is generally not probability sampling. Neither makes exact proportional representation a defining feature of a simple random sample.",
              "misconception_id": "Q05-M01"
            },
            {
              "id": "C",
              "text": "Individuals are selected at fixed numerical intervals from an alphabetized master list.",
              "is_correct": false,
              "explanation": "Selecting at fixed intervals describes systematic sampling, which does not allow every possible combination of size $n$ to be chosen.",
              "misconception_id": "Q05-M02"
            },
            {
              "id": "D",
              "text": "Sampling is conducted without replacement so that no individual can be selected twice.",
              "is_correct": false,
              "explanation": "Sampling without replacement prevents duplicates but is not unique to simple random sampling. The defining property of an SRS of size n is that each possible subset of n distinct individuals is equally likely to be chosen.",
              "misconception_id": "Q05-M03"
            }
          ],
          "review": {
            "title": "Defining Simple Random Sampling (SRS)",
            "learning_objective": "Define a Simple Random Sample based on equal probability of subset selection",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Undercoverage bias",
              "is_correct": false,
              "explanation": "Undercoverage occurs when certain members of the population are left out of the process of choosing the sample, not from how questions are phrased.",
              "misconception_id": "Q06-M01"
            },
            {
              "id": "B",
              "text": "Wording of questions (question wording bias)",
              "is_correct": true,
              "explanation": "The phrase about harmful effects is leading language: it may influence how respondents interpret the question or report their screen time. It does not establish that every respondent will underreport or that the bias has a particular direction."
            },
            {
              "id": "C",
              "text": "Nonresponse bias",
              "is_correct": false,
              "explanation": "Nonresponse bias occurs when selected individuals refuse or fail to respond, rather than respondents giving skewed answers to a leading question.",
              "misconception_id": "Q06-M02"
            },
            {
              "id": "D",
              "text": "Sampling variability",
              "is_correct": false,
              "explanation": "Sampling variability is natural variation between different random samples, whereas leading questions cause systematic directional error (bias).",
              "misconception_id": "Q06-M03"
            }
          ],
          "review": {
            "title": "Recognizing question wording bias",
            "learning_objective": "Identify leading or loaded survey questions as sources of measurement/response bias",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Selection bias",
              "is_correct": false,
              "explanation": "Selection bias stems from how the sample was chosen from the population, whereas here respondents altered their answers due to interviewer presence.",
              "misconception_id": "Q07-M01"
            },
            {
              "id": "B",
              "text": "Response bias (social desirability bias)",
              "is_correct": true,
              "explanation": "Respondents may underreport behavior they perceive as socially undesirable when questioned face to face. This is social desirability bias, a form of response bias; the difference between surveys alone does not prove which individual answers were inaccurate."
            },
            {
              "id": "C",
              "text": "Undercoverage bias",
              "is_correct": false,
              "explanation": "Undercoverage refers to omitting part of the sampling frame, not to truthful vs. untruthful reporting by sampled subjects.",
              "misconception_id": "Q07-M02"
            },
            {
              "id": "D",
              "text": "Nonresponse bias",
              "is_correct": false,
              "explanation": "Nonresponse bias concerns differences between people who respond and those who do not. Here the intended concern is how answers are reported by participants who do respond.",
              "misconception_id": "Q07-M03"
            }
          ],
          "review": {
            "title": "Understanding response bias and social desirability",
            "learning_objective": "Explain social desirability bias as a form of response bias in self-reported data",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "To ensure that the sample is representative of the general population.",
              "is_correct": false,
              "explanation": "Random sampling can improve the basis for generalizing results to the population sampled, but it does not guarantee representativeness in every realized sample. Random assignment instead helps make treatment groups comparable for causal inference.",
              "misconception_id": "Q08-M01"
            },
            {
              "id": "B",
              "text": "To create treatment groups that are roughly equivalent with respect to potential confounding variables prior to receiving treatments.",
              "is_correct": true,
              "explanation": "Random assignment tends to distribute both measured and unmeasured pre-treatment characteristics across groups without systematic favoritism. It does not guarantee perfectly balanced groups in any single experiment; remaining differences and chance variability must still be considered."
            },
            {
              "id": "C",
              "text": "To guarantee that the experiment produces statistically significant results.",
              "is_correct": false,
              "explanation": "Random assignment neither guarantees a statistically significant result nor guarantees an unbiased or precise estimate under every possible problem with the experiment. Its principal benefit is reducing systematic confounding in treatment comparisons.",
              "misconception_id": "Q08-M02"
            },
            {
              "id": "D",
              "text": "To eliminate all experimental variability and measurement error.",
              "is_correct": false,
              "explanation": "Random assignment does not eliminate chance imbalance, sampling variation, or measurement error. It makes treatment allocation independent of pre-treatment characteristics by design, reducing systematic confounding.",
              "misconception_id": "Q08-M03"
            }
          ],
          "review": {
            "title": "Purpose of random assignment in experiments",
            "learning_objective": "Explain how random assignment balances confounding variables across treatment groups",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "A double-blind, placebo-controlled experiment.",
              "is_correct": true,
              "explanation": "The study uses an inactive placebo and keeps both patients and outcome evaluators unaware of which treatment each patient receives. That supports describing it as double-blind and placebo-controlled; random assignment was not specified."
            },
            {
              "id": "B",
              "text": "A single-blind observational study.",
              "is_correct": false,
              "explanation": "Treatments were actively imposed (medication vs. placebo), making this an experiment rather than an observational study.",
              "misconception_id": "Q09-M01"
            },
            {
              "id": "C",
              "text": "A matched-pairs observational study.",
              "is_correct": false,
              "explanation": "The study imposes treatments and uses two independent parallel groups rather than pairing subjects based on characteristics.",
              "misconception_id": "Q09-M02"
            },
            {
              "id": "D",
              "text": "A double-blind stratified survey.",
              "is_correct": false,
              "explanation": "Surveys gather observational data; assigning medical treatments constitutes an experimental design.",
              "misconception_id": "Q09-M03"
            }
          ],
          "review": {
            "title": "Classifying experimental controls and blinding",
            "learning_objective": "Identify key elements of experimental design including placebos and double-blinding",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "To satisfy legal requirements without affecting statistical conclusions.",
              "is_correct": false,
              "explanation": "A placebo control can have an important scientific role, but its use is not merely a legal formality. Whether it is ethical or appropriate depends on the setting and available effective treatments.",
              "misconception_id": "Q10-M01"
            },
            {
              "id": "B",
              "text": "To distinguish effects specific to the active treatment from changes associated with receiving an apparently similar inactive treatment.",
              "is_correct": true,
              "explanation": "A placebo comparison helps account for expectations, background changes over time, and other nonspecific influences shared by both groups. It can help estimate the additional effect of an active treatment beyond the placebo condition, when such a comparison is appropriate."
            },
            {
              "id": "C",
              "text": "To ensure that all participants in the study receive a beneficial medical intervention.",
              "is_correct": false,
              "explanation": "A placebo generally lacks the tested active ingredient and is not guaranteed to provide medical benefit. It may be inappropriate to withhold an effective treatment solely to provide a placebo control.",
              "misconception_id": "Q10-M02"
            },
            {
              "id": "D",
              "text": "To reduce the required sample size needed for detecting a statistical difference.",
              "is_correct": false,
              "explanation": "A placebo group supplies a comparison condition; it does not inherently reduce the sample size needed for a reliable result. Sample size depends on the study design, expected effect, variability, and desired precision or power.",
              "misconception_id": "Q10-M03"
            }
          ],
          "review": {
            "title": "Role of placebos in experimental design",
            "learning_objective": "Explain the placebo effect and why placebo controls are used in experiments",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "5 treatments",
              "is_correct": false,
              "explanation": "Adding factor levels ($2 + 3 = 5$) confuses total factor levels with the number of combined treatment groups.",
              "misconception_id": "Q11-M01"
            },
            {
              "id": "B",
              "text": "6 treatments",
              "is_correct": true,
              "explanation": "In a multi-factor experiment, total treatment conditions equal the product of the levels of each factor ($2 \\text{ soil types} \\times 3 \\text{ watering schedules} = 6 \\text{ treatments}$)."
            },
            {
              "id": "C",
              "text": "8 treatments",
              "is_correct": false,
              "explanation": "Choosing 8 may reflect mistakenly treating the design as three two-level factors (2^3), but an answer alone does not reveal the exact calculation. The actual design has 2 × 3 = 6 combinations.",
              "misconception_id": "Q11-M02"
            },
            {
              "id": "D",
              "text": "2 treatments",
              "is_correct": false,
              "explanation": "Confuses the number of factors (2: soil type and watering schedule) with the total number of treatment combinations.",
              "misconception_id": "Q11-M03"
            }
          ],
          "review": {
            "title": "Identifying factors and treatment combinations",
            "learning_objective": "Calculate the number of treatment combinations in a multi-factor experimental design",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Multi-factor experiments completely eliminate the need for random assignment.",
              "is_correct": false,
              "explanation": "Random assignment remains essential in multi-factor designs to control for extraneous variables.",
              "misconception_id": "Q12-M01"
            },
            {
              "id": "B",
              "text": "Multi-factor experiments allow researchers to study interactions between factors.",
              "is_correct": true,
              "explanation": "A factorial design varies more than one factor within the same experiment, allowing researchers to examine whether the effect of one factor depends on the level of another (an interaction). Separate single-factor experiments often do not support such direct interaction comparisons."
            },
            {
              "id": "C",
              "text": "Multi-factor experiments remove the possibility of sampling variability.",
              "is_correct": false,
              "explanation": "Having multiple factors does not remove random variation in measured outcomes or uncertainty about estimated treatment effects.",
              "misconception_id": "Q12-M02"
            },
            {
              "id": "D",
              "text": "Multi-factor experiments ensure that all results can be generalized to any target population without random sampling.",
              "is_correct": false,
              "explanation": "Generalizability depends on how subjects are selected from a population, not on whether the experiment has multiple factors.",
              "misconception_id": "Q12-M03"
            }
          ],
          "review": {
            "title": "Understanding interaction effects in experiments",
            "learning_objective": "Explain the benefit of multi-factor designs in evaluating interaction effects",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Completely randomized design",
              "is_correct": false,
              "explanation": "A completely randomized design assigns treatments randomly across all subjects without first grouping them by a blocking variable.",
              "misconception_id": "Q13-M01"
            },
            {
              "id": "B",
              "text": "Randomized block design",
              "is_correct": true,
              "explanation": "In a randomized block design, subjects are first grouped into homogeneous blocks based on an extraneous characteristic (reading level), and treatments are randomly assigned within each block."
            },
            {
              "id": "C",
              "text": "Stratified observational design",
              "is_correct": false,
              "explanation": "Because treatments (reading programs) are deliberately assigned by the researcher, this is an experiment, not an observational study.",
              "misconception_id": "Q13-M02"
            },
            {
              "id": "D",
              "text": "Simple random sample design",
              "is_correct": false,
              "explanation": "Simple random sampling is a method for selecting survey participants from a population, not an experimental design for assigning treatments.",
              "misconception_id": "Q13-M03"
            }
          ],
          "review": {
            "title": "Identifying randomized block designs",
            "learning_objective": "Identify randomized block designs and explain how blocking accounts for variability",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Completely randomized design",
              "is_correct": false,
              "explanation": "In a completely randomized design, experimental units would be assigned to treatments without the within-runner pairing used here. Assigning different runners to different sole materials is one possible implementation, but a 10-versus-10 split is not required by the definition.",
              "misconception_id": "Q14-M01"
            },
            {
              "id": "B",
              "text": "Matched-pairs design",
              "is_correct": true,
              "explanation": "Each runner provides a matched pair of feet: one foot receives Material X and the other receives Material Y, with left/right allocation randomized within the runner. The comparison controls for many runner-level characteristics. This is not a before-and-after or treatment-order design."
            },
            {
              "id": "C",
              "text": "Cluster randomized design",
              "is_correct": false,
              "explanation": "Cluster randomization assigns entire existing groups to treatments, whereas here paired units within an individual receive distinct treatments.",
              "misconception_id": "Q14-M02"
            },
            {
              "id": "D",
              "text": "Two-stage sample design",
              "is_correct": false,
              "explanation": "Two-stage sampling refers to a complex survey sampling procedure, not a treatment assignment strategy in an experiment.",
              "misconception_id": "Q14-M03"
            }
          ],
          "review": {
            "title": "Recognizing matched-pairs experimental designs",
            "learning_objective": "Recognize matched-pairs designs where subjects act as their own controls",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "To increase the generalizability of results to unstudied populations.",
              "is_correct": false,
              "explanation": "Generalizability depends on random selection from the population, whereas blocking controls internal variability within the experiment.",
              "misconception_id": "Q15-M01"
            },
            {
              "id": "B",
              "text": "To reduce unexplained variability (experimental error) within treatment comparisons by isolating the variation caused by a known nuisance variable.",
              "is_correct": true,
              "explanation": "Blocking groups experimental units by a characteristic related to the outcome. Accounting for between-block differences can reduce residual variability in treatment comparisons and improve precision, though the amount of improvement is not guaranteed."
            },
            {
              "id": "C",
              "text": "To ensure that treatment assignment is completely non-random.",
              "is_correct": false,
              "explanation": "Randomization is still required *within* each block; blocking organizes subjects into groups before random assignment occurs.",
              "misconception_id": "Q15-M02"
            },
            {
              "id": "D",
              "text": "To prevent participants from knowing which treatment group they belong to.",
              "is_correct": false,
              "explanation": "Preventing knowledge of treatment assignment is blinding, not blocking.",
              "misconception_id": "Q15-M03"
            }
          ],
          "review": {
            "title": "Statistical purpose of blocking",
            "learning_objective": "Explain how blocking reduces variation within experimental units",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Eating ice cream causes people to cramp up and drown.",
              "is_correct": false,
              "explanation": "Assuming correlation implies causation without experimental evidence is a fundamental statistical fallacy.",
              "misconception_id": "Q16-M01"
            },
            {
              "id": "B",
              "text": "Outdoor temperature is a confounding variable associated with both higher ice cream sales and increased swimming activity.",
              "is_correct": true,
              "explanation": "Warm weather can increase ice cream purchases and the number of people swimming, which can in turn affect drowning counts. This provides a plausible common-cause explanation for the observed association, without showing that ice cream sales cause drownings."
            },
            {
              "id": "C",
              "text": "Because the correlation is strong, a randomized experiment is unnecessary to claim causation.",
              "is_correct": false,
              "explanation": "No strength of correlation in observational data can prove causation by itself due to possible confounding variables.",
              "misconception_id": "Q16-M02"
            },
            {
              "id": "D",
              "text": "Increased drowning rates cause grieving families to buy more ice cream for comfort.",
              "is_correct": false,
              "explanation": "Invents a causal mechanism in the reverse direction without evidence. An observed association by itself does not identify either direction of causation; a common factor such as warmer weather is a plausible explanation here.",
              "misconception_id": "Q16-M03"
            }
          ],
          "review": {
            "title": "Distinguishing correlation from causation",
            "learning_objective": "Identify confounding variables that create spurious correlations in observational data",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "When a strong linear relationship ($r > 0.9$) is found in a large observational study.",
              "is_correct": false,
              "explanation": "A strong observational association is not sufficient by itself to justify a causal conclusion: other differences between the compared groups may explain it. Some observational research can support causal inference with additional designs and assumptions, but correlation strength alone is not enough.",
              "misconception_id": "Q17-M01"
            },
            {
              "id": "B",
              "text": "When treatments are randomly assigned to subjects in a well-designed experiment.",
              "is_correct": true,
              "explanation": "Randomly assigning treatments makes treatment groups comparable in expectation and supports causal interpretation of differences in outcomes, assuming the experiment is otherwise well designed and analyzed. Randomization does not guarantee identical groups or perfect implementation."
            },
            {
              "id": "C",
              "text": "When a simple random sample is drawn from the target population.",
              "is_correct": false,
              "explanation": "Random sampling addresses which population the sample can represent; random treatment assignment addresses systematic differences between treatment groups. Random sampling alone does not establish a treatment effect.",
              "misconception_id": "Q17-M02"
            },
            {
              "id": "D",
              "text": "When a scatterplot of the two variables shows no outliers.",
              "is_correct": false,
              "explanation": "Absence of outliers affects model fit but does not justify causal conclusions.",
              "misconception_id": "Q17-M03"
            }
          ],
          "review": {
            "title": "Establishing causal conclusions",
            "learning_objective": "State the conditions (random assignment) required for causal inference",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Yes, because lower resting heart rate is a direct physiological outcome.",
              "is_correct": false,
              "explanation": "Assuming a causal physiological mechanism without experimental manipulation ignores alternative explanations such as general lifestyle differences.",
              "misconception_id": "Q18-M01"
            },
            {
              "id": "B",
              "text": "No, because this is an observational study and health-conscious individuals might both meditate and engage in other healthy behaviors that lower heart rate.",
              "is_correct": true,
              "explanation": "Meditation was observed rather than randomly assigned. Differences in exercise, diet, health status, stress, or other characteristics could help explain the observed heart-rate difference. The study establishes an association but does not, by itself, establish causation."
            },
            {
              "id": "C",
              "text": "Yes, provided the sample size of adults was sufficiently large.",
              "is_correct": false,
              "explanation": "Large sample size reduces sampling error but does not eliminate confounding in observational studies.",
              "misconception_id": "Q18-M02"
            },
            {
              "id": "D",
              "text": "No, because heart rate is a continuous variable and cannot be analyzed causally.",
              "is_correct": false,
              "explanation": "Continuous outcomes, such as resting heart rate, can be used in causal studies. Whether a causal conclusion is warranted depends on the design, assumptions, and evidence, not whether the outcome is continuous.",
              "misconception_id": "Q18-M03"
            }
          ],
          "review": {
            "title": "Evaluating causal claims in observational studies",
            "learning_objective": "Explain why self-selection in observational studies prevents causal inference",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "The new therapy causes improved sleep, and this conclusion can be generalized to all adults with insomnia globally.",
              "is_correct": false,
              "explanation": "Random assignment supports a treatment-effect interpretation within the study, assuming good implementation. Recruitment from volunteers at one clinic does not justify generalizing automatically to all adults with insomnia worldwide.",
              "misconception_id": "Q19-M01"
            },
            {
              "id": "B",
              "text": "The randomized comparison supports a causal conclusion for the volunteers studied, but extending the finding to all adults with insomnia is not justified by this sample alone.",
              "is_correct": true,
              "explanation": "Random assignment supports a causal comparison between therapies among the volunteers, subject to normal design and analysis assumptions. Because they came from one clinic and were not randomly sampled from all adults with insomnia, broad population generalization is not established. Applicability to similar patients requires further judgment and evidence."
            },
            {
              "id": "C",
              "text": "No causal conclusion can be made because participants volunteered rather than being randomly selected.",
              "is_correct": false,
              "explanation": "Random selection and random assignment serve different purposes. Even with volunteers, random assignment can support causal conclusions about the randomized treatment comparison within the study.",
              "misconception_id": "Q19-M02"
            },
            {
              "id": "D",
              "text": "Neither causation nor generalizability can be claimed.",
              "is_correct": false,
              "explanation": "The lack of a probability sample limits generalization, but random assignment can still support a causal conclusion about the treatment comparison within the experiment, if other design assumptions hold.",
              "misconception_id": "Q19-M03"
            }
          ],
          "review": {
            "title": "Scope of inference: Random assignment vs random selection",
            "learning_objective": "Determine the scope of inference for cause-and-effect vs generalizability based on experimental design",
            "related_concepts": [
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
          "choices": [
            {
              "id": "A",
              "text": "Causation: Yes; Generalizability: Yes.",
              "is_correct": false,
              "explanation": "A nationwide simple random sample provides a basis for population inference, subject to nonresponse and measurement limitations. Music participation was observed rather than assigned, so this association alone does not establish a causal effect.",
              "misconception_id": "Q20-M01"
            },
            {
              "id": "B",
              "text": "Causation: No; Generalizability: Yes.",
              "is_correct": true,
              "explanation": "A simple random sample of nationwide high school seniors supports inferences about that population, assuming an appropriate sampling frame, adequate response, and valid measurement. Without random assignment or other sufficient causal evidence, the observed difference in SAT scores does not establish that music programs cause higher scores."
            },
            {
              "id": "C",
              "text": "Causation: Yes; Generalizability: No.",
              "is_correct": false,
              "explanation": "Confuses the role of random sampling (generalizability) with random assignment (causation).",
              "misconception_id": "Q20-M02"
            },
            {
              "id": "D",
              "text": "Causation: No; Generalizability: No.",
              "is_correct": false,
              "explanation": "A nationwide simple random sample can support generalization to the population from which it was selected, although this is not automatic if nonresponse or other biases are present.",
              "misconception_id": "Q20-M03"
            }
          ],
          "review": {
            "title": "Scope of inference in sample surveys",
            "learning_objective": "Distinguish between population generalizability and causal inference in observational studies",
            "related_concepts": [
              "Scope of inference",
              "Random selection",
              "Observational study",
              "Generalizability"
            ]
          }
        }
      ]
    },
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
  ]
}
```
