"""Knowledge graph construction with NetworkX -> JSON for React Flow.
Factual edges come from retrieved metadata; recommended/inferred edges are
labelled inferred=True. No Neo4j / Graph RAG in Mid Review 1."""
import networkx as nx


def build_graph(title, papers, similarity, recommendations):
    g = nx.DiGraph()
    g.add_node("project", label=title, type="project")
    for p in papers:
        pid = f"paper:{p['id']}"
        g.add_node(pid, label=p["title"][:80], type="paper")
        g.add_edge("project", pid, label="RELATED_TO", inferred=False)
        for author in (p.get("authors") or [])[:2]:
            aid = f"author:{author}"
            g.add_node(aid, label=author, type="author")
            g.add_edge(pid, aid, label="AUTHORED_BY", inferred=False)
        for topic in (p.get("topics") or [])[:2]:
            tid = f"topic:{topic}"
            g.add_node(tid, label=topic, type="topic")
            g.add_edge(pid, tid, label="BELONGS_TO_TOPIC", inferred=False)
    for rec in recommendations:
        tid = f"tech:{rec['name']}"
        g.add_node(tid, label=rec["name"], type="technology")
        g.add_edge("project", tid, label="RECOMMENDS_TECHNOLOGY", inferred=True)
    nodes = [{"id": n, "label": d["label"], "type": d["type"]} for n, d in g.nodes(data=True)]
    edges = [{"id": f"{u}->{v}:{d['label']}", "source": u, "target": v,
              "label": d["label"], "inferred": bool(d["inferred"])}
             for u, v, d in g.edges(data=True)]
    return {"nodes": nodes, "edges": edges}
