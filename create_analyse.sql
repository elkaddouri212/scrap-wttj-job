/* ============================================================
   ANALYSE DES OFFRES DATA – WELCOME TO THE JUNGLE
   Auteur : Mohammed EL KADDOURI
   Objectif : Analyse marché emploi data & compétences
   ============================================================ */


CREATE TABLE IF NOT EXISTS jobs (
        id SERIAL PRIMARY KEY,
        title TEXT,
        company TEXT,
        link TEXT UNIQUE
    );

CREATE TABLE IF NOT EXISTS skills (
        id SERIAL PRIMARY KEY,
        name TEXT UNIQUE
    );

CREATE TABLE IF NOT EXISTS job_skills (
        job_id INT REFERENCES jobs(id),
        skill_id INT REFERENCES skills(id),
        PRIMARY KEY (job_id, skill_id)
    );

/* ============================================================
    VUE PRINCIPALE : OFFRES + COMPÉTENCES (lisible)
   ============================================================ */

CREATE OR REPLACE VIEW v_jobs_with_skills AS
SELECT
    j.id,
    j.title,
    j.company,
    j.link,
    STRING_AGG(s.name, ', ' ORDER BY s.name) AS skills
FROM jobs j
LEFT JOIN job_skills js ON j.id = js.job_id
LEFT JOIN skills s ON s.id = js.skill_id
GROUP BY j.id, j.title, j.company, j.link;


/* ============================================================
    TOP COMPÉTENCES LES PLUS DEMANDÉES
   ============================================================ */

CREATE OR REPLACE VIEW v_top_skills AS
SELECT
    s.name AS skill,
    COUNT(js.job_id) AS occurrences
FROM skills s
JOIN job_skills js ON s.id = js.skill_id
GROUP BY s.name
ORDER BY occurrences DESC;


/* ============================================================
    OFFRES DATA AVEC SCORE GLOBAL
   Score basé sur le nombre de compétences détectées
   ============================================================ */

CREATE OR REPLACE VIEW v_jobs_with_score AS
SELECT
    j.id,
    j.title,
    j.company,
    COUNT(js.skill_id) AS skill_count
FROM jobs j
LEFT JOIN job_skills js ON j.id = js.job_id
GROUP BY j.id, j.title, j.company
ORDER BY skill_count DESC;


/* ============================================================
    OFFRES "DATA AVANCÉES"
   (au moins 4 compétences détectées)
   ============================================================ */

CREATE OR REPLACE VIEW v_advanced_data_jobs AS
SELECT *
FROM v_jobs_with_score
WHERE skill_count >= 4;


/* ============================================================
    COMPÉTENCES PAR ENTREPRISE
   (quelles stacks par boîte)
   ============================================================ */

CREATE OR REPLACE VIEW v_company_skills AS
SELECT
    j.company,
    STRING_AGG(DISTINCT s.name, ', ' ORDER BY s.name) AS skills
FROM jobs j
JOIN job_skills js ON j.id = js.job_id
JOIN skills s ON s.id = js.skill_id
GROUP BY j.company;


/* ============================================================
    OFFRES CONTENANT IA
   ============================================================ */

CREATE OR REPLACE VIEW v_ai_jobs AS
SELECT
    j.id,
    j.title,
    j.company
FROM jobs j
JOIN job_skills js ON j.id = js.job_id
JOIN skills s ON s.id = js.skill_id
WHERE s.name = 'ia';


/* ============================================================
    COMPÉTENCES RARES
   (présentes dans moins de 3 offres)
   ============================================================ */

CREATE OR REPLACE VIEW v_rare_skills AS
SELECT
    s.name,
    COUNT(js.job_id) AS occurrences
FROM skills s
JOIN job_skills js ON s.id = js.skill_id
GROUP BY s.name
HAVING COUNT(js.job_id) < 3
ORDER BY occurrences;


/* ============================================================
    OFFRES PAR ENTREPRISE (volume)
   ============================================================ */

CREATE OR REPLACE VIEW v_jobs_per_company AS
SELECT
    company,
    COUNT(*) AS job_count
FROM jobs
GROUP BY company
ORDER BY job_count DESC;

/* ============================================================
   VUE MÉTIER : v_job_business_score
   ------------------------------------------------------------
   Objectif :
   Cette vue calcule un score métier global pour chaque offre
   d’emploi Data collectée sur Welcome to the Jungle, afin de
   qualifier automatiquement la valeur stratégique des offres
   sur le marché de l’emploi.

   Le score est normalisé sur 100 points et repose sur quatre
   critères principaux :

    Richesse de l’offre (0 à 40 points)
      - Basée sur le nombre de compétences détectées dans
        l’offre (skill_count).
      - Plus une offre demande de compétences, plus elle est
        considérée comme complexe et exigeante.

    Compétences stratégiques (0 ou 30 points)
      - Attribution de points si l’offre contient au moins
        une compétence considérée comme stratégique sur le
        marché Data (IA, Cloud, DevOps, ETL).

    Rareté des compétences (0 ou 20 points)
      - Attribution de points si l’offre contient au moins
        une compétence rare, c’est-à-dire présente dans un
        faible nombre d’offres (vue v_rare_skills).

    Enrichissement de l’offre (0 ou 10 points)
      - L’offre est considérée comme enrichie si plusieurs
        compétences ont pu être détectées automatiquement.

   À partir de ce score, chaque offre est classée dans une
   catégorie métier :
      - "Stratégique" : offre à très forte valeur sur le marché
      - "Rare"        : offre spécialisée et recherchée
      - "Intéressante": offre standard du marché Data

   Cette vue permet une lecture métier du marché de l’emploi
   Data et constitue la base pour des analyses avancées,
   dashboards et recommandations.
 ============================================================ */

CREATE OR REPLACE VIEW v_job_business_score AS
SELECT
    j.id,
    j.title,
    j.company,
    j.link,
    js.skill_count,

    /* =====================
       SCORE MÉTIER
       ===================== */

    (
        /* A — Richesse de l’offre */
        CASE
            WHEN js.skill_count >= 6 THEN 40
            WHEN js.skill_count >= 4 THEN 30
            WHEN js.skill_count >= 2 THEN 20
            ELSE 10
        END

        +

        /* B — Compétence stratégique */
        CASE
            WHEN EXISTS (
                SELECT 1
                FROM job_skills jsk
                JOIN skills s ON s.id = jsk.skill_id
                WHERE jsk.job_id = j.id
                AND s.name IN ('ia', 'gcp', 'aws', 'devops', 'etl')
            ) THEN 30
            ELSE 0
        END

        +

        /* C — Compétence rare */
        CASE
            WHEN EXISTS (
                SELECT 1
                FROM job_skills jsk
                JOIN v_rare_skills rs ON rs.name = (
                    SELECT s2.name
                    FROM skills s2
                    WHERE s2.id = jsk.skill_id
                )
                WHERE jsk.job_id = j.id
            ) THEN 20
            ELSE 0
        END

        +

        /* D — Offre enrichie */
        CASE
            WHEN js.skill_count >= 2 THEN 10
            ELSE 0
        END
    ) AS score_metier,

    /* =====================
       TYPE D’OFFRE
       ===================== */

    CASE
        WHEN
            (
                CASE
                    WHEN js.skill_count >= 6 THEN 40
                    WHEN js.skill_count >= 4 THEN 30
                    WHEN js.skill_count >= 2 THEN 20
                    ELSE 10
                END
                +
                CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM job_skills jsk
                        JOIN skills s ON s.id = jsk.skill_id
                        WHERE jsk.job_id = j.id
                        AND s.name IN ('ia', 'gcp', 'aws', 'devops', 'etl')
                    ) THEN 30
                    ELSE 0
                END
            ) >= 80
        THEN 'Stratégique'

        WHEN js.skill_count >= 4
        THEN 'Rare'

        ELSE 'Interessante'
    END AS type_offre

FROM jobs j
JOIN v_jobs_with_score js ON js.id = j.id;