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


function eventLabel(type) {
    if (type === "NEW_ASSET") {
        return "🆕 Novo ativo";
    }

    if (type === "STATUS_CHANGE") {
        return "🔄 Mudança de status";
    }

    if (type === "ONLINE") {
        return "🟢 Online";
    }

    if (type === "OFFLINE") {
        return "🔴 Offline";
    }

    if (type === "DISCOVERY") {
        return "📡 Descoberta";
    }

    return `⚪ ${type || "Evento"}`;
}


async function criarEventoTeste() {
    try {
        await fetch("/api/events/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                asset_id: null,
                ip: "192.168.1.1",
                mac: null,
                event_type: "DISCOVERY",
                old_status: null,
                new_status: "online",
                message: "Evento de teste criado manualmente pela Central.",
                source: "test_button"
            })
        });

        await carregarEventos();

    } catch (error) {
        console.log(error);
        alert("Erro ao criar evento teste.");
    }
}


async function carregarEventos() {
    try {
        const response = await fetch("/api/events/?limit=100");
        const data = await response.json();

        const container = document.getElementById("events-list");
        const events = data.events || [];

        if (events.length === 0) {
            container.innerHTML = `
                <p class="empty-state">Nenhum evento registrado ainda.</p>
            `;
            return;
        }

        container.innerHTML = "";

        events.forEach(event => {
            const item = document.createElement("div");
            item.className = "timeline-item";

            item.innerHTML = `
                <div class="timeline-dot"></div>

                <div class="timeline-content">
                    <strong>${eventLabel(event.event_type)}</strong>
                    <span>${formatarData(event.created_at)}</span>

                    <p>${event.message || "Evento registrado pela Central."}</p>

                    <small>
                        IP: ${event.ip || "-"} |
                        MAC: ${event.mac || "-"} |
                        Status: ${event.old_status || "-"} → ${event.new_status || "-"} |
                        Origem: ${event.source || "-"}
                    </small>
                </div>
            `;

            container.appendChild(item);
        });

    } catch (error) {
        console.log(error);

        document.getElementById("events-list").innerHTML = `
            <p class="empty-state">Erro ao carregar eventos.</p>
        `;
    }
}


document.addEventListener("DOMContentLoaded", () => {
    carregarEventos();
});