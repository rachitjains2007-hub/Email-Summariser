from typing import List, Dict, Set
import networkx as nx
from app.rag.base import BaseRetriever, RetrievalResult
from app.rag.embeddings import tokenize
from app.models.orm_models import Email

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "to", "of", "in", "on",
    "for", "and", "or", "with", "this", "that", "it", "your", "you", "we",
    "our", "will", "be", "as", "at", "by", "from", "has", "have", "not",
}


class GraphRagRetriever(BaseRetriever):
    name = "graph_rag"

    def _extract_entities(self, email: Email) -> Set[str]:
        text = f"{email.subject or ''} {email.body or email.snippet or ''}"
        tokens = tokenize(text)
        entities = {t for t in tokens if len(t) > 3 and t not in STOPWORDS}
        entities.add(f"sender::{email.sender}")
        if email.thread_id:
            entities.add(f"thread::{email.thread_id}")
        return entities

    def _build_graph(self, emails: List[Email]) -> nx.Graph:
        graph = nx.Graph()
        entity_map: Dict[str, Set[str]] = {}

        for email in emails:
            graph.add_node(email.id, kind="email", subject=email.subject, sender=email.sender)
            entities = self._extract_entities(email)
            for entity in entities:
                if entity not in graph:
                    graph.add_node(entity, kind="entity")
                graph.add_edge(email.id, entity, weight=1.0)
                entity_map.setdefault(entity, set()).add(email.id)

        for entity, email_ids in entity_map.items():
            email_list = list(email_ids)
            for i in range(len(email_list)):
                for j in range(i + 1, len(email_list)):
                    if graph.has_edge(email_list[i], email_list[j]):
                        graph[email_list[i]][email_list[j]]["weight"] += 1
                    else:
                        graph.add_edge(email_list[i], email_list[j], weight=1)

        return graph

    def retrieve(self, query: str, top_k: int = 5) -> List[RetrievalResult]:
        emails = self.db.query(Email).filter(Email.user_id == self.user_id).all()
        if not emails:
            return []

        email_by_id = {e.id: e for e in emails}
        graph = self._build_graph(emails)

        query_entities = {t for t in tokenize(query) if len(t) > 3 and t not in STOPWORDS}

        seed_nodes = [entity for entity in query_entities if entity in graph]

        scores: Dict[str, float] = {e.id: 0.0 for e in emails}

        if seed_nodes:
            personalization = {node: 1.0 for node in seed_nodes}
            try:
                pagerank_scores = nx.pagerank(
                    graph, alpha=0.85, personalization=personalization,
                    max_iter=100, weight="weight"
                )
            except Exception:
                pagerank_scores = {}

            for node, score in pagerank_scores.items():
                if node in scores:
                    scores[node] = score

            for seed in seed_nodes:
                for neighbor in graph.neighbors(seed):
                    if neighbor in scores:
                        edge_weight = graph[seed][neighbor].get("weight", 1.0)
                        scores[neighbor] += 0.05 * edge_weight
        else:
            for email in emails:
                degree = graph.degree(email.id) if email.id in graph else 0
                scores[email.id] = degree

        ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)

        results = []
        for email_id, score in ranked[:top_k]:
            email = email_by_id.get(email_id)
            if not email:
                continue
            connected_entities = [
                n for n in graph.neighbors(email_id)
                if graph.nodes[n].get("kind") == "entity" and n in query_entities
            ] if email_id in graph else []
            reason = f"graph traversal via shared entities: {', '.join(connected_entities[:3])}" if connected_entities else "graph centrality"
            content = f"From: {email.sender_name or email.sender} | Subject: {email.subject} | {email.snippet or ''}"
            results.append(RetrievalResult(email_id=email.id, content=content, score=float(score), reason=reason))

        return results
