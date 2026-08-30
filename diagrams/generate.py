"""Rebuild additive C4 diagrams while retaining the supplied model IDs."""

from copy import deepcopy
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
PREFIX = "6bDfexBDMjg7O7AECw8N-"
RED = ("#c53932", "#fff0ee")
GREEN = ("#267e42", "#e3f4e7")


def node(root, key, title, detail, x, y, width=250, height=110,
         colors=RED, boundary=False):
    stroke, fill = colors
    style = (
        "rounded=1;whiteSpace=wrap;html=1;fontSize=13;spacing=10;"
        f"fillColor={fill};strokeColor={stroke};strokeWidth=2;"
        "fontColor=#17212b;"
    )
    if boundary:
        style += "fillColor=none;dashed=1;verticalAlign=bottom;align=left;"
    label = f"<b>{escape(title)}</b><br>{escape(detail)}"
    cell = ET.SubElement(root, "mxCell", {
        "id": key, "value": label, "style": style,
        "parent": "1", "vertex": "1",
    })
    ET.SubElement(cell, "mxGeometry", {
        "x": str(x), "y": str(y), "width": str(width),
        "height": str(height), "as": "geometry",
    })
    return cell


def edge(root, key, source, target, label, colors=RED, points=(),
         ports="", dashed=False):
    stroke, _ = colors
    style = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
        "endArrow=block;endFill=1;strokeWidth=2;"
        "fontSize=12;labelBackgroundColor=#ffffff;"
        f"strokeColor={stroke};fontColor={stroke};{ports}"
    )
    if dashed:
        style += "dashed=1;"
    cell = ET.SubElement(root, "mxCell", {
        "id": key, "source": source, "target": target,
        "value": label, "style": style, "parent": "1", "edge": "1",
    })
    geometry = ET.SubElement(cell, "mxGeometry", {
        "relative": "1", "as": "geometry",
    })
    if points:
        array = ET.SubElement(geometry, "Array", {"as": "points"})
        for x, y in points:
            ET.SubElement(array, "mxPoint", {"x": str(x), "y": str(y)})


def write(tree, filename, name, height):
    diagram = tree.find("diagram")
    diagram.set("name", name)
    model = diagram.find("mxGraphModel")
    model.set("pageWidth", "3500")
    model.set("pageHeight", str(height))
    model.set("dx", "3500")
    model.set("dy", str(height))
    ET.indent(tree, space="  ")
    tree.write(HERE / filename, encoding="utf-8", xml_declaration=False)
    print(filename)


def main():
    tree = ET.parse(HERE / "current-c4.drawio")
    root = tree.find("diagram/mxGraphModel/root")
    objects = {obj.get("id"): obj for obj in root.findall("object")}
    for suffix in ("1", "8", "10"):
        cell = objects[PREFIX + suffix].find("mxCell")
        cell.set("style", cell.get("style") +
                 f"strokeColor={RED[0]};strokeWidth=3;")
    boundary = objects[PREFIX + "19"].find("mxCell/mxGeometry")
    boundary.set("height", "1265")

    node(root, "obs-title", "Александрит — C4 Container / целевое решение",
         "Синие элементы: исходная модель. Красные: новые компоненты, "
         "инструментация и связи. Направление подписано на каждой связи.",
         500, 35, 2740, 75)
    node(root, "obs-boundary", "Observability / private network",
         "OTLP и хранилища закрыты; доступ через проверяемые service roles",
         1810, 235, 1450, 1265, boundary=True)
    node(root, "obs-otel", "OpenTelemetry Collector", "OTLP receiver; "
         "allowlist; batch export; stage spans without sampling",
         1850, 300)
    node(root, "obs-proxy", "Trace access proxy", "OIDC / mTLS; "
         "trusted tenant header; internal-only Tempo endpoint",
         2210, 300)
    node(root, "obs-tempo", "Grafana Tempo", "Trace storage, 30 days; "
         "linked operations instead of one 3-week span", 2560, 300)
    node(root, "obs-storage", "Telemetry Object Storage", "Separate "
         "buckets: traces and log snapshots, not customer 3D files",
         2910, 300)
    node(root, "obs-shipper", "Fluent Bit on VMs", "journald / container "
         "JSON logs; redaction; bounded disk buffers", 1850, 690)
    node(root, "obs-opensearch", "OpenSearch", "Structured logs; "
         "FLS/index roles; rollover and snapshots", 2210, 690)
    node(root, "obs-ui", "Grafana / OpenSearch Dashboards", "Metrics, "
         "traces and logs; SSO. Saved views are not access control.",
         2910, 665, 290, 150)
    node(root, "obs-exporters", "Exporters / cloud adapters", "VM / "
         "PostgreSQL / Redis / Object Storage; read-only collection",
         1850, 1080)
    node(root, "obs-prometheus", "Prometheus", "Pull /metrics; "
         "RED / USE / business SLI; HA pair, 30-day retention",
         2210, 1080)
    node(root, "obs-alertmanager", "Alertmanager", "Grouped alerts; "
         "deduplication; critical paging, business queue",
         2560, 1080)
    node(root, "obs-oncall", "Support / on-call", "Responds to alerts; "
         "support has no raw Tempo access", 2910, 1080, 250, 130)
    node(root, "obs-redis", "MES list cache [Redis]", "Cache-Aside; "
         "authoritative list revision remains in MES DB",
         1414, 1320, 240, 110)

    for suffix, name, path_y in (("8", "Shop", 190),
                                  ("10", "CRM", 620),
                                  ("1", "MES", 970)):
        source = PREFIX + suffix
        ports = "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"
        points = [(1750, path_y), (1750, 355)]
        if name == "Shop":
            ports = "exitX=0.5;exitY=0;entryX=0;entryY=0.3;"
            points = [(1030, path_y), (1750, path_y), (1750, 335)]
        edge(root, f"obs-{name}-traces", source, "obs-otel",
             f"{name}: OTLP client spans",
             points=points, ports=ports)
        log_points = [(1780, path_y + 20), (1780, 745)]
        log_ports = "exitX=1;exitY=0.65;entryX=0;entryY=0.5;"
        if name == "Shop":
            log_points = [(1070, 165), (1780, 165), (1780, 720)]
            log_ports = "exitX=0.7;exitY=0;entryX=0;entryY=0.3;"
        edge(root, f"obs-{name}-logs", source, "obs-shipper",
             f"{name}: JSON logs", points=log_points,
             ports=log_ports, dashed=True)

    edge(root, "obs-outbox", PREFIX + "8", PREFIX + "2",
         "NEW: SUBMITTED via outbox / confirmed AMQP publish",
         points=[(1030, 220), (1700, 220), (1700, 700)],
         ports="exitX=0.5;exitY=0;entryX=1;entryY=0.5;")
    edge(root, "obs-cache", PREFIX + "1", "obs-redis",
         "GET / SET DTO; TTL; no business commit in Redis",
         points=[(800, 1035), (800, 1375)],
         ports="exitX=1;exitY=0.85;entryX=0;entryY=0.5;")
    edge(root, "obs-mq-logs", PREFIX + "2", "obs-shipper",
         "broker operational logs", dashed=True)
    edge(root, "obs-trace-export", "obs-otel", "obs-proxy", "OTLP/TLS")
    edge(root, "obs-trace-auth", "obs-proxy", "obs-tempo",
         "authenticated ingest / query")
    edge(root, "obs-trace-objects", "obs-tempo", "obs-storage",
         "trace blocks / HTTPS")
    edge(root, "obs-log-export", "obs-shipper", "obs-opensearch",
         "filtered JSON / HTTPS bulk")
    edge(root, "obs-log-snapshot", "obs-opensearch", "obs-storage",
         "verified snapshots", points=[(2500, 850), (3230, 850),
                                      (3230, 355)])
    edge(root, "obs-log-query", "obs-ui", "obs-opensearch",
         "authorized search / HTTPS")
    edge(root, "obs-trace-query", "obs-ui", "obs-proxy",
         "authorized trace query", points=[(3040, 490), (2340, 490)])
    edge(root, "obs-metric-query", "obs-ui", "obs-prometheus",
         "PromQL / HTTPS", points=[(3050, 960), (2340, 960)])
    edge(root, "obs-pull-exporters", "obs-prometheus", "obs-exporters",
         "scrape /metrics")
    edge(root, "obs-pull-otel", "obs-prometheus", "obs-otel",
         "scrape SDK metric endpoint", points=[(2160, 1000),
                                               (2160, 445), (1980, 445)])
    edge(root, "obs-pull-mq", "obs-prometheus", PREFIX + "2",
         "scrape rabbitmq_prometheus", points=[(2150, 1220),
                                                (1730, 1220), (1730, 740)])
    for suffix, name, y in (("11", "Shop DB", 430),
                            ("32", "MES DB", 1205),
                            ("25", "Object Storage", 925)):
        edge(root, f"obs-stats-{suffix}", "obs-exporters",
             PREFIX + suffix, f"{name}: read-only stats / cloud adapter",
             points=[(1800, y), (1670, y)], dashed=True)
    edge(root, "obs-stats-redis", "obs-exporters", "obs-redis",
         "read-only Redis metrics", points=[(1780, 1400)], dashed=True)
    edge(root, "obs-rules", "obs-prometheus", "obs-alertmanager",
         "alert rules")
    edge(root, "obs-notify", "obs-alertmanager", "obs-oncall",
         "paging / grouped incident")
    edge(root, "obs-log-alert", "obs-opensearch", "obs-oncall",
         "log anomaly notification (no duplicate paging)",
         points=[(2490, 880), (2860, 880), (2860, 1150)])
    edge(root, "obs-access", "obs-oncall", "obs-ui",
         "SSO, permitted roles only")
    write(tree, "c4-observability.drawio", "C4 - observability", 1570)

    extended = deepcopy(tree)
    root = extended.find("diagram/mxGraphModel/root")
    node(root, "lc-boundary", "Дополнение: контроль прохождения заказа",
         "Зелёным добавлен только следующий слой. Красный слой выше "
         "сохранён. Monitor не изменяет заказ и не выполняет replay.",
         500, 1600, 2760, 540, colors=GREEN, boundary=True)
    node(root, "lc-queue", "order.lifecycle.audit", "Independent durable "
         "queue in existing RabbitMQ; does not steal business deliveries",
         560, 1730, 280, 130, GREEN)
    node(root, "lc-monitor", "Order Lifecycle Monitor", "OTLP stage "
         "timeline + event dedup + scheduled read-only reconciliation",
         1000, 1730, 370, 150, GREEN)
    node(root, "lc-state", "Lifecycle state [PostgreSQL]", "Observed and "
         "confirmed stages, source versions, trace links, incident state",
         1560, 1730, 320, 150, GREEN)
    node(root, "lc-support", "Support read API", "Server-side "
         "authorization and field allowlist; order timeline, no raw traces",
         2260, 1730, 340, 150, GREEN)
    edge(root, "lc-binding", PREFIX + "2", "lc-queue",
         "independent audit binding / event copies", GREEN,
         [(1700, 770), (1700, 1530), (700, 1530)])
    edge(root, "lc-events", "lc-queue", "lc-monitor",
         "events; ACK after own state commit", GREEN)
    edge(root, "lc-traces", "obs-otel", "lc-monitor",
         "OTLP stage spans BEFORE sampling", GREEN,
         [(3350, 450), (3350, 1550), (1180, 1550)],
         "exitX=1;exitY=0.8;entryX=0.5;entryY=0;")
    edge(root, "lc-persist", "lc-monitor", "lc-state",
         "transactional upsert / dedup", GREEN)
    edge(root, "lc-support-read", "lc-support", "lc-state",
         "read-only incident / timeline query", GREEN)
    edge(root, "lc-support-access", "obs-oncall", "lc-support",
         "support role / HTTPS", GREEN,
         [(3100, 1640), (2430, 1640)])
    edge(root, "lc-metrics", "obs-prometheus", "lc-monitor",
         "scrape grouped SLI; no order IDs in labels", GREEN,
         [(2180, 1565), (1410, 1565), (1410, 1810)])
    edge(root, "lc-reconcile-shop", "lc-monitor", PREFIX + "8",
         "read-only order reconciliation", GREEN,
         [(470, 1930), (470, 130), (1030, 130)],
         "exitX=0.2;exitY=1;entryX=0.5;entryY=0;", True)
    edge(root, "lc-reconcile-crm", "lc-monitor", PREFIX + "10",
         "read-only order reconciliation", GREEN,
         [(1740, 1970), (1740, 590)],
         "exitX=0.8;exitY=1;entryX=1;entryY=0.3;", True)
    edge(root, "lc-reconcile-mes", "lc-monitor", PREFIX + "1",
         "read-only orders / durable jobs", GREEN,
         [(450, 1900), (450, 950)],
         "exitX=0.1;exitY=1;entryX=0;entryY=0.5;", True)
    write(extended, "order-lifecycle-alerting.drawio",
          "C4 - observability and lifecycle", 2210)


if __name__ == "__main__":
    main()
