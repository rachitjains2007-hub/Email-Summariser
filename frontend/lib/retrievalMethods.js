export const RETRIEVAL_METHODS = [
  {
    id: "no_rag",
    label: "No RAG",
    tagline: "Recent inbox only",
    description: "Uses only the most recent emails with no similarity scoring or graph traversal. Fastest, least contextual.",
    color: "kraftdark",
  },
  {
    id: "vector_rag",
    label: "Vector RAG",
    tagline: "Semantic similarity",
    description: "Embeds every email and ranks by cosine similarity to your query. Good for topical relevance.",
    color: "sorted",
  },
  {
    id: "graph_rag",
    label: "GraphRAG",
    tagline: "Relationship traversal",
    description: "Builds a graph of senders, threads, and shared entities, then ranks by graph centrality and traversal from query terms. Good for relational context.",
    color: "stamp",
  },
];

export function getMethodMeta(id) {
  return RETRIEVAL_METHODS.find((m) => m.id === id) || RETRIEVAL_METHODS[1];
}

export const COLOR_CLASSES = {
  kraftdark: {
    text: "text-kraftdark",
    border: "border-kraftdark",
    bg: "bg-kraftdark",
  },
  sorted: {
    text: "text-sorted",
    border: "border-sorted",
    bg: "bg-sorted",
  },
  stamp: {
    text: "text-stamp",
    border: "border-stamp",
    bg: "bg-stamp",
  },
  seal: {
    text: "text-seal",
    border: "border-seal",
    bg: "bg-seal",
  },
};
