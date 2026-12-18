import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_knowledge_graph_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS knowledge_nodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            node_type TEXT DEFAULT 'concept',
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS knowledge_edges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            source_node_id INTEGER NOT NULL,
            target_node_id INTEGER NOT NULL,
            relationship TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (source_node_id)
                REFERENCES knowledge_nodes(id),
            FOREIGN KEY (target_node_id)
                REFERENCES knowledge_nodes(id)
        )
    """)

    connection.commit()
    connection.close()


def create_node(
    user_id,
    name,
    node_type="concept",
    description=""
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO knowledge_nodes
        (user_id, name, node_type, description)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        name,
        node_type,
        description
    ))

    node_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return node_id


def create_edge(
    user_id,
    source_node_id,
    target_node_id,
    relationship
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO knowledge_edges
        (user_id, source_node_id, target_node_id, relationship)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        source_node_id,
        target_node_id,
        relationship
    ))

    edge_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return edge_id


def get_nodes(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            node_type,
            description,
            created_at
        FROM knowledge_nodes
        WHERE user_id = ?
        ORDER BY id
    """, (user_id,))

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_edges(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            source_node_id,
            target_node_id,
            relationship,
            created_at
        FROM knowledge_edges
        WHERE user_id = ?
        ORDER BY id
    """, (user_id,))

    rows = cursor.fetchall()

    connection.close()

    return rows

def search_knowledge_graph(user_id, query):
    connection = get_connection()
    cursor = connection.cursor()

    query_words = [
        word.strip().lower()
        for word in query.split()
        if len(word.strip()) >= 3
    ]

    if not query_words:
        connection.close()
        return {
            "nodes": [],
            "edges": []
        }

    # -----------------------------------------
    # 1. FIND NODES MATCHING THE QUERY
    # -----------------------------------------

    conditions = []
    parameters = [user_id]

    for word in query_words:
        conditions.append(
            "(LOWER(name) LIKE ? OR LOWER(description) LIKE ?)"
        )

        parameters.extend([
            f"%{word}%",
            f"%{word}%"
        ])

    node_query = f"""
        SELECT
            id,
            name,
            node_type,
            description,
            created_at
        FROM knowledge_nodes
        WHERE user_id = ?
        AND (
            {" OR ".join(conditions)}
        )
        ORDER BY id
    """

    cursor.execute(
        node_query,
        parameters
    )

    node_rows = cursor.fetchall()

    matched_node_ids = {
        row[0]
        for row in node_rows
    }

    if not matched_node_ids:
        connection.close()

        return {
            "nodes": [],
            "edges": []
        }

    # -----------------------------------------
    # 2. FIND EDGES CONNECTED TO MATCHING NODES
    # -----------------------------------------

    placeholders = ",".join(
        ["?"] * len(matched_node_ids)
    )

    edge_query = f"""
        SELECT
            id,
            source_node_id,
            target_node_id,
            relationship
        FROM knowledge_edges
        WHERE user_id = ?
        AND (
            source_node_id IN ({placeholders})
            OR target_node_id IN ({placeholders})
        )
        ORDER BY id
    """

    edge_parameters = (
        [user_id]
        + list(matched_node_ids)
        + list(matched_node_ids)
    )

    cursor.execute(
        edge_query,
        edge_parameters
    )

    edge_rows = cursor.fetchall()

    # -----------------------------------------
    # 3. FIND CONNECTED NODE IDs
    # -----------------------------------------

    connected_node_ids = set()

    for row in edge_rows:
        source_id = row[1]
        target_id = row[2]

        connected_node_ids.add(source_id)
        connected_node_ids.add(target_id)

    # -----------------------------------------
    # 4. LOAD ALL CONNECTED NODES
    # -----------------------------------------

    all_node_ids = (
        matched_node_ids
        | connected_node_ids
    )

    placeholders = ",".join(
        ["?"] * len(all_node_ids)
    )

    connected_nodes_query = f"""
        SELECT
            id,
            name,
            node_type,
            description,
            created_at
        FROM knowledge_nodes
        WHERE user_id = ?
        AND id IN ({placeholders})
        ORDER BY id
    """

    connected_node_parameters = (
        [user_id]
        + list(all_node_ids)
    )

    cursor.execute(
        connected_nodes_query,
        connected_node_parameters
    )

    all_node_rows = cursor.fetchall()

    connection.close()

    # -----------------------------------------
    # 5. RETURN COMPLETE GRAPH CONTEXT
    # -----------------------------------------

    return {
        "nodes": [
            {
                "id": row[0],
                "name": row[1],
                "node_type": row[2],
                "description": row[3],
                "created_at": row[4]
            }
            for row in all_node_rows
        ],

        "edges": [
            {
                "id": row[0],
                "source_node_id": row[1],
                "target_node_id": row[2],
                "relationship": row[3]
            }
            for row in edge_rows
        ]
    }