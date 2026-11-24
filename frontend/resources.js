/**
 * Study Resources page: a static directory of the three learning resources.
 *
 * All content lives in STUDY_RESOURCES below; renderStudyResources() builds
 * the page from it, so a link, description or chapter mapping is edited in
 * one place only.
 *
 * External links open in a new tab with rel="noopener noreferrer" and say so
 * in their accessible name.
 */

const STUDY_RESOURCES = {
    // The units StatCal's questions are drawn from (Khan Academy unit numbers).
    units: [
        { number: 1, name: 'Analyzing categorical data' },
        { number: 3, name: 'Summarizing quantitative data' },
        { number: 6, name: 'Study design' },
        { number: 7, name: 'Probability' }
    ],

    primary: {
        id: 'khan-academy',
        role: 'Primary resource · Start here',
        name: 'Khan Academy — Statistics and Probability',
        url: 'https://www.khanacademy.org/math/statistics-probability',
        linkText: 'Visit Khan Academy',
        description: 'The primary learning resource for StatCal. Khan Academy provides lessons, instructional videos, and practice exercises covering the statistics and probability concepts assessed in StatCal.',
        unitsIntro: 'StatCal assessments are based on selected units from Khan Academy’s Statistics and Probability course. These are the four units covered:'
    },

    supplementary: [
        {
            id: 'openintro',
            role: 'Supplementary · Textbook',
            name: 'OpenIntro Statistics (4th Edition)',
            url: 'https://www.openintro.org/book/os/',
            linkText: 'View Free Textbook',
            description: 'A freely available introductory statistics textbook offering detailed explanations, worked examples, and practice exercises. Use it to reinforce concepts from Khan Academy or explore topics in greater depth.',
            mappingTitle: 'Relevant Textbook Chapters',
            mappingNote: 'Chapter and section numbers refer to the 4th edition; other editions number them differently.',
            // One row per StatCal unit: the chapter, then the sections within it.
            mapping: [
                { unit: 1, chapter: 'Chapter 2: Summarizing data',
                  sections: ['§2.2 Considering categorical data'] },
                { unit: 3, chapter: 'Chapter 2: Summarizing data',
                  sections: ['§2.1 Examining numerical data'] },
                { unit: 6, chapter: 'Chapter 1: Introduction to data',
                  sections: ['§1.2 Data basics', '§1.3 Sampling principles and strategies', '§1.4 Experiments'] },
                { unit: 7, chapter: 'Chapter 3: Probability',
                  sections: ['§3.1 Defining probability', '§3.2 Conditional probability', '§3.3 Sampling from a small population (optional)'] }
            ]
        },
        {
            id: 'seeing-theory',
            role: 'Optional supplement · Interactive',
            name: 'Seeing Theory — A Visual Introduction to Probability and Statistics',
            url: 'https://seeing-theory.brown.edu/',
            linkText: 'Explore Seeing Theory',
            description: 'An interactive visual introduction to probability and statistics. Explore concepts through simulations and visualizations to develop a more intuitive understanding of statistical ideas.',
            optionalNote: 'Optional: not required for StatCal. Use it when a picture or simulation would help an idea click.',
            usefulForTitle: 'Particularly useful for',
            usefulFor: [
                'Basic probability',
                'Compound and conditional probability',
                'Probability distributions',
                'Statistical inference'
            ]
        }
    ]
};


function resourceEscape(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}


function resourceUnitLabel(number) {
    const unit = STUDY_RESOURCES.units.find(u => u.number === number);
    return `Unit ${number}: ${unit ? unit.name : ''}`;
}


/** A prominent external link: visible text + an arrow, announced as opening a new tab. */
function resourceLink(resource, primary) {
    return `<a class="btn ${primary ? 'btn-primary' : 'btn-secondary'} resource-link" href="${resourceEscape(resource.url)}" target="_blank" rel="noopener noreferrer">`
        + `${resourceEscape(resource.linkText)}<span class="resource-link-icon" aria-hidden="true">↗</span>`
        + `<span class="visually-hidden"> (opens in a new tab)</span></a>`;
}


function renderPrimaryResource(r) {
    const units = STUDY_RESOURCES.units.map(u =>
        `<li><strong>Unit ${u.number}:</strong> ${resourceEscape(u.name)}</li>`).join('');
    return `
        <article class="resource-card resource-card--primary" id="resource-${r.id}" aria-labelledby="resource-${r.id}-name">
            <p class="resource-role">${resourceEscape(r.role)}</p>
            <h4 id="resource-${r.id}-name" class="resource-name">${resourceEscape(r.name)}</h4>
            <p class="resource-description">${resourceEscape(r.description)}</p>
            <p class="resource-units-intro">${resourceEscape(r.unitsIntro)}</p>
            <ul class="resource-units">${units}</ul>
            ${resourceLink(r, true)}
        </article>`;
}


function renderMapping(r) {
    const headId = `resource-${r.id}-mapping`;
    const rows = r.mapping.map(m => `
        <tr role="row">
            <th scope="row" role="rowheader" data-label="Khan Academy unit">${resourceEscape(resourceUnitLabel(m.unit))}</th>
            <td role="cell" data-label="OpenIntro chapter">${resourceEscape(m.chapter)}</td>
            <td role="cell" data-label="Recommended sections"><ul class="resource-sections">${m.sections.map(s => `<li>${resourceEscape(s)}</li>`).join('')}</ul></td>
        </tr>`).join('');
    // Explicit roles keep table semantics when narrow screens restyle rows as blocks.
    return `
        <h5 id="${headId}" class="resource-subheading">${resourceEscape(r.mappingTitle)}</h5>
        <p class="resource-note" id="${headId}-note">${resourceEscape(r.mappingNote)}</p>
        <table class="resource-mapping" role="table" aria-labelledby="${headId}" aria-describedby="${headId}-note">
            <thead role="rowgroup">
                <tr role="row">
                    <th scope="col" role="columnheader">Khan Academy unit</th>
                    <th scope="col" role="columnheader">OpenIntro chapter</th>
                    <th scope="col" role="columnheader">Recommended sections</th>
                </tr>
            </thead>
            <tbody role="rowgroup">${rows}</tbody>
        </table>`;
}


function renderSupplementaryResource(r) {
    const optional = r.optionalNote ? `<p class="resource-optional">${resourceEscape(r.optionalNote)}</p>` : '';
    const usefulFor = r.usefulFor ? `
        <h5 class="resource-subheading">${resourceEscape(r.usefulForTitle)}</h5>
        <ul class="resource-topics">${r.usefulFor.map(t => `<li>${resourceEscape(t)}</li>`).join('')}</ul>` : '';
    return `
        <article class="resource-card" id="resource-${r.id}" aria-labelledby="resource-${r.id}-name">
            <p class="resource-role">${resourceEscape(r.role)}</p>
            <h4 id="resource-${r.id}-name" class="resource-name">${resourceEscape(r.name)}</h4>
            <p class="resource-description">${resourceEscape(r.description)}</p>
            ${optional}
            ${r.mapping ? renderMapping(r) : ''}
            ${usefulFor}
            ${resourceLink(r, false)}
        </article>`;
}


function renderStudyResources() {
    const primary = document.getElementById('resources-primary');
    const supplementary = document.getElementById('resources-supplementary');
    if (!primary || !supplementary) return;
    primary.innerHTML = renderPrimaryResource(STUDY_RESOURCES.primary);
    supplementary.innerHTML = STUDY_RESOURCES.supplementary.map(renderSupplementaryResource).join('');
}

renderStudyResources();
