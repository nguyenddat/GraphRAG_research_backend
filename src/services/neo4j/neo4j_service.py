from neo4j import GraphDatabase
from core.setting import config
from models.service_models.graph import GraphBuildResult

class Neo4jService:
    """Class quản lý kết nối tới Neo4j"""

    def __init__(self):
        self.driver = GraphDatabase.driver(
            config.neo4j_uri,
            auth=(config.neo4j_user, config.neo4j_password)
        )
        self._ensure_vector_indexes()

    def _ensure_vector_indexes(self):
        """Tự động tạo vector index nếu chưa tồn tại"""
        with self.driver.session() as session:
            dimension = 1536

            session.run(f"""
                CREATE VECTOR INDEX feature_embedding_index IF NOT EXISTS
                FOR (f:Feature)
                ON (f.embedding)
                OPTIONS {{
                    indexConfig: {{
                        `vector.dimensions`: {dimension},
                        `vector.similarity_function`: 'cosine'
                    }}
                }}
            """)

            session.run(f"""
                CREATE VECTOR INDEX step_embedding_index IF NOT EXISTS
                FOR (s:Step)
                ON (s.embedding)
                OPTIONS {{
                    indexConfig: {{
                        `vector.dimensions`: {dimension},
                        `vector.similarity_function`: 'cosine'
                    }}
                }}
            """)

    def save_graph(self, doc_id: int, result: GraphBuildResult):
        with self.driver.session() as session:
            session.execute_write(self._create_graph, doc_id, result)

    def test_connection(self):
        with self.driver.session() as session:
            result = session.run("RETURN 1 AS number")
            return result.single()["number"]

    def close(self):
        self.driver.close()

    def _create_graph(self, tx, doc_id: int, result: GraphBuildResult):
        tx.run("""
            MERGE (f:Feature {id: $id})
            SET f.content = $content,
                f.embedding = $embedding,
                f.doc_id = $doc_id
            """,
            id=str(result.feature.id),
            content=result.feature.content,
            embedding=result.feature.embedding,
            doc_id=str(doc_id),
        )                                               # tạo feature

        tx.run("""
            MERGE (u:IntendedUser {id: $id})
            SET u.content = $content
            """,
            id=str(result.intended_user.id),
            content=result.intended_user.content
        )                                               # tạo intended user
    
        tx.run("""
            MERGE (i:Instruction {id: $id})
            SET i.content = $content
            """,
            id=str(result.instruction.id),
            content=result.instruction.content
        )                                               # tạo instruction

        tx.run("""
            UNWIND $steps AS s
            MERGE (n:Step {id: s.id})
            SET n.summary = s.summary,
                n.content = s.content,
                n.embedding = s.embedding
        """,
        steps=[
            {
                "id": str(s.id),
                "summary": s.summary,
                "content": s.content,
                "embedding": s.embedding
            }
            for s in result.steps
        ])                                              # tạo step

        # RELATIONSHIPS
        tx.run("""
            MATCH (f:Feature {id: $fid})
            MATCH (u:IntendedUser {id: $uid})
            MERGE (f)-[:FOR_USER]->(u)
            """,
            fid=str(result.feature.id),
            uid=str(result.intended_user.id)
        )                                               # feature cho intended user

        tx.run("""
            MATCH (f:Feature {id: $fid})
            MATCH (i:Instruction {id: $iid})
            MERGE (f)-[:HAS_INSTRUCTION]->(i)
            """,
            fid=str(result.feature.id),
            iid=str(result.instruction.id)
        )                                               # feature cho instruction

        tx.run("""
            UNWIND $steps AS sid
            MATCH (i:Instruction {id: $iid})
            MATCH (s:Step {id: sid})
            MERGE (i)-[:HAS_STEP]->(s)
            """,
            iid=str(result.instruction.id),
            steps=[str(s.id) for s in result.steps]
        )                                               # instruction cho step

        tx.run("""
            UNWIND $edges AS e
            MATCH (s1:Step {id: e.src})
            MATCH (s2:Step {id: e.tgt})
            MERGE (s1)-[r:NEXT]->(s2)
            SET r.condition = e.condition
            """,
            edges=[
                {
                    "src": str(e.from_step),
                    "tgt": str(e.to_step),
                    "condition": e.condition
                }
                for e in result.step_edges
            ]
        )                                              # step cho step
    
    def get_feature_by_doc_id(self, doc_id: int):
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (f:Feature)
                WHERE f.doc_id = $doc_id
                RETURN f.id AS id, f.content AS content, f.embedding AS embedding
                """,
                doc_id=str(doc_id)
            )
            return result.single() 
        
    def semantic_search_step(self, query_embedding, feature_id: str, top_k=5):
        with self.driver.session() as session:
            result = session.run("""
                CALL db.index.vector.queryNodes(
                    'step_embedding_index',
                    $topK,
                    $embedding
                )
                YIELD node, score
                MATCH (i:Instruction)-[:HAS_STEP]->(node)
                MATCH (f:Feature {id: $feature_id})-[:HAS_INSTRUCTION]->(i)
                RETURN node.id AS id,
                    node.summary AS summary,
                    node.content AS content,
                    score
                ORDER BY score DESC
            """,
            topK=top_k,
            embedding=query_embedding,
            feature_id=feature_id
            )

            return [record.data() for record in result]
    
    def get_boundary_steps(self, feature_id: str):
        with self.driver.session() as session:
            result = session.run("""
                MATCH (f:Feature {id: $feature_id})-[:HAS_INSTRUCTION]->(i)
                MATCH (i)-[:HAS_STEP]->(s:Step)

                OPTIONAL MATCH (prev:Step)-[:NEXT]->(s)
                WITH s, prev
                WHERE prev IS NULL
                WITH s AS first_step

                MATCH (f:Feature {id: $feature_id})-[:HAS_INSTRUCTION]->(i2)
                MATCH (i2)-[:HAS_STEP]->(s2:Step)
                OPTIONAL MATCH (s2)-[:NEXT]->(next:Step)
                WITH first_step, s2, next
                WHERE next IS NULL

                RETURN 
                    first_step.id AS first_id,
                    first_step.content AS first_content,
                    s2.id AS last_id,
                    s2.content AS last_content
            """, feature_id=feature_id)

            return result.single()
    
    def find_shortest_path(self, start_id: str, end_id: str):
        with self.driver.session() as session:
            result = session.run("""
                MATCH (start:Step {id: $start_id})
                MATCH (end:Step {id: $end_id})
                MATCH p = shortestPath((start)-[:NEXT*]->(end))
                RETURN [node IN nodes(p) | {
                    id: node.id,
                    summary: node.summary,
                    content: node.content
                }] AS steps
            """,
            start_id=start_id,
            end_id=end_id
            )

            record = result.single()
            if record:
                return record["steps"]
            return []

neo4j_service = Neo4jService()