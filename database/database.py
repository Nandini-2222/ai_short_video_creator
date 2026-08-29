import sqlite3

# ==========================================================
# DATABASE CONNECTION
# ==========================================================

conn = sqlite3.connect(
    "creator_studio.db",
    check_same_thread=False
)

cursor = conn.cursor()

# ==========================================================
# CREATE PROJECT TABLE
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS projects (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    topic TEXT,

    research TEXT,

    story_plan TEXT,

    script TEXT,

    seo TEXT,

    thumbnail TEXT,

    video TEXT,

    status TEXT DEFAULT 'Research',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()

# ==========================================================
# DATABASE MIGRATION
# (For Existing Databases)
# ==========================================================

NEW_COLUMNS = [

    ("story_plan", "TEXT"),
    ("script", "TEXT"),
    ("seo", "TEXT"),
    ("thumbnail", "TEXT"),
    ("video", "TEXT"),
    ("status", "TEXT DEFAULT 'Research'"),
    ("updated_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")

]

for column, datatype in NEW_COLUMNS:

    try:

        cursor.execute(
            f"ALTER TABLE projects ADD COLUMN {column} {datatype}"
        )

        conn.commit()

    except sqlite3.OperationalError:
        pass


# ==========================================================
# CREATE PROJECT
# ==========================================================

def save_project(topic, research):

    cursor.execute(
        """
        INSERT INTO projects
        (
            topic,
            research,
            status
        )
        VALUES (?, ?, ?)
        """,
        (
            topic,
            research,
            "Research Completed"
        )
    )

    conn.commit()

    return cursor.lastrowid


# ==========================================================
# GENERIC PROJECT UPDATE
# ==========================================================

ALLOWED_FIELDS = {

    "story_plan",
    "script",
    "seo",
    "thumbnail",
    "video"

}


def update_project_field(project_id, field, value):

    if field not in ALLOWED_FIELDS:

        raise ValueError(f"Invalid database field: {field}")

    query = f"""
    UPDATE projects
    SET
        {field} = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
    """

    cursor.execute(
        query,
        (
            value,
            project_id
        )
    )

    conn.commit()


# ==========================================================
# UPDATE PROJECT STATUS
# ==========================================================

def update_status(project_id, status):

    cursor.execute(
        """
        UPDATE projects

        SET

            status = ?,
            updated_at = CURRENT_TIMESTAMP

        WHERE id = ?
        """,
        (
            status,
            project_id
        )
    )

    conn.commit()


# ==========================================================
# STORY PLANNER
# ==========================================================

def update_story_plan(project_id, story_plan):

    update_project_field(
        project_id,
        "story_plan",
        story_plan
    )

    update_status(
        project_id,
        "Story Planner Completed"
    )


# ==========================================================
# SCRIPT
# ==========================================================

def update_script(project_id, script):

    update_project_field(
        project_id,
        "script",
        script
    )

    update_status(
        project_id,
        "Script Generated"
    )


# ==========================================================
# SEO
# ==========================================================

def update_seo(project_id, seo):

    update_project_field(
        project_id,
        "seo",
        seo
    )

    update_status(
        project_id,
        "SEO Completed"
    )


# ==========================================================
# THUMBNAIL
# ==========================================================

def update_thumbnail(project_id, thumbnail):

    update_project_field(
        project_id,
        "thumbnail",
        thumbnail
    )

    update_status(
        project_id,
        "Thumbnail Generated"
    )


# ==========================================================
# VIDEO
# ==========================================================

def update_video(project_id, video):

    update_project_field(
        project_id,
        "video",
        video
    )

    update_status(
        project_id,
        "Video Generated"
    )


# ==========================================================
# GET ALL PROJECTS
# ==========================================================

def get_projects():

    cursor.execute(
        """
        SELECT

            id,

            topic,

            status,

            created_at,

            updated_at

        FROM projects

        ORDER BY id DESC
        """
    )

    return cursor.fetchall()


# ==========================================================
# GET SINGLE PROJECT
# ==========================================================

def get_project(project_id):

    cursor.execute(
        """
        SELECT *

        FROM projects

        WHERE id = ?
        """,
        (
            project_id,
        )
    )

    return cursor.fetchone()


# ==========================================================
# GET LATEST PROJECT
# ==========================================================

def get_latest_project():

    cursor.execute(
        """
        SELECT *

        FROM projects

        ORDER BY id DESC

        LIMIT 1
        """
    )

    return cursor.fetchone()


# ==========================================================
# DELETE PROJECT
# ==========================================================

def delete_project(project_id):

    cursor.execute(
        """
        DELETE

        FROM projects

        WHERE id = ?
        """,
        (
            project_id,
        )
    )

    conn.commit()


# ==========================================================
# RESET PROJECT DATA
# ==========================================================

def reset_project(project_id):

    cursor.execute(
        """
        UPDATE projects

        SET

            story_plan = NULL,
            script = NULL,
            seo = NULL,
            thumbnail = NULL,
            video = NULL,
            status = 'Research Completed',
            updated_at = CURRENT_TIMESTAMP

        WHERE id = ?
        """,
        (
            project_id,
        )
    )

    conn.commit()


# ==========================================================
# CLOSE DATABASE
# ==========================================================

def close_database():

    conn.close()