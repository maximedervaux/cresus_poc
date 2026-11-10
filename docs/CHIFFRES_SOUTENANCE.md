# Soutenance Crésus : chiffres, démo et déroulé

> **Origine des chiffres** : ils sortent d'une exécution complète du pipeline (étapes 3 à 6) sur une base PostgreSQL de test, avec le code et les CSV actuels de `data/sources/`. C'est le même code et les mêmes CSV que le dernier run sur Supabase. Avant de les mettre dans les slides, **vérifie-les sur Supabase avec les requêtes de la section 6**, dans le SQL Editor.
> Les flux des filiales sont **simulés** (générateur à graine fixe). Les cours de change et les taux directeurs sont réels (BCE, Banque du Canada), sauf ceux de la BEAC, saisis à la main.

## 1. Message clé (réponse à la problématique)
1. **Anticiper** : sur 30 jours, l'erreur de prévision baisse de **19 % (France) à 46,5 % (Côte d'Ivoire)** par rapport à la prévision manuelle.
2. **Gagner** : une erreur plus faible permet de réduire le coussin de précaution. Environ **4,8 M USD** sont libérés et placés, soit **près de 140 k USD par an** sur 3 filiales. C'est un ordre de grandeur sur données simulées.
3. **Simuler** : le stress révèle un risque invisible au quotidien. La Côte d'Ivoire est à **1 % au-dessus de son seuil**, et un retrait de 30 % des dépôts la ferait passer **sous ce seuil pendant 22 jours sur 30**. La banque peut alors agir avant la crise : refinancement ou rapatriement de liquidités.

## 2. Fiabilité des prévisions (backtest du 02/10 au 31/10/2026)

| Filiale | Modèle retenu | Erreur moyenne du modèle (MAE) | MAE de la prévision manuelle | Baisse de l'erreur |
|---|---|---|---|---|
| France (EUR) | ARIMA | 7,4 M EUR | 9,1 M EUR | **-18,8 %** |
| Canada (CAD) | Prophet | 3,7 M CAD | 6,2 M CAD | **-40,6 %** |
| Côte d'Ivoire (XAF) | Prophet | 0,72 Md XAF | 1,35 Md XAF | **-46,5 %** |

**Question probable du jury** : le WAPE quotidien reste élevé, de 53 à 70 % pour les modèles retenus, contre 87 à 100 % pour la prévision manuelle.

**Réponse** : un flux journalier est très bruité. Ce qui compte pour le trésorier, c'est la **position** à J+30, et l'écart sur la position à J+30 est plus faible avec le modèle pour la France et le Canada. Pour la Côte d'Ivoire, le modèle fait légèrement moins bien sur la position à J+30 : environ -5,7 Md XAF, contre -5,4 Md XAF pour la prévision manuelle. C'est une limite à assumer.

## 3. Gain estimé

**Hypothèses**, à afficher sur la slide :
- le coussin de précaution de chaque filiale est dimensionné sur l'erreur de prévision quotidienne (MAE) ;
- la baisse de la MAE libère la même somme, placée au taux directeur actuel de la zone ;
- le cours spot est celui du 30/10/2026.

| Filiale | Coussin libéré (devise locale) | Coussin libéré (USD) | Taux de placement | **Gain annuel** |
|---|---|---|---|---|
| France | 1,7 M EUR | 1,92 M USD | 2,50 % | **48 k USD** |
| Canada | 2,5 M CAD | 1,80 M USD | 2,50 % | **45 k USD** |
| Côte d'Ivoire | 625,5 M XAF | 1,07 M USD | 4,50 % | **48 k USD** |
| **Groupe (3 filiales)** | | **4,79 M USD** | | **≈ 141 k USD par an** |

**À dire à l'oral** :
- c'est un ordre de grandeur sur 3 filiales et des données simulées, pas un engagement ;
- le gain grandit avec le nombre de filiales et de devises (une dizaine dans le Groupe) ;
- le gain principal est la **réduction du risque** (section 4), plus difficile à chiffrer.

## 4. Positions et stress à J+30 (en M USD)

**Position au 30/10/2026**

| Filiale | Position | Seuil d'alerte | Marge par rapport au seuil |
|---|---|---|---|
| France | 651,2 | 223,4 | confortable |
| Canada | 350,0 | 71,6 | confortable |
| **Côte d'Ivoire** | **155,1** | **153,3** | **+1 % : sous tension** |

**Stress à J+30**

| Scénario | France | Canada | Côte d'Ivoire |
|---|---|---|---|
| Base | 702,7 | 370,8 | 161,3 |
| Dépréciation de 10 % | 632,4 | 333,7 | 145,2 |
| Dépréciation de 20 % | 562,1 | 296,6 | 129,1 |
| Taux directeur +200 pb | 678,3 | 361,8 | 158,1 |
| **Retrait de 30 % des dépôts** | 333,3 | 219,1 | **67,4 (22 jours sous le seuil)** |

**Lecture** :
- Un choc de change réduit la valeur en USD, mais pas la liquidité locale. C'est pourquoi le seuil est converti au même cours et ne déclenche pas d'alerte.
- Le retrait de dépôts est le seul scénario qui crée une **tension de liquidité**.

## 5. Projection des devises à 30 jours

| Devise | Prophet | ARIMA |
|---|---|---|
| EUR | +0,60 % ▲ favorable | ≈ 0 ● neutre |
| CAD | -0,67 % ▼ défavorable | ≈ 0 ● neutre |
| XAF | +0,61 % ▲ favorable | ≈ 0 ● neutre |

**À dire** :
- ARIMA tend vers une marche aléatoire, Prophet prolonge la tendance ;
- l'écart entre les deux modèles montre que le change est peu prévisible à 30 jours ;
- c'est donc un **signal** pour décider d'une couverture, pas une certitude.

## 6. Vérification sur Supabase (SQL Editor)

```sql
-- Gains (section 3)
WITH dernier AS (SELECT MAX(date_id) AS d FROM cresus_poc.fait_taux),
marche AS (SELECT t.code_devise, t.taux_change_usd, t.taux_directeur
           FROM cresus_poc.fait_taux t, dernier WHERE t.date_id = dernier.d),
mae AS (SELECT id_filiale,
               MAX(mae) FILTER (WHERE modele = 'MANUEL') AS mae_manuel,
               MAX(mae) FILTER (WHERE retenu)            AS mae_modele,
               MAX(modele) FILTER (WHERE retenu)        AS modele_retenu
        FROM cresus_poc.perf_modele GROUP BY id_filiale)
SELECT f.nom_filiale, m.modele_retenu,
       ROUND(100 * (m.mae_manuel - m.mae_modele) / m.mae_manuel, 1)                             AS baisse_erreur_pct,
       ROUND((m.mae_manuel - m.mae_modele) * k.taux_change_usd / 1e6, 2)                        AS coussin_libere_m_usd,
       ROUND((m.mae_manuel - m.mae_modele) * k.taux_change_usd * k.taux_directeur / 100 / 1e3) AS gain_annuel_k_usd
FROM mae m
JOIN cresus_poc.dim_filiale f ON f.id_filiale = m.id_filiale
JOIN marche k ON k.code_devise = f.devise_principale
ORDER BY f.id_filiale;

-- Stress (section 4)
SELECT nom_filiale, libelle_scenario, ROUND(position_stressee_j30_usd / 1e6, 1) AS stresse_m_usd, nb_jours_sous_seuil
FROM cresus_poc.v_stress_synthese ORDER BY id_filiale, libelle_scenario;
```

## 7. Démo en direct (environ 5 min)

**Avant de commencer**
- Partage de connexion actif : le Wi-Fi de l'école bloque probablement le port 5432.
- n8n démarré (`docker compose up -d`) et `sans_sources = true` dans **Paramètres**.
- Power BI Desktop ouvert sur le rapport.

**Déroulé**
1. **n8n** : *Execute workflow*, environ 10 s. Montrer :
   - les nœuds qui passent au vert ;
   - la sortie de **3. ETL** : 22 doublons, 13 lignes non pertinentes et 9 rejets par filiale ;
   - la sortie de **4. Prédiction** : le tableau du backtest.
2. **Power BI** : *Actualiser*. Les droits sont réappliqués automatiquement par l'étape 6. Montrer :
   - la page Liquidité : Côte d'Ivoire à +1 % du seuil ;
   - la page Fiabilité : baisse de l'erreur ;
   - la page Stress : 22 jours sous le seuil.
3. **Conclusion** : « En 10 secondes, sources hétérogènes, prévision et stress sont consolidés : moins d'erreur, un coussin réduit, un risque anticipé. »

**Plan B** : une vidéo de la démo enregistrée la veille, et des captures Power BI dans les slides.

## 8. Déroulé du support (12 slides)
1. Problématique et contexte de ZF Banque (projet Crésus).
2. Démarche : AMOA, puis MOE, puis POC, avec les rôles de l'équipe.
3. Périmètre du POC : 3 filiales, horizon de 30 jours, données simulées et données réelles BCE.
4. Architecture : diagramme 1 de `docs/DIAGRAMMES.md`, avec n8n comme orchestrateur.
5. ETL et qualité des données : hétérogénéité des sources et chiffres de la section 7.
6. Modèle en étoile : diagramme 4.
7. **Démo en direct.**
8. Fiabilité des prévisions : tableau de la section 2.
9. **Gains chiffrés** : section 3, avec les hypothèses.
10. Stress : section 4, avec le focus Côte d'Ivoire.
11. Écarts au MOE assumés (tableau du README), limites et rappel du SWOT.
12. Feuille de route cible et **réponse à la problématique** (section 1).
