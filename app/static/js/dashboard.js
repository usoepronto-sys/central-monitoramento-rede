function formatarData(valor) {
    if (!valor) {
        return "Sem registro";
    }

    const data = new Date(valor);

    if (isNaN(data.getTime())) {
        return valor;
    }

    return data.toLocaleString("pt-BR");
}


async function atualizarNetwork() {
    try {
        const response = await fetch("/api/network/summary");
        const data = await response.json();

        document.getElementById("network-status").innerHTML =
            data.status === "online" ? "Online" : "Atenção";

        document.getElementById("gateway").innerHTML =
            data.gateway || "--";

    } catch (error) {
        console.log(error);

        document.getElementById("network-status").innerHTML = "Erro";
        document.getElementById("gateway").innerHTML = "--";
    }
}


async function atualizarDiscovery() {
    try {
        const response = await fetch("/api/discovery/summary");
        const data = await response.json();

        document.getElementById("devices-online").innerHTML =
            data.online_assets ?? 0;

        document.getElementById("known-assets").innerHTML =
            `${data.known_assets ?? 0} ativos conhecidos`;

    } catch (error) {
        console.log(error);

        document.getElementById("devices-online").innerHTML = "--";
        document.getElementById("known-assets").innerHTML = "Erro ao carregar";
    }
}


async function atualizarAlertas() {
    try {
        const response = await fetch("/api/alerts/summary");
        const data = await response.json();

        document.getElementById("alerts-count").innerHTML =
            data.open_alerts ?? 0;

    } catch (error) {
        console.log(error);

        document.getElementById("alerts-count").innerHTML = "--";
    }
}


async function atualizarEventos() {
    try {
        const response = await fetch("/api/events/?limit=1");
        const data = await response.json();

        const events = data.events || [];

        if (events.length === 0) {
            document.getElementById("last-event").innerHTML = "--";
            document.getElementById("last-event-time").innerHTML = "Sem eventos";
            return;
        }

        const event = events[0];

        document.getElementById("last-event").innerHTML =
            event.event_type || "Evento";

        document.getElementById("last-event-time").innerHTML =
            formatarData(event.created_at);

    } catch (error) {
        console.log(error);

        document.getElementById("last-event").innerHTML = "Erro";
        document.getElementById("last-event-time").innerHTML = "Erro ao carregar";
    }
}


async function atualizarScheduler() {
    try {
        const response = await fetch("/api/scheduler/status");
        const data = await response.json();

        document.getElementById("scheduler-status").innerHTML =
            data.running ? "Rodando" : "Parado";

        document.getElementById("last-discovery").innerHTML =
            `Última descoberta: ${formatarData(data.last_run)}`;

    } catch (error) {
        console.log(error);

        document.getElementById("scheduler-status").innerHTML = "Erro";
        document.getElementById("last-discovery").innerHTML = "Erro ao carregar";
    }
}


async function atualizarVisaoGeral() {
    try {
        const discoveryResponse = await fetch("/api/discovery/summary");
        const discovery = await discoveryResponse.json();

        const alertsResponse = await fetch("/api/alerts/summary");
        const alerts = await alertsResponse.json();

        document.getElementById("overview-text").innerHTML =
            `A Central está monitorando ${discovery.known_assets ?? 0} ativo(s), ` +
            `com ${discovery.online_assets ?? 0} online e ` +
            `${alerts.open_alerts ?? 0} alerta(s) aberto(s).`;

    } catch (error) {
        console.log(error);

        document.getElementById("overview-text").innerHTML =
            "Não foi possível carregar a visão geral.";
    }
}


function atualizarDashboard() {
    atualizarNetwork();
    atualizarDiscovery();
    atualizarAlertas();
    atualizarEventos();
    atualizarScheduler();
    atualizarVisaoGeral();
    atualizarTraffic();
}


document.addEventListener("DOMContentLoaded", () => {
    atualizarDashboard();

    setInterval(
        atualizarDashboard,
        10000
    );
});

async function atualizarTraffic() {
    try {
        const response = await fetch("/api/traffic/summary");
        const data = await response.json();

        document.getElementById("traffic-now").innerHTML =
            `↓ ${data.download} / ↑ ${data.upload}`;

    } catch (error) {
        console.log(error);
        document.getElementById("traffic-now").innerHTML = "--";
    }
}