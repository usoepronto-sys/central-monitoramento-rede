function formatarData(valor) {
    if (!valor) {
        return "-";
    }

    const data = new Date(valor);

    if (isNaN(data.getTime())) {
        return valor;
    }

    return data.toLocaleString("pt-BR");
}


function severityLabel(severity) {
    if (severity === "critical") {
        return "🔴 Crítico";
    }

    if (severity === "warning") {
        return "🟡 Atenção";
    }

    return "🔵 Info";
}


function statusLabel(status) {
    if (status === "resolved") {
        return "✅ Resolvido";
    }

    return "⚠️ Aberto";
}


async function criarAlertaTeste() {
    try {
        await fetch("/api/alerts/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                asset_id: null,
                event_id: null,
                ip: "192.168.1.1",
                mac: null,
                severity: "warning",
                status: "open",
                title: "Alerta de teste",
                message: "Este é um alerta de teste criado manualmente pela Central.",
                source: "test_button"
            })
        });

        await carregarAlertas();

    } catch (error) {
        console.log(error);
        alert("Erro ao criar alerta teste.");
    }
}


async function resolverAlerta(alertId) {
    try {
        await fetch(`/api/alerts/${alertId}/resolve`, {
            method: "PUT"
        });

        await carregarAlertas();

    } catch (error) {
        console.log(error);
        alert("Erro ao resolver alerta.");
    }
}


async function carregarAlertas() {
    try {
        const response = await fetch("/api/alerts/?limit=100");
        const data = await response.json();

        const container = document.getElementById("alerts-list");
        const alerts = data.alerts || [];

        if (alerts.length === 0) {
            container.innerHTML = `
                <p class="empty-state">Nenhum alerta registrado ainda.</p>
            `;
            return;
        }

        container.innerHTML = "";

        alerts.forEach(alert => {
            const item = document.createElement("div");
            item.className = "timeline-item";

            item.innerHTML = `
                <div class="timeline-dot"></div>

                <div class="timeline-content">
                    <strong>${severityLabel(alert.severity)} - ${alert.title}</strong>
                    <span>${formatarData(alert.created_at)}</span>

                    <p>${alert.message || "Alerta registrado pela Central."}</p>

                    <small>
                        IP: ${alert.ip || "-"} |
                        MAC: ${alert.mac || "-"} |
                        Status: ${statusLabel(alert.status)} |
                        Origem: ${alert.source || "-"}
                    </small>

                    ${
                        alert.status !== "resolved"
                        ? `<br><br><button class="asset-button" onclick="resolverAlerta(${alert.id})">Resolver</button>`
                        : ""
                    }
                </div>
            `;

            container.appendChild(item);
        });

    } catch (error) {
        console.log(error);

        document.getElementById("alerts-list").innerHTML = `
            <p class="empty-state">Erro ao carregar alertas.</p>
        `;
    }
}


document.addEventListener("DOMContentLoaded", () => {
    carregarAlertas();
});