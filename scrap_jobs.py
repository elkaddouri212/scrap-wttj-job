from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains

from insert_db import create_tables, insert_job, insert_skills

HOME_URL = "https://www.welcometothejungle.com/fr"
MAX_JOBS = 10

SKILLS_DICT = {
    # Langages
    "python": ["python"],
    "sql": ["sql", "postgresql", "mysql", "bigquery"],
    "java": ["java"],
    "scala": ["scala"],
    "r": ["r language", "r studio"],
    
    # Cloud
    "gcp": ["gcp", "google cloud", "bigquery", "cloud functions", "cloud run", "pubsub"],
    "aws": ["aws", "amazon web services", "s3", "lambda", "ecs", "ec2", "athena", "glue"],
    "azure": ["azure", "azure data factory", "synapse", "databricks"],
    
    # Data Engineering
    "etl": ["etl", "elt", "pipelines", "data pipeline"],
    "orchestration": ["airflow", "dagster", "prefect"],
    "streaming": ["kafka", "pubsub", "kinesis", "spark streaming"],
    "big data": ["spark", "pyspark", "hadoop", "databricks"],
    
    # APIs & intégration
    "api": ["api", "apis", "rest", "graphql"],
    "integration": ["integration", "webhooks", "connectors"],
    
    # DevOps / Infra
    "devops": ["devops", "docker", "ci/cd", "terraform", "ansible", "kubernetes"],
    "containers": ["docker", "kubernetes", "helm"],
    
    # Data Quality & Gouvernance
    "data quality": ["data quality", "qualité des données", "data validation", "great expectations"],
    "governance": ["data governance", "rgpd", "gdpr", "catalog", "lineage"],
    "security": ["data security", "encryption", "iam", "access control"],
    
    # BI / Analytics
    "bi": ["bi", "business intelligence", "power bi", "tableau", "looker"],
    "analytics": ["analytics", "data analysis", "reporting", "dashboards"],
    
    # IA / ML
    "ia": ["ia", "ai", "intelligence artificielle", "llm", "gpt"],
    "machine learning": ["machine learning", "ml", "scikit-learn"],
    "deep learning": ["deep learning", "tensorflow", "pytorch"],
    
    # Automatisation / Low-code
    "automation": ["automatisation", "automations", "n8n", "zapier"],
    "low-code": ["low-code", "no-code", "retol", "airtable"],
    
    # Outils & bonnes pratiques
    "git": ["git", "github", "gitlab", "bitbucket"],
    "testing": ["tests", "unit tests", "pytest"],
    "monitoring": ["monitoring", "logging", "observability", "grafana", "prometheus"]
}


def scrape_jobs(search_keyword):
    create_tables()

    driver = webdriver.Firefox()
    wait = WebDriverWait(driver, 15)

    # =========================
    # 1️⃣ ACCUEIL + RECHERCHE
    # =========================
    driver.get(HOME_URL)
    time.sleep(4)
    try:
        accept_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable(
                (By.ID, "axeptio_btn_acceptAll")
            )
        )
        accept_btn.click()
        time.sleep(1)
    except TimeoutException:
        print("🍪 Pas de popup cookies")

    search_input = WebDriverWait(driver, 15).until(
    EC.element_to_be_clickable((By.ID, "search-query-field"))
    )

    search_input.click()
    time.sleep(0.3)

    actions = ActionChains(driver)
    actions.send_keys(search_keyword)
    actions.send_keys(Keys.ENTER)
    actions.perform()


    time.sleep(5)

    jobs_elements = driver.find_elements(
        By.CSS_SELECTOR,
        "li[data-testid='search-results-list-item-wrapper']"
    )

    print(f"Offres détectées ({search_keyword}) : {len(jobs_elements)}")

    job_links = []

    # =========================
    # 2️⃣ EXTRACTION LISTE
    # =========================
    for job in jobs_elements[:MAX_JOBS]:
        try:
            job_links.append({
                "title": job.find_element(By.TAG_NAME, "h2").text,
                "company": job.find_element(By.CSS_SELECTOR, "img[alt]").get_attribute("alt"),
                "link": job.find_element(By.TAG_NAME, "a").get_attribute("href")
            })
        except:
            pass
    # =========================
    # 3️⃣ NAVIGATION OFFRE PAR OFFRE
    # =========================
    for job in job_links:
        try:
            driver.get(job["link"])
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

            description = driver.find_element(By.TAG_NAME, "body").text.lower()

            found_skills = []
            for skill, keywords in SKILLS_DICT.items():
                if any(k in description for k in keywords):
                    found_skills.append(skill)

            job_id = insert_job(job)
            insert_skills(job_id, found_skills)

            print(f"✔ {job['title']} → {found_skills}")

            time.sleep(random.uniform(2.5, 4.5))

        except Exception as e:
            print("Erreur offre :", e)

    driver.quit()
