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


function statusLabel(status) {
    if (status === "online") {
        return "🟢 Online";
    }

    if (status === "reachable") {
        return "🟡 Alcançável";
    }

    if (status === "offline") {
        return "🔴 Offline";
    }

    return "⚪ Desconhecido";
}


async function salvarIdentidade(assetId) {
    const nomeInput = document.getElementById(`asset-name-${assetId}`);
    const tipoInput = document.getElementById(`asset-type-${assetId}`);

    const friendlyName = nomeInput.value.trim();
    const assetType = tipoInput.value.trim();

    try {
        const response = await fetch(`/api/inventory/asset/${assetId}/identity`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                friendly_name: friendlyName || null,
                asset_type: assetType || null
            })
        });

        const data = await response.json();

        if (data.status === "success") {
            await carregarAtivos();
        } else {
            alert("Erro ao salvar ativo.");
        }

    } catch (error) {
        console.log(error);
        alert("Erro ao salvar ativo.");
    }
}


async function carregarAtivos() {
    try {
        const response = await fetch("/api/inventory/assets/enriched");
        const data = await response.json();

        const tbody = document.getElementById("assets-list");
        const assets = data.assets || [];

        const onlineAssets = assets.filter(
            asset => asset.status === "online" || asset.status === "reachable"
        );

        const offlineAssets = assets.filter(
            asset => asset.status === "offline"
        );

        const gatewayAssets = assets.filter(
            asset => asset.source === "gateway_discovery"
                || asset.ip === "192.168.1.1"
                || asset.asset_type === "Router Principal"
        );

        document.getElementById("total-assets").innerText = assets.length;
        document.getElementById("online-assets").innerText = onlineAssets.length;
        document.getElementById("offline-assets").innerText = offlineAssets.length;
        document.getElementById("gateway-assets").innerText = gatewayAssets.length;

        if (assets.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="9">Nenhum ativo salvo ainda.</td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = "";

        assets.forEach(asset => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>
                    <input
                        class="asset-input"
                        id="asset-name-${asset.id}"
                        value="${asset.friendly_name || ""}"
                        placeholder="Nome do ativo"
                    >
                </td>

                <td>${asset.ip || "-"}</td>
                <td>${asset.mac || "-"}</td>
                <td>${asset.manufacturer || "Não identificado"}</td>
                <td>${statusLabel(asset.status)}</td>

                <td>
                    <input
                        class="asset-input"
                        id="asset-type-${asset.id}"
                        value="${asset.asset_type || ""}"
                        placeholder="Tipo"
                    >
                </td>

                <td>${asset.source || "-"}</td>
                <td>${formatarData(asset.last_seen)}</td>

                <td>
                    <button class="asset-button" onclick="salvarIdentidade(${asset.id})">
                        Salvar
                    </button>
                </td>
            `;

            tbody.appendChild(row);
        });

    } catch (error) {
        console.log(error);

        document.getElementById("assets-list").innerHTML = `
            <tr>
                <td colspan="9">Erro ao carregar ativos.</td>
            </tr>
        `;
    }
}


document.addEventListener("DOMContentLoaded", () => {
    carregarAtivos();
});