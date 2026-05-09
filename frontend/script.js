const API_URL = "http://127.0.0.1:5000/generate";
let currentData = [];

document.getElementById("keywordInput").addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
        event.preventDefault();
        generateKeywords();
    }
});

function getIntentClass(intent) {
    switch(intent) {
        case "Informational": return "badge-info";
        case "Commercial": return "badge-comm";
        case "Transactional": return "badge-trans";
        case "Navigational": return "badge-nav";
        default: return "badge-info";
    }
}

function getKdClass(kd) {
    if (kd < 30) return "kd-easy";
    if (kd < 70) return "kd-med";
    return "kd-hard";
}

function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

async function generateKeywords() {
    const inputField = document.getElementById("keywordInput");
    const keyword = inputField.value.trim();
    const errorMsg = document.getElementById("errorMessage");
    const loader = document.getElementById("loader");
    const loaderText = loader.querySelector("p");
    const resultsContainer = document.getElementById("resultsContainer");
    const toolbar = document.getElementById("toolbar");
    const btn = document.getElementById("generateBtn");

    errorMsg.textContent = "";
    resultsContainer.innerHTML = "";
    toolbar.style.display = "none";
    currentData = [];
    
    if (!keyword) {
        errorMsg.textContent = "Please enter a valid keyword or URL.";
        inputField.focus();
        return;
    }

    // Change loader message if it's a URL
    const isUrl = keyword.startsWith("http://") || keyword.startsWith("https://");
    loaderText.textContent = isUrl ? "Analyzing website & running deep dive..." : "Running deep dive alphabet soup...";

    loader.style.display = "flex";
    btn.disabled = true;
    btn.style.opacity = "0.7";

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ keyword: keyword })
        });

        const result = await response.json();
        
        loader.style.display = "none";

        if (!response.ok) {
            throw new Error(result.error || `Server error: ${response.status}`);
        }
        
        const data = result.data;
        currentData = data;
        
        if (data.length === 0) {
            errorMsg.textContent = "No relevant keywords found. Try another term.";
            return;
        }

        // Show feedback if a topic was extracted from URL
        if (result.is_url) {
            const feedback = document.createElement("div");
            feedback.style.textAlign = "center";
            feedback.style.marginBottom = "1.5rem";
            feedback.style.color = "var(--text-muted)";
            feedback.innerHTML = `Identified core topic: <strong style="color: var(--primary)">${result.seed}</strong>`;
            resultsContainer.appendChild(feedback);
        }

        // Group by cluster
        const clusters = {};
        data.forEach(item => {
            if (!clusters[item.cluster]) clusters[item.cluster] = [];
            clusters[item.cluster].push(item);
        });

        document.getElementById("kwCount").textContent = data.length;
        toolbar.style.display = "flex";

        // Render clusters
        Object.keys(clusters).sort().forEach(clusterName => {
            const groupDiv = document.createElement("div");
            groupDiv.className = "cluster-group";
            
            let tableHTML = `
                <h3 class="cluster-title">📁 ${clusterName}</h3>
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Keyword</th>
                            <th>Intent</th>
                            <th>Volume</th>
                            <th>KD</th>
                        </tr>
                    </thead>
                    <tbody>
            `;
            
            clusters[clusterName].forEach(item => {
                tableHTML += `
                    <tr>
                        <td class="kw-text">${item.keyword}</td>
                        <td><span class="badge ${getIntentClass(item.intent)}">${item.intent}</span></td>
                        <td class="volume-text">${formatNumber(item.volume)}</td>
                        <td><span class="kd-circle ${getKdClass(item.kd)}">${item.kd}</span></td>
                    </tr>
                `;
            });
            
            tableHTML += `</tbody></table>`;
            groupDiv.innerHTML = tableHTML;
            resultsContainer.appendChild(groupDiv);
        });

    } catch (error) {
        loader.style.display = "none";
        errorMsg.textContent = error.message.includes("Failed to fetch") ? "Failed to connect to the server. Is it running?" : error.message;
        console.error("Error:", error);
    } finally {
        btn.disabled = false;
        btn.style.opacity = "1";
    }
}

function copyKeywords() {
    if (currentData.length === 0) return;
    const text = currentData.map(k => k.keyword).join("\n");
    navigator.clipboard.writeText(text).then(() => {
        // Simple visual feedback instead of alert
        const btn = document.querySelector(".btn-outline");
        const originalText = btn.innerHTML;
        btn.innerHTML = "✅ Copied!";
        setTimeout(() => { btn.innerHTML = originalText; }, 2000);
    });
}

function exportCSV() {
    if (currentData.length === 0) return;
    
    let csvContent = "data:text/csv;charset=utf-8,";
    csvContent += "Keyword,Intent,Cluster,Volume,KD\n";
    
    currentData.forEach(row => {
        let kw = row.keyword.includes(",") ? `"${row.keyword}"` : row.keyword;
        csvContent += `${kw},${row.intent},${row.cluster},${row.volume},${row.kd}\n`;
    });
    
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "seo_keywords.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function exportEmail() {
    if (currentData.length === 0) return;
    
    const keywords = currentData.map(k => k.keyword).join("\n");
    const subject = "SEO Keywords Export";
    const body = `Here are the exported keywords:\n\n${keywords}`;
    
    const mailtoLink = `mailto:?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    window.location.href = mailtoLink;
}
