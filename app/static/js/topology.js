function getSegmentName(index) {
    const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    return `Segmento ${letters[index] || index + 1}`;
}


function statusLabel(status) {
    if (status === "online") return "🟢 Online";
    if (status === "reachable") return "🟡 Alcançável";
    if (status === "offline") return "🔴 Offline";
    return "⚪ Desconhecido";
}


function statusClass(status) {
    if (status === "online") return "status-online";
    if (status === "reachable") return "status-reachable";
    if (status === "offline") return "status-offline";
    return "status-unknown";
}


function deviceIcon(type) {
    const value = (type || "").toLowerCase();

    if (value.includes("gateway") || value.includes("roteador") || value.includes("router")) return "🌐";
    if (value.includes("tv")) return "📺";
    if (value.includes("iphone") || value.includes("smartphone") || value.includes("ipad")) return "📱";
    if (value.includes("câmera") || value.includes("camera")) return "📷";
    if (value.includes("iot")) return "⚙️";
    if (value.includes("rede") || value.includes("access point")) return "📡";
    if (value.includes("mac") || value.includes("notebook") || value.includes("pc")) return "💻";

    return "🖥️";
}


function deviceName(device) {
    return device.friendly_name || device.hostname || device.ip || "Ativo";
}


function gatewayTitle(gateway, fallback) {
    if (!gateway) {
        return fallback;
    }

    return gateway.friendly_name || gateway.ip || fallback;
}


function montarNodeGateway(gateway, fallback) {
    if (!gateway) {
        return `
            <div class="network-node gateway-node status-unknown">
                <span>🌐</span>
                <strong>${fallback}</strong>
                <small>Não detectado</small>
            </div>
        `;
    }

    return `
        <div class="network-node gateway-node ${statusClass(gateway.status)}">
            <span>${deviceIcon(gateway.detected_type || gateway.asset_type || gateway.topology_role)}</span>
            <strong>${gatewayTitle(gateway, fallback)}</strong>
            <small>${gateway.ip}</small>
            <small>${gateway.topology_role || gateway.detected_type || gateway.asset_type || "Gateway"}</small>
            <small>${statusLabel(gateway.status)}</small>
        </div>
    `;
}


function montarMapaGrafico(data) {
    const graph = document.getElementById("topology-graph");
    const tree = data.smart_tree || {};
    const mainGateway = tree.main_gateway || data.main_gateway;
    const parentGateway = tree.parent_gateway || data.parent_gateway || mainGateway;
    const segments = data.segments || [];

    graph.innerHTML = `
        <div class="network-tree intelligent-tree">

            <div class="tree-root">
                <div class="network-node internet-node">
                    <span>🌎</span>
                    <strong>Internet</strong>
                    <small>Origem da conexão</small>
                </div>

                <div class="tree-line-vertical"></div>

                ${montarNodeGateway(mainGateway, "Gateway Principal")}

                ${
                    parentGateway && mainGateway && parentGateway.id !== mainGateway.id
                    ? `
                        <div class="tree-line-vertical"></div>
                        ${montarNodeGateway(parentGateway, "Gateway Intermediário")}
                    `
                    : ""
                }
            </div>

            <div class="tree-line-main"></div>

            <div class="tree-segments">
                ${segments.map((segment, index) => {
                    const gateway = segment.gateway;
                    const devices = segment.devices || [];
                    const name = getSegmentName(index);

                    return `
                        <div class="tree-segment">

                            <div class="tree-line-vertical small"></div>

                            ${montarNodeGateway(gateway, "Gateway do Segmento")}

                            <div class="tree-line-vertical small"></div>

                            <div class="network-node segment-node">
                                <strong>${name}</strong>
                                <span>${segment.network}</span>
                                <small>${devices.length} ativos</small>
                            </div>

                            <div class="tree-line-vertical small"></div>

                            <div class="tree-devices">
                                ${devices.slice(0, 8).map(device => `
                                    <div class="mini-device ${statusClass(device.status)}" title="${device.ip}">
                                        <span>${deviceIcon(device.detected_type || device.asset_type)}</span>
                                        <strong>${deviceName(device)}</strong>
                                        <small>${device.ip}</small>
                                    </div>
                                `).join("")}
                            </div>

                            ${
                                devices.length > 8
                                ? `<div class="more-devices">+ ${devices.length - 8} ativos</div>`
                                : ""
                            }

                        </div>
                    `;
                }).join("")}
            </div>

        </div>
    `;
}


async function carregarTopologia() {
    try {
        const response = await fetch("/api/topology/summary");
        const data = await response.json();

        document.getElementById("topology-assets").innerText = data.total_assets ?? 0;
        document.getElementById("topology-gateways").innerText = data.total_gateways ?? 0;
        document.getElementById("topology-segments").innerText = data.total_segments ?? 0;

        const container = document.getElementById("topology-list");
        const segments = data.segments || [];

        if (segments.length === 0) {
            container.innerHTML = `<p class="empty-state">Nenhum segmento encontrado.</p>`;
            document.getElementById("topology-graph").innerHTML = `<p class="empty-state">Nenhum mapa disponível.</p>`;
            return;
        }

        montarMapaGrafico(data);

        container.innerHTML = "";

        segments.forEach((segment, index) => {
            const gateway = segment.gateway;
            const devices = segment.devices || [];

            const card = document.createElement("div");
            card.className = "topology-card";

            card.innerHTML = `
                <div class="topology-card-header">
                    <div>
                        <h3>${getSegmentName(index)}</h3>
                        <p>${segment.network}</p>
                    </div>

                    <strong>${devices.length} ativos</strong>
                </div>

                <div class="topology-gateway">
                    <span>Gateway</span>
                    <strong>${gateway ? gateway.ip : "Não encontrado"}</strong>
                    <small>
                        ${gateway ? statusLabel(gateway.status) : "Sem gateway detectado"}
                        ${gateway ? " • " + (gateway.topology_role || gateway.detected_type || gateway.asset_type || "Gateway") : ""}
                        ${gateway?.manufacturer ? " • " + gateway.manufacturer : ""}
                    </small>
                </div>

                <div class="topology-devices">
                    ${
                        devices.slice(0, 12).map(device => `
                            <div class="topology-device">
                                <strong>
                                    ${deviceIcon(device.detected_type || device.asset_type)}
                                    ${deviceName(device)}
                                </strong>
                                <small>${device.ip} - ${statusLabel(device.status)}</small>
                                <small>${device.detected_type || device.asset_type || "Não classificado"}</small>
                                <small>${device.manufacturer || "Fabricante não identificado"}</small>
                            </div>
                        `).join("")
                    }
                </div>

                ${
                    devices.length > 12
                    ? `<p class="topology-more">+ ${devices.length - 12} ativos adicionais</p>`
                    : ""
                }
            `;

            container.appendChild(card);
        });

    } catch (error) {
        console.log(error);

        document.getElementById("topology-list").innerHTML =
            `<p class="empty-state">Erro ao carregar topologia.</p>`;

        document.getElementById("topology-graph").innerHTML =
            `<p class="empty-state">Erro ao carregar mapa.</p>`;
    }
}


document.addEventListener("DOMContentLoaded", () => {
    carregarTopologia();
});