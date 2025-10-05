const sqlForm = document.getElementById('sql-form');
const sqlInput = document.getElementById('sql-input');
const errorContainer = document.getElementById('error-container');
const graphRow = document.getElementById('graph-row');

const comparisonContainer = document.getElementById('comparison-container');
const themeToggle = document.getElementById('theme-toggle');
const themeIcon = document.getElementById('theme-icon');



themeToggle.addEventListener('click', () => {

    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    themeIcon.textContent = isDark ? '☀️' : '🌙';
    themeToggle.innerHTML = `<span id="theme-icon">${isDark ? '☀️' : '🌙'}</span> ${isDark ? 'Light Mode' : 'Dark Mode'}`;

});



async function handleApiCall(endpoint, sql) {
    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                sql
            })
        });
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'An unknown error occurred');
        }
        return await response.json();
    } 
    catch (error) {
        errorContainer.textContent = error.message;
        errorContainer.style.display = 'block';
        return null;
    }
}


function renderGraph(container, dot) {
    d3.select(container).html("");

    if (dot) {
        d3.select(container).graphviz({
            useWorker: false
        })
        .fit(true)
        .zoom(true)
        .renderDot(dot);
    }
}


sqlForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorContainer.style.display = 'none';
    comparisonContainer.innerHTML = '';
    graphRow.style.display = 'block';
    const data = await handleApiCall('/api/generate-tree', sqlInput.value);

    if (data) {
        renderGraph('#graph-container', data.dot_src);
    }

});


document.getElementById('pushdown-button').addEventListener('click', async () => {
    errorContainer.style.display = 'none';
    comparisonContainer.innerHTML = '';
    graphRow.style.display = 'block';
    const data = await handleApiCall('/api/pushdown', sqlInput.value);

    if (data) {
        renderGraph('#graph-container', data.dot_src);
    }

});


document.getElementById('joinopt-button').addEventListener('click', async () => {

    errorContainer.style.display = 'none';
    comparisonContainer.innerHTML = '';
    graphRow.style.display = 'block';
    const data = await handleApiCall('/api/joinopt', sqlInput.value);

    if (data) {
        renderGraph('#graph-container', data.dot_src);
    }

});


document.getElementById('cost-button').addEventListener('click', async () => {
    errorContainer.style.display = 'none';
    graphRow.style.display = 'none';
    const data = await handleApiCall('/api/cost', sqlInput.value);

    if (data) {
        comparisonContainer.innerHTML = `
            <div class="row mt-4">
                <div class="col">
                    <div class="alert alert-info text-center">
                        <h5>Cost Comparison</h5>
                        <p>
                            <strong>Original Cumulative Cost:</strong> ${data.ra_tree_cost.toExponential(2)} <br>
                            <strong>Current Cost (after predicate pushdown and join optimization):</strong> ${data.current_tree_cost.toExponential(2)} <br>
                        </p>
                        <p class="${data.comparison_class}">${data.comparison_message}</p>
                    </div>
                </div>
            </div>
            <div class="row mt-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body" id="ra-tree-container">
                            <h5 class="text-center">Original RA Tree with Costs</h5>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body" id="current-tree-container">
                            <h5 class="text-center">Current Tree with Costs</h5>
                        </div>
                    </div>
                </div>
            </div>`;
        renderGraph('#ra-tree-container', data.ra_tree_svg);
        renderGraph('#current-tree-container', data.current_tree_svg);
    }

});



document.getElementById('schema-button').addEventListener('click', async () => {

    try {
        const response = await fetch('/api/schema');
        const data = await response.json();
        const modalTitle = document.getElementById("schemaModalLabel");
        modalTitle.innerHTML = data.dbname ? `Database Schema for ${data.dbname}` : "Database Schema";
        renderGraph("#schema-graph", data.dot);
    } 
    catch (error){
        console.error("Error fetching schema:", error);
        alert("Failed to load schema.");
    }

});

