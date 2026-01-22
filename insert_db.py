import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "database": "production",
    "user": "postgres",
    "password": "CHANGE_ME"
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id SERIAL PRIMARY KEY,
        title TEXT,
        company TEXT,
        link TEXT UNIQUE
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS skills (
        id SERIAL PRIMARY KEY,
        name TEXT UNIQUE
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS job_skills (
        job_id INT REFERENCES jobs(id),
        skill_id INT REFERENCES skills(id),
        PRIMARY KEY (job_id, skill_id)
    );
    """)

    conn.commit()
    cur.close()
    conn.close()


def insert_job(job):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO jobs (title, company, link)
        VALUES (%s, %s, %s)
        ON CONFLICT (link) DO NOTHING
        RETURNING id;
    """, (job["title"], job["company"], job["link"]))

    job_id = cur.fetchone()
    conn.commit()

    if job_id:
        job_id = job_id[0]
    else:
        cur.execute("SELECT id FROM jobs WHERE link = %s", (job["link"],))
        job_id = cur.fetchone()[0]

    cur.close()
    conn.close()
    return job_id


def insert_skills(job_id, skills):
    conn = get_connection()
    cur = conn.cursor()

    for skill in skills:
        cur.execute("""
            INSERT INTO skills (name)
            VALUES (%s)
            ON CONFLICT (name) DO NOTHING;
        """, (skill,))

        cur.execute("SELECT id FROM skills WHERE name = %s", (skill,))
        skill_id = cur.fetchone()[0]

        cur.execute("""
            INSERT INTO job_skills (job_id, skill_id)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING;
        """, (job_id, skill_id))

    conn.commit()
    cur.close()
    conn.close()

def reset_database():
    """
    Nettoie les données de la base avant une nouvelle recherche.
    Les tables sont vidées mais la structure et les vues restent intactes.
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("TRUNCATE TABLE job_skills RESTART IDENTITY CASCADE;")
    cur.execute("TRUNCATE TABLE jobs RESTART IDENTITY CASCADE;")
    cur.execute("TRUNCATE TABLE skills RESTART IDENTITY CASCADE;")

    conn.commit()
    cur.close()
    conn.close()

    print("🧹 Base de données nettoyée (anciennes données supprimées)")


