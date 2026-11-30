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
    )   -> None:
        query = """
        MATCH (d:Document {urn: $document_urn})
        MERGE (c:DocumentChunk {urn: $urn})
        SET c.text = $text,
            c.chunk_index = $chunk_index
        MERGE (d)-[:CONTAINS]->(c)
        """

        with self.driver.session() as session:
            session.run(
                query,
                urn=urn,
                text=text,
                chunk_index=chunk_index,
                document_urn=document_urn,
            )
