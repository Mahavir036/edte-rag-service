from neo4j import Driver


class GraphStorage:
    """Store documents and chunks in Neo4j."""

    def __init__(self, driver: Driver) -> None:
        self.driver = driver

    def create_document(
        self,
        urn: str,
        title: str,
        uri: str,
    ) -> None:
        query = """
        MERGE (d:Document {urn: $urn})
        SET d.title = $title,
            d.uri = $uri
        """

        with self.driver.session() as session:
            session.run(
                query,
                urn=urn,
                title=title,
                uri=uri,
            )

    def create_chunk(
        self,
        urn: str,
        text: str,
        chunk_index: int,
        document_urn: str,
        embedding: list[float] | None = None,
    ) -> None:
        """Store a document chunk and its embedding in Neo4j."""

        query = """MATCH (d:Document {urn: $document_urn})
           MERGE (c:DocumentChunk {urn: $urn})
           SET c.text = $text,
            c.chunk_index = $chunk_index,
            c.embedding = $embedding
           MERGE (d)-[:CONTAINS]->(c)"""

        with self.driver.session() as session:
            session.run(
                query,
                urn=urn,
                text=text,
                chunk_index=chunk_index,
                document_urn=document_urn,
                embedding=embedding, )

    def create_entity_reference(
        self,
        chunk_urn: str,
        entity_urn: str,
        entity_type: str,
    ) -> None:
        """ Create an entity and link it to a document chunk."""

        labels = {
            "systems": "System",
            "resources": "Resource",
            "roles": "Role"
        }
        if entity_type not in labels:
            raise ValueError(f"Unsupported entity type : {entity_type}")
        label = labels[entity_type]

        query = f"""MATCH (c:DocumentChunk {{urn:$chunk_urn}})
       MERGE (e:{label} {{urn : $entity_urn}})
       MERGE (c)-[:REFERENCES]->(e)
        """

        with self.driver.session() as session:
            session.run(
                query,
                chunk_urn=chunk_urn,
                entity_urn=entity_urn,

            )

    def search_similar_chunks(
        self,
        embedding: list[float],
        top_k: int = 3,
    ) -> list[dict[str, object]]:
        """Find the most similar document chunks using vector search"""

        query = """ CALL db.index.vector.queryNodes(
          'document_chunk_embedding_index', $top_k, $embedding 
          )
           YIELD node,score
            RETURN 
           node.urn AS chunk_urn,
            node.text AS text,
            score 
            ORDER BY score DESC
          """

        with self.driver.session() as session:
            result = session.run(
                query,
                top_k=top_k,
                embedding=embedding
            )
            return result.data()

    def expand_graph_context(
            self,
            chunk_urn: str,
            max_hops: int = 2,
    ) -> list[dict[str, object]]:
        """Retrieve related actors and process steps within  graph hops."""

        if max_hops not in (1, 2):
            raise ValueError("max_hops must be 1 or 2")

        query = f"""MATCH (c:DocumentChunk {{urn: $chunk_urn}})
         -[:REFERENCES]->(entity) OPTIONAL MATCH path =
         (entity)-[*1..{max_hops}]-(related) WHERE related:Actor 
         OR related:ProcessStep 
         WITH entity,
         collect(DISTINCT CASE WHEN related:Actor THEN related.urn END) AS related_actors,
         collect(DISTINCT CASE WHEN related:ProcessStep THEN related.urn END) AS 
         related_process_steps,
         collect (DISTINCT [r IN relationships(path)| type(r)])
         AS connection_types
         RETURN entity.urn AS entity_urn,
         related_actors,
         related_process_steps,
         connection_types AS connection_type"""

        

        with self.driver.session() as session:
            result = session.run(
                query,
                chunk_urn=chunk_urn,
            )
            return result.data()
