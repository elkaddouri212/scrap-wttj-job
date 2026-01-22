📊 Analyse du marché de l’emploi – Welcome to the Jungle
🎯 Objectif du projet

Ce projet a pour objectif d’analyser le marché de l’emploi à partir des offres publiées sur Welcome to the Jungle, en particulier autour des métiers data, tech et numériques.

Il combine :

🔎 Scraping automatisé des offres d’emploi

🗄️ Stockage structuré dans une base PostgreSQL

📊 Analyses SQL avancées via des vues

🧠 Scoring métier pour qualifier la valeur des offres

🖥️ Interface interactive avec Streamlit


🏗️ Architecture du projet
scrap_wttj/
│
├── scrap_jobs.py        # Scraping Selenium (collecte des offres)
├── insert_db.py         # Connexion PostgreSQL + insertions
├── app.py               # Interface Streamlit
│
├── create_analyse.sql   # Création des tables + vues d’analyse
├── README.md

🗄️ Base de données

Le projet repose sur une base PostgreSQL.

⚠️ Étape obligatoire avant de lancer l’application

👉 Il faut exécuter le fichier create_analyse.sql une seule fois
afin de créer :

les tables (jobs, skills, job_skills)

les vues d’analyse (v_top_skills, v_job_business_score, etc.)

▶️ Exécution du script SQL
Option 1 — via psql
psql -U postgres -d production -f create_analyse.sql

Option 2 — via un outil graphique

pgAdmin

DBeaver

DataGrip
➡️ Ouvrir create_analyse.sql et exécuter le script

🔎 Fonctionnement du scraping

L’utilisateur saisit un mot-clé (ex : data, devops, cloud)

Selenium :

ouvre Welcome to the Jungle

lance la recherche

collecte les offres visibles

Pour chaque offre :

récupération du titre, entreprise, lien

analyse du texte complet

détection des compétences via un dictionnaire métier

Les données sont :

insérées en base

reliées via une table de jointure (job_skills)

💡 Les doublons sont évités grâce à l’unicité du lien d’offre.

🧠 Scoring métier

Chaque offre reçoit un score métier sur 100, basé sur :

le nombre de compétences détectées

la présence de compétences clés (Cloud, IA, Data Engineering…)

Les offres sont ensuite classées en :

Classique

Intéressante

Stratégique

Ce scoring permet d’identifier rapidement les offres à forte valeur métier.

📊 Analyses SQL (vues)

Les vues SQL permettent notamment de :

identifier les compétences les plus demandées

repérer les compétences rares

analyser les entreprises les plus actives

filtrer les offres orientées IA

agréger les compétences par offre ou par entreprise

➡️ Toute l’intelligence métier est centralisée dans PostgreSQL.

🖥️ Interface Streamlit

L’application Streamlit permet de :

lancer un nouveau scraping via l’interface

visualiser les offres analysées

filtrer dynamiquement :

par score métier

par type d’offre

par entreprise

par niveau (Junior / Confirmé / Senior)

par recherche textuelle

afficher :

indicateurs clés

graphiques

tables interactives

liens directs vers les offres

▶️ Lancer l’application
streamlit run app.py

🧪 Technologies utilisées

Python (Selenium, psycopg2, pandas)

PostgreSQL

SQL avancé (vues, agrégations)

Streamlit

Web Scraping

Data Analytics

📌 Remarque

Le projet est conçu comme une plateforme d’analyse et peut être facilement étendu :

nouveaux mots-clés

nouveaux scores

recommandations personnalisées

export CSV / API

👤 Auteur

Mohammed EL KADDOURI
Projet Data Analytics & Web Scraping